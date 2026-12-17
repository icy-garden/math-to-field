// Run with playwright-core installed and CHROME_PATH pointing to a browser.
const {chromium} = require('playwright-core');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const fs = require('node:fs');
const path = require('node:path');
(async () => {
 const browser = await chromium.launch({headless:true, executablePath:process.env.CHROME_PATH});
 try {
  const page=await browser.newPage({viewport:{width:1366,height:900},locale:'zh-CN'});
  page.setDefaultTimeout(3500);
  const errors=[];
  page.on('pageerror',e=>{console.log(e);errors.push(e)});
  const p=q=>page.locator(q);
  const click=async q=>p(q).first().click();
  const size=async(q,n)=>assert.equal(await p(q).count(),n,q);
  const contains=async(q,t)=>assert.ok((await p(q).innerText()).includes(t),t);
  await page.goto(pathToFileURL(path.resolve('site/dist/index.html')).href+'#net');
  await size('.nw-node',14);
  await contains('#nw-panel','厄尔尼诺');
  await click('[data-id="sig_fourier"]');
  await contains('#nw-panel h2','傅里叶分析');
  await click('[data-claim]:has-text("投影公式")');
  await contains('#nw-panel','这条记录同时涉及');
  await click('#nw-return');
  await click('[data-direction=up]');
  await size('[data-id=f_vector_space]',1);
  await click('[data-lens="5"]');
  await size('.nw-node',102);
  await size('.nw-edge',112);
  for(const [v,count] of [['observed',33],['fact',100],['proof',11],['idea',12],['all',112]]){
   await p('#nw-filter').selectOption(v);await size('.nw-edge',count);
  }
  const route=async(a,b)=>{
   await click('#nw-trace');await p('#nw-a').selectOption(a);await p('#nw-b').selectOption(b);await click('#nw-connect');
  };
  await route('sig_tsunami','sig_enso');
  await contains('#nw-message','傅里叶分析、小波分析');await size('.nw-edge',4);
  await route('sig_mars','f_vector_space');await contains('#nw-message','反向联系');
  await size('[data-id=f_projection]',1);await size('[data-id=f_orthogonal]',1);
  await route('f_probability','case-客流统计');
  await size('[data-id=w_binomial]',1);await size('[data-id=w_pgf]',1);
  await route('telescope','sig_mars');await contains('#nw-message','没有查到');
  await size('.nw-edge',0);
  await click('#nw-cross');await size('[data-pair]',8);
  await click('[data-pair]:has-text("线上零售 与 地质勘探")');
  await contains('#nw-message','随机游走');await size('.nw-edge',2);
  await size('[data-id=w_diffusion]',1);
  await p('#nw-search').fill('小波分析');await click('[data-pick=sig_wavelet]');
  await contains('#nw-panel h2','小波分析');
  await click('#nw-create');
  await p('#nw-filterfrom').fill('傅里叶');
  await p('input[value=sig_fourier]').check();
  await p('input[name=scenario]').fill('新场景<x>');
  await p('#nw-form textarea').fill('先检查样本是否对齐。');
  await click('#nw-form button');
  await contains('#nw-panel','本机构想');await size('#nw-panel x',0);await size('.nw-node',3);
  await page.reload();await click('#nw-private');await contains('#inside','新场景<x>');
  await click('[data-note]');await size('.nw-node',3);
  let dl=page.waitForEvent('download');await click('#nw-json');
  const file=await dl;
  const {nodes,edges}=JSON.parse(fs.readFileSync(await file.path(),'utf8'));
  assert.equal(nodes.length,103);assert.equal(edges.length,113);
  assert.equal(edges.at(-1).kind,'构想');assert.equal(edges.at(-1).from.length,2);
  await click('#nw-private');page.once('dialog',d=>d.accept());await click('[data-remove]');await page.keyboard.press('Escape');
  await click('[data-lens="5"]');await size('.nw-node',102);
  await click('[data-tab=math]');await click('.card');await click('#exploreNet');
  await contains('#nw-panel h2','空六边形');await click('#nw-entry');await contains('#dtitle','六边形');await page.keyboard.press('Escape');
  await click('[data-lens="0"]');await click('#nw-in');await click('#nw-fit');
  for(const w of [320,390,768,900,1024,1440]){
   await page.setViewportSize({width:w,height:844});
   for(let i=0;i<6;i++){
    await click('[data-lens="'+i+'"]');
    assert(await page.evaluate(()=>document.body.scrollWidth<=window.innerWidth),'overflow at '+w);
    if(i===0&&w<400)await size('.nw-node',8);
   }
  }
  assert.equal(errors.length,0);console.log('Graph browser checks passed');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
