// Instrument only a scratch copy of the pinned Phase 5 browser harness.
const fs=require("node:fs");
const src=fs.readFileSync("scripts/review_browser.cjs","utf8");
const check=`
    results.styles ??= {};
    results.styles[name]=await page.evaluate(async()=>{
      const result=await window.axe.run({runOnly:["color-contrast"]});
      const pairs=new Map();
      const lum=color=>{
        const rgb=color.match(/[0-9]+/g).map(Number);
        const linear=rgb.slice(0,3).map(v=>v/255<=.04045?v/3294.6:((v/255+.055)/1.055)**2.4);
        return linear.reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
      };
      for(const e of document.querySelectorAll("body *")){
        if(!e.getClientRects().length || ![...e.childNodes].some(c=>c.nodeType===3 && c.textContent.trim()))continue;
        const s=getComputedStyle(e);
        let a=e;
        while(a && getComputedStyle(a).backgroundColor==="rgba(0, 0, 0, 0)")a=a.parentElement;
        const bg=a?getComputedStyle(a).backgroundColor:"rgb(255, 255, 255)";
        const f=lum(s.color),b=lum(bg);
        const ratio=(Math.max(f,b)+.05)/(Math.min(f,b)+.05);
        pairs.set([s.color,bg].join("/"),ratio.toFixed(2));
      }
      return {pairs:Object.fromEntries(pairs),incomplete:result.incomplete.flatMap(r=>r.nodes.map(n=>n.target))};
    });
    if(name==="queue"){
      results.tab=[];
      for(let i=0;i<10;i++){
        await page.keyboard.press("Tab");
        results.tab.push(await page.evaluate(()=>{
          const e=document.activeElement,s=getComputedStyle(e);
          return [e.tagName,e.name||e.textContent.slice(0,32),s.outline];
        }));
      }
    }
`;
fs.writeFileSync(process.argv[2],src.replace("const ax=",check+"const ax="),{flag:"wx"});
