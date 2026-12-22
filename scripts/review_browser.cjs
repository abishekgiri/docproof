/* Local development checks. Run with NODE_PATH pointing to isolated test tools. */
const {chromium} = require(process.env.NODE_PATH+"/playwright-core");
const axe = require(process.env.NODE_PATH+"/axe-core");
const fs = require("node:fs");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const assert = require("node:assert/strict");
const {spawn} = require("node:child_process");
const {once} = require("node:events");

async function run() {
  const root=path.resolve(process.argv[2]);
  const out=path.resolve(process.argv[3]);
  fs.mkdirSync(out);
  const browser=await chromium.launch({
    executablePath:process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    headless:true, args:["--disable-background-networking","--disable-component-update"]
  });
  const context=await browser.newContext({viewport:{width:1280,height:920}});
  const page=await context.newPage();
  const results={chrome:browser.version(),axe:axe.version,pages:{}};
  const external=[];
  await page.route("**/*",async r=>{
    const u=new URL(r.request().url());
    if(u.protocol==="file:" || u.hostname==="127.0.0.1")await r.continue();
    else {external.push(u.hostname);await r.abort();}
  });
  async function inspect(name) {
    assert.equal(await page.locator("main h1").count(),1);
    await page.evaluate(axe.source);
    const audit=await page.evaluate(async()=>{
      const {passes,violations,incomplete}=await window.axe.run();
      return {passes:passes.length,violations:violations.map(x=>[x.id,x.nodes.map(n=>n.target)]),
              incomplete:incomplete.map(x=>x.id)};
    });
    const ax=await page.locator('main').ariaSnapshot();
    assert(ax.includes('heading'));
    fs.writeFileSync(path.join(out,name+".txt"),ax);
    await page.screenshot({path:path.join(out,name+".png"),fullPage:false});
    await page.setViewportSize({width:320,height:780});
    const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
    if (name==="assisted") await page.screenshot({path:path.join(out,"narrow.png")});
    await page.setViewportSize({width:1280,height:920});
    const zoomOverflow=await page.evaluate(()=>{
      document.documentElement.style.fontSize="200%";
      const wide=document.documentElement.scrollWidth>innerWidth;
      document.documentElement.style.fontSize="";
      return wide;
    });
    results.pages[name]={...audit,overflow,zoomOverflow,math:await page.locator("math").count()};
    console.log(name,results.pages[name]);
  }
  try {
    for (const condition of ["baseline","assisted"]) {
      const temp=path.join(out,condition);
      fs.cpSync(path.join(root,"register"),temp,{recursive:true});
      const child=spawn(".venv/bin/python",["-m","docproof.review","serve","--manifest",
          path.join(temp,"manifest.json"),"--condition",condition],{stdio:["ignore","pipe","inherit"]});
      try {
        const url=(await Promise.race([once(child.stdout,"data"),once(child,"exit").then(()=>{
          throw Error("reviewer exited before binding");
        })]))[0].toString().trim();
        await page.goto(url);
        assert.equal((await context.request.post(url)).status(),403);
        await page.keyboard.press("Tab");
        assert.equal(await page.evaluate(()=>document.activeElement.textContent),"Skip to content");
        await page.keyboard.press("Enter");
        if(condition==="assisted"){
          await inspect("queue");
          await page.getByLabel("Flag").selectOption({label:"inventory"});
          await page.getByRole("button",{name:"Filter"}).click();
          assert.equal(await page.locator("section.card").count(),1);
        }
        await page.locator('a[href="?key=p1-c1"]').focus();
        await page.keyboard.press("Enter");
        await page.waitForSelector("#raw");
        assert.equal((await page.content()).includes("Evidence to inspect"),condition==="assisted");
        await inspect(condition);
        await page.locator("details.source summary").focus();
        await page.evaluate(()=>{
          const d=document.querySelector("details.source");
          window.sourceOpened=new Promise(resolve=>d.addEventListener("toggle",()=>resolve(d.open),{once:true}));
        });
        await page.keyboard.press("Space");
        assert(await page.evaluate(()=>window.sourceOpened));
        const use=async(action)=>{
          const b=page.locator('button[value="'+action+'"]');
          await b.focus();
          await Promise.all([page.waitForNavigation(),page.keyboard.press("Enter")]);
          const msg=await page.locator('#notice').textContent();
          assert.equal(await page.evaluate(()=>document.activeElement.id),"notice");
          return msg;
        };
        await page.fill("#alias","Simulation");
        await page.fill("#raw","\\input{test}<script>alert(1)</script>");
        assert.match(await use("preview"),/Invalid/);
        await inspect(condition+"-error");
        assert.match(await use("propose"),/Nothing saved/);
        await page.fill("#raw","A-B");
        assert.match(await use("preview"),/validated/);
        assert.match(await use("propose"),/PROPOSED/);
        assert.match(await use("confirm"),/CORRECTED_AND_CONFIRMED/);
        await inspect(condition+"-corrected");
        const events=JSON.parse(fs.readFileSync(path.join(temp,"events.json"))).events;
        assert.equal(events.length,2);
        assert(events[0].metrics.edits>0 && events[0].metrics.inspections>0);
        assert(events.every(e=>e.simulation && e.condition===condition));
      } finally {child.kill("SIGINT");}
    }
    for(const file of ["algebra/draft","algebra/simulation","series/draft","series/unresolved","register/draft","bulletin/draft"]){
      await page.goto(pathToFileURL(path.join(root,file+".html")).href);
      assert.equal(await page.locator("script").count(),0);
      assert(await page.evaluate(()=>Array.from(document.links).every(
        a=>a.hash && document.getElementById(a.hash.slice(1)))));
      await inspect(file.replace("/","-"));
    }
    assert.deepEqual(external,[]);
    fs.writeFileSync(path.join(out,"audit.json"),JSON.stringify(results,null,2));
    assert(Object.values(results.pages).every(r=>!r.violations.length && !r.overflow));
  } finally {await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
