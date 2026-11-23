const {chromium}=require(process.env.HOME+'/.cache/proofs-playwright/node_modules/playwright');
(async()=>{
 const b=await chromium.launch({channel:'chrome',args:['--disable-features=MacAppCodeSignClone']});
 const [url,out]=process.argv.slice(2);
 for (const [w,dpr] of [[1440,1],[390,2]]) {
  const c=await b.newContext({viewport:{width:w,height:900},deviceScaleFactor:dpr});
  const p=await c.newPage(); await p.goto(url,{waitUntil:'networkidle'}); await p.waitForTimeout(800);
  const sw=await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth]);
  console.log(out,w,'scrollWidth/innerWidth',sw);
  await p.screenshot({path:`${out}-${w}.png`,fullPage:true}); await c.close();
 }
 await b.close();
})();
