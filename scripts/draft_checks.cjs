// Headless structural checks only. No participant interaction.
const {chromium}=require(process.env.NODE_PATH+"/playwright-core");
const axe=require(process.env.NODE_PATH+"/axe-core");
const fs=require("node:fs"),path=require("node:path");
const {pathToFileURL}=require("node:url");
const assert=require("node:assert/strict");
(async()=>{
  const root=path.resolve("outputs/phase6a");
  const pages=JSON.parse(fs.readFileSync("docs/research/phase6-independent-dataset-manifest.json")).pages;
  const files=pages.map(p=>"replica/"+p.id+"/partial.html").concat(["navigation/inline.html","navigation/display.html"]);
  const browser=await chromium.launch({executablePath:process.env.CHROME||"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",headless:true,args:["--disable-background-networking"]});
  try{
    const tab=await browser.newPage();
    const external=[];
    await tab.route("**/*",r=>{if(r.request().url().startsWith("file:"))return r.continue();external.push("blocked");return r.abort()});
    const results={chrome:browser.version(),axe:axe.version,files:{}};
    for(const f of files){
      await tab.setViewportSize({width:1280,height:800});
      await tab.goto(pathToFileURL(path.join(root,f)).href);
      await tab.evaluate(axe.source);
      const record=await tab.evaluate(async()=>{
        const a=await window.axe.run();
        const bad=Array.from(document.links).filter(l=>!l.hash||!document.getElementById(l.hash.slice(1))).length;
        return {bad,math:document.querySelectorAll("math").length,violations:a.violations.map(r=>[r.id,r.nodes.length]),pending:a.incomplete.map(r=>r.id)};
      });
      await tab.setViewportSize({width:320,height:600});
      record.overflow=await tab.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
      results.files[f]=record;
    }
    assert.equal(external.length,0);
    fs.writeFileSync(process.argv[2],JSON.stringify(results,null,2)+"\n",{flag:"wx"});
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
