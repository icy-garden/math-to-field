// Rasterise local, reproducible vector artwork at 2× for the follow-along lessons.
const {chromium}=require("playwright-core");
const fs=require("node:fs"), path=require("node:path"), {pathToFileURL}=require("node:url");
const root=path.resolve(__dirname,".."), out=path.join(root,".local","plates");
const sources=["illustrations/plates","research"].flatMap(part=>{
  const dir=path.join(root,part);
  return fs.readdirSync(dir,{recursive:true}).filter(f=>f.endsWith(".svg")&&!f.endsWith("intro.svg"))
    .map(f=>path.join(dir,f));
});
(async()=>{
  fs.mkdirSync(out,{recursive:true});
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||
    "C:/Program Files/Google/Chrome/Application/chrome.exe"});
  try {
    const page=await browser.newPage({viewport:{width:960,height:540},deviceScaleFactor:2,locale:"zh-CN"});
    for(const file of sources){
      await page.goto(pathToFileURL(file).href);
      await page.evaluate(()=>document.fonts.ready);
      await page.screenshot({path:path.join(out,path.basename(file,".svg")+".png")});
    }
    console.log(sources.length,"diagrams prepared");
  } finally {await browser.close();}
})();
