import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';
import fs from 'node:fs';
import {chromium} from '../../runs/v2/node_modules/playwright-core/index.mjs';
const unreal=process.argv[2];
if(unreal)assert.match(unreal,/^SurveyParade\d+$/);
const root=unreal?'runs/parade/'+unreal+'/':'runs/three/Centre01/';
const records=JSON.parse(fs.readFileSync('studies/city-centre/three/review.json'));
const browser=await chromium.launch({channel:'chrome',headless:true});
try{
  const page=await browser.newPage({viewport:{width:1536,height:1040}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('requestfailed',r=>errors.push(r.url()));
  await page.goto(pathToFileURL(root+'compare.html').href);
  const check=async key=>{
    await page.evaluate(()=>Promise.all(Array.from(document.images,img=>img.decode())));
    assert.ok(page.url().endsWith('#'+key));
    assert.ok((await page.getAttribute('#b','src')).endsWith('/'+key+'.jpg'));
  };
  for(const record of records){
    await page.selectOption('#sites',record.key);
    await page.click('#front');
    await check(record.key);
    assert.equal(await page.getAttribute('#ref','href'),record.url);
    if(record===records[0])await page.screenshot({path:root+'preview.jpg',quality:94});
    await page.click('#side');
    await check(record.key+'-side');
  }
  for(const [id,name] of [['roof','Rooftops'],['row','Parade'],['tudor','Tudor'],['bank','Bank']]){
    await page.click('#'+id);
    await check(name);
  }
  await page.click('#next');
  await check(records[0].key);
  await page.click('#record');
  const level=unreal||'ThreeCentre01';
  await page.waitForURL('**/'+level+'/index.html#'+records[0].id);
  await page.getByText(unreal?'Compare Unreal renders':'Compare Three.js renders').waitFor({timeout:7000});
  if(unreal){
    const audit='runs/quality/'+level+'/';
    const url=pathToFileURL(audit+'index.html').href;
    await page.goto('about:blank');
    await page.goto(url);
    assert.equal(await page.inputValue('#filter'),'centre');
    assert.equal(await page.textContent('#count'),'246 buildings');
    assert.equal(await page.locator('#grades strong').nth(1).textContent(),'27');
    assert.ok(await page.locator('#grades button').evaluateAll(btns=>btns.every(b=>b.scrollWidth<=b.clientWidth+1)));
    assert.equal(await page.locator('header a').getAttribute('href'),'../../parade/'+level+'/compare.html');
    await page.screenshot({path:audit+'preview.jpg',quality:95});
    await page.selectOption('#filter','parade');
    assert.equal(await page.textContent('#count'),'20 buildings');
    for(const record of records){
      await page.goto(url+'#'+record.id);
      const link=page.getByText('Compare Unreal renders');
      await link.waitFor({timeout:6000});
      assert.equal(await link.getAttribute('href'),'../../parade/'+level+'/compare.html#'+record.key);
    }
  }
  assert.deepEqual(errors,[]);
  console.log('Gallery and audit linked for',records.length,'reviewed elevations');
}finally{await browser.close()}
