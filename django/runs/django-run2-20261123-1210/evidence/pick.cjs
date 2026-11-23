const {chromium}=require(process.env.HOME+'/.cache/proofs-playwright/node_modules/playwright');
(async()=>{
 const b=await chromium.launch({channel:'chrome',args:['--disable-features=MacAppCodeSignClone']});
 const file=process.argv[2], out=process.argv[3];
 for (const w of [1440,390]) {
  const c=await b.newContext({viewport:{width:w,height:900},deviceScaleFactor:w===390?2:1});
  const p=await c.newPage(); await p.goto('file://'+file); await p.waitForTimeout(800);
  const sw=await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth]);
  console.log('width',w,'scrollWidth/innerWidth',sw);
  await p.screenshot({path:`${out}-${w}.png`,fullPage:true}); await c.close();
 }
 const c=await b.newContext({permissions:['clipboard-read','clipboard-write']});
 const p=await c.newPage(); await p.addInitScript(()=>{window.__c='';Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{window.__c=t;return Promise.resolve()}}});});
 await p.goto('file://'+file);
 const picks=process.argv.slice(4);
 for (const pk of picks){const [i,ch]=pk.split(':'); if(i[0]==='v'){await p.click(`[data-id="${i.slice(1)}"] [data-variant="${ch}"]`);continue;} await p.click(`[data-item="${i}"][data-choice="${ch}"]`);}
 await p.evaluate(()=>document.querySelector('[data-copy]').click());
 await p.waitForTimeout(500);
 console.log(await p.evaluate(()=>window.__c));
 await b.close();
})();
