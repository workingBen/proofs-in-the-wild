// Shot (at a given width) of a page taller than Chrome's 16384px capture limit, in two halves.
const {chromium}=require(process.env.HOME+'/.cache/proofs-playwright/node_modules/playwright');
(async()=>{const b=await chromium.launch({channel:'chrome',args:['--disable-features=MacAppCodeSignClone']});
const [file,out,ws]=process.argv.slice(2); const W=+(ws||390);
const c=await b.newContext({viewport:{width:W,height:900},deviceScaleFactor:1});const p=await c.newPage();
await p.goto('file://'+file);await p.waitForTimeout(800);
const h=await p.evaluate(()=>document.documentElement.scrollHeight);const half=Math.ceil(h/2);
console.log('height',h,'scrollWidth',await p.evaluate(()=>document.documentElement.scrollWidth));
await p.screenshot({path:out+'-'+W+'-part1.png',fullPage:true,clip:{x:0,y:0,width:W,height:half}});
await p.screenshot({path:out+'-'+W+'-part2.png',fullPage:true,clip:{x:0,y:half,width:W,height:h-half}});
await b.close();})();
