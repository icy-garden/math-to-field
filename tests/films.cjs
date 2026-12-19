// Run from the repository root with playwright-core and CHROME_PATH.
const {chromium} = require('playwright-core');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const path = require('node:path');
const films = require('../videos/index.json');

(async () => {
  const browser = await chromium.launch({headless:true, executablePath:process.env.CHROME_PATH});
  try {
    const page = await browser.newPage({viewport:{width:1350,height:880},locale:'zh-CN'});
    page.setDefaultTimeout(6000);
    const errors = [];
    page.on('pageerror',e=>errors.push(e.message));
    const p = selector=>page.locator(selector);
    const ready = id=>page.waitForFunction(id=>{
      const v=document.querySelector('video');
      return v.readyState>=2 && v.currentSrc.endsWith('/'+id+'.mp4');
    },id);
    const shown = ()=>p('#lines button:visible').count();
    const url = pathToFileURL(path.resolve('videos/player.html')).href;
    await page.goto(url);
    await ready(films[0].id);
    assert.equal(await p('#lessons button').count(),films.length);
    assert.equal(await shown(),1);
    assert.equal(await p('#hold').isChecked(),false);
    await p('#toggle').click();
    assert.equal(await shown(),films[0].lines.length);
    await p('#lines button').nth(2).click();
    await page.waitForFunction(t=>document.querySelector('video').currentTime>=t,films[0].lines[2][0]);
    await p('#toggle').click();
    await page.waitForFunction(()=>document.querySelectorAll('#lines button:not([hidden])').length===3);
    await p('#speed').selectOption('.75');
    assert.equal(await p('video').evaluate(v=>v.playbackRate),.75);
    await p('#again').click();
    await p('#hold').check();
    async function prediction(f,j) {
      const n = f.beats.ask[j], start=f.think[j];
      await p('video').evaluate((v,t)=>{v.currentTime=t-.5;return v.play()},start);
      await p('#prompt').waitFor({state:'visible'});
      assert.equal(await p('#question').innerText(),f.lines[n-1][1]);
      assert.equal(await shown(),n);
      const t = await p('video').evaluate(v=>v.paused && v.currentTime);
      assert.ok(t>=start && t<f.lines[n][0]);
      assert.equal(await p('video').evaluate(v=>v.controls),false);
      if(f===films[0])await p('#continue').click();
      else await p('video').click();
      await p('#prompt').waitFor({state:'hidden'});
      assert.equal(await p('video').evaluate(v=>v.controls),true);
      await page.waitForFunction(t=>document.querySelector('video').currentTime>t,f.lines[n][0]);
      assert.equal(await p('#prompt').isVisible(),false);
    }
    await prediction(films[0],0);
    await p('#back').click();
    await page.waitForFunction(n=>document.querySelectorAll('#lines button:not([hidden])').length<n,films[0].beats.ask[0]);
    await p('#next').click();
    await ready(films[1].id);
    assert.equal(await shown(),1);
    await p('#search').fill('六边形');
    await p('#lessons button').first().click();
    await ready('hex');
    await page.setViewportSize({width:390,height:840});
    await p('#speed').selectOption('1.5');
    await prediction(films.find(f=>f.id==='hex'),0);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await p('#search').fill('');
    await p('#hold').uncheck();
    for(const [i,f] of films.entries()){
      await p('#lessons button').nth(i).click();
      await ready(f.id);
      assert.equal(await p('h1').innerText(),f.title);
      assert.equal(await shown(),1);
    }
    assert.deepEqual(errors,[]);
    console.log('Offline playback, prediction pauses, transcripts and navigation OK for',films.length,'titles');
  } finally {
    await browser.close();
  }
})();
