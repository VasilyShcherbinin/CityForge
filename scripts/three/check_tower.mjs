// Exercise the standalone SurveyTower02 file, including actual browser exports.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {chromium} from '../../runs/v2/node_modules/playwright-core/index.mjs';

const root='runs/three/SurveyTower02/';
const read=name=>JSON.parse(fs.readFileSync(root+name));
const scene=read('scene.json');
const errors=[], results=[], fingerprints=new Set();
const digest=data=>createHash('sha256').update(data).digest('hex');
const browser=await chromium.launch({channel:'chrome',headless:true});
try{
  const page=await browser.newPage({viewport:{width:1280,height:980}});
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,900));});
  page.on('request',req=>{if(/^https?:/.test(req.url()))errors.push(req.url());});
  page.setDefaultTimeout(90000);
  await page.goto(pathToFileURL(root+'index.html').href);
  await page.locator('#loader').waitFor({state:'hidden'});
  const wait=()=>page.waitForFunction(()=>['ready','unavailable','error'].includes(document.querySelector('#status').dataset.state));
  await wait();
  assert.equal(await page.inputValue('select'),'Dial');
  assert.equal(await page.locator('select option').count(),49);
  const draw=()=>page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
  const download=async(id,file)=>{
    const [item]=await Promise.all([page.waitForEvent('download'),
      page.locator(id).evaluate(button=>button.click())]);
    await item.saveAs(root+file);
    return fs.readFileSync(root+file);
  };
  const ply=await download('#ply','Dial.ply');
  const header=ply.subarray(0,1600).toString('ascii').split('end_header\n')[0]+'end_header\n';
  const count=Number(header.match(/element vertex (\d+)/)[1]);
  assert.ok(count>50000);
  assert.equal(ply.length,header.length+count*17*4);
  for(let offset=header.length;offset<ply.length;offset+=17*4){
    const f=i=>ply.readFloatLE(offset+i*4);
    for(let i=0;i<17;i++)assert.ok(Number.isFinite(f(i)));
    assert.ok(Math.abs(Math.hypot(f(13),f(14),f(15),f(16))-1)<.0001);
    assert.ok(f(12)<f(10) && f(10)<=f(11)+.001);
  }
  await page.screenshot({path:root+'viewer.jpg',quality:94});
  await page.mouse.move(670,400);
  await page.mouse.down();
  await page.mouse.move(865,440,{steps:6});
  await page.mouse.up();
  await draw();
  await page.screenshot({path:root+'orbit.jpg',quality:94});
  await page.click('#reset');
  await page.addStyleTag({content:'body{display:block}header,footer,#detail{display:none}main{height:100vh}'});
  for(const pose of scene.poses){
    const [w,h]=pose.size;
    await page.setViewportSize({width:w,height:h});
    await page.selectOption('select',pose.name,{force:true});
    await wait();
    await draw();
    const state=await page.getAttribute('#status','data-state');
    assert.equal(state,pose.source?'ready':'unavailable',pose.name);
    const label=await page.textContent('#status');
    if(pose.source)assert.ok(parseInt(label.replaceAll(',',''))>1000,pose.name);
    const png=await download('#save',pose.name+'.png');
    assert.deepEqual([png.readUInt32BE(16),png.readUInt32BE(20)],pose.size);
    assert.ok(png.length>50000);
    const hash=digest(png);
    fingerprints.add(hash);
    if(['Dial','Havelock','W02','G12'].includes(pose.name)){
      await page.locator('#splats').evaluate(button=>button.click());
      await draw();
      const base=await download('#save',pose.name+'-materials.png');
      assert.notEqual(hash,digest(base));
      await page.locator('#splats').evaluate(button=>button.click());
    }
    results.push({view:pose.name,sha256:hash,detail:label});
    console.log(pose.name,label);
    assert.deepEqual(errors,[]);
  }
  assert.equal(fingerprints.size,49);
  fs.writeFileSync(root+'verified.json',JSON.stringify({level:scene.level,ply:count,views:results},null,2));
}finally{
  await browser.close();
}
