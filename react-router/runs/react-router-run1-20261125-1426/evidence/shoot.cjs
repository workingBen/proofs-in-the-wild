const {chromium}=require(process.env.HOME+'/.cache/proofs-playwright/node_modules/playwright');
// Scrolls through the page first (and finishes CSS transitions at capture: animations disabled) so Astro's scroll-reveal sections and lazy images render.
// Full-page shots at 1440 and a real 390 viewport. A 2x shot taller than Chrome's
// 16384px limit tiles (the page appears to repeat), so drop to 1x when needed.
(async()=>{
 const b=await chromium.launch({channel:'chrome',args:['--disable-features=MacAppCodeSignClone']});
 const [url,out]=process.argv.slice(2);
 for (const w of [1440,390]) {
  let dpr=w===390?2:1;
  let c=await b.newContext({viewport:{width:w,height:900},deviceScaleFactor:dpr});
  let p=await c.newPage(); await p.goto(url,{waitUntil:'networkidle'}); await p.waitForTimeout(800);
  const reveal=async()=>{ await p.evaluate(async()=>{ for(let y=0;y<document.documentElement.scrollHeight;y+=400){ window.scrollTo(0,y); await new Promise(r=>setTimeout(r,120)); } window.scrollTo(0,0); }); await p.waitForTimeout(1200); };
  await reveal();
  const h=await p.evaluate(()=>document.documentElement.scrollHeight);
  if (h*dpr>16000 && dpr>1){ await c.close(); dpr=1; c=await b.newContext({viewport:{width:w,height:900},deviceScaleFactor:1}); p=await c.newPage(); await p.goto(url,{waitUntil:'networkidle'}); await p.waitForTimeout(800); await reveal(); }
  const sw=await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth,document.documentElement.scrollHeight]);
  console.log(out.split('/').pop(),w,'dpr',dpr,'scrollWidth/innerWidth/height',sw);
  await p.screenshot({path:`${out}-${w}.png`,fullPage:true,animations:'disabled'}); await c.close();
 }
 await b.close();
})();
