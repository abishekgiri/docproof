// Input is freshly serialized, validated MathML from pivot_prepare.
const {chromium}=require("playwright-core"), fs=require("node:fs");
(async()=>{
 const root="outputs/phase6a1/", dir=root+"render/";
 fs.mkdirSync(dir);
 const browser=await chromium.launch({executablePath:"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",args:["--disable-background-networking"]});
 try {
 const page=await browser.newPage({offline:true,viewport:{width:4096,height:640}});
 await page.route("**/*",route=>route.abort());
 await page.setContent('<meta http-equiv="Content-Security-Policy" content="default-src \'none\';style-src \'unsafe-inline\'"><style>body{margin:0}div{display:inline-block;font:44px math;padding:18px;white-space:nowrap}</style><div></div>');
 const data={version:browser.version(),cases:{}};
 for(const [key,xml] of Object.entries(JSON.parse(fs.readFileSync(root+"tasks.json")))){
   if(!/^[a-zA-Z0-9_]+$/.test(key))throw Error("key");
   const start=performance.now();
   const boxes=await page.evaluate(xml=>{
     const math=new DOMParser().parseFromString(xml,"application/xml").documentElement;
     if(math.localName!=="math"||[math,...math.querySelectorAll("*")].some(e=>e.namespaceURI!=="http://www.w3.org/1998/Math/MathML"||[...e.attributes].some(a=>/^(on|href|src|style)/i.test(a.name))))throw Error("invalid");
     const div=document.querySelector("div");div.replaceChildren(document.importNode(math,true));
     if(div.offsetWidth>4096||div.offsetHeight>640)throw Error("bounds");
     return [...div.querySelectorAll("mi,mn,mo,mfrac,msup,msub,msqrt,mroot,mtr")].map(el=>{const b=el.getBoundingClientRect();return [el.localName,el.textContent,b.x,b.y,b.width,b.height]});
   },xml);
   await page.locator("div").screenshot({path:dir+key+".png",timeout:5000});
   data.cases[key]={boxes,ms:performance.now()-start};
 }
 fs.writeFileSync(dir+"boxes.json",JSON.stringify(data),{flag:"wx"});
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
