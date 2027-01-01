// Exercise the offline viewer and record all twelve comparison views in Chrome.
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
import {chromium} from '../../runs/v2/node_modules/playwright-core/index.mjs';

const root='runs/three/';
const errors=[];
const browser=await chromium.launch({channel:'chrome',headless:true});
try {
  const page=await browser.newPage({viewport:{width:1600,height:1200}});
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});
  page.on('request',req=>{if(/^https?:/.test(req.url()))errors.push(req.url());});
  await page.goto(pathToFileURL(root+'index.html').href);
  await page.locator('#loader').waitFor({state:'hidden',timeout:90000});
  // Match the study's 4:3 framing independently of header and footer size.
  await page.addStyleTag({content:'body{display:block}header,footer{display:none}main{height:100vh}'});
  const count=await page.locator('select option').count();
  assert.equal(count,12);
  const captures=new Set();
  for(let i=1;i<=count;i++){
    const id='B'+String(i).padStart(2,'0');
    assert.equal(await page.inputValue('select'),id);
    await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
    const [download]=await Promise.all([
      page.waitForEvent('download'),page.locator('#save').evaluate(button=>button.click())
    ]);
    assert.equal(download.suggestedFilename(),'Southampton-'+id+'.png');
    await download.saveAs(root+id+'.png');
    const png=fs.readFileSync(root+id+'.png');
    assert.equal(png.readUInt32BE(16),1600);
    assert.equal(png.readUInt32BE(20),1200);
    assert.ok(png.length>100000,'Empty render '+id);
    captures.add(createHash('sha256').update(png).digest('hex'));
    await page.keyboard.press('ArrowRight');
  }
  assert.equal(captures.size,count);
  assert.equal(await page.inputValue('select'),'B01');
  assert.deepEqual(errors,[]);
  console.log('Verified 12 offline camera views and PNG downloads');
}finally{
  await browser.close();
}
