import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {chromium} from '../../runs/v2/node_modules/playwright-core/index.mjs';
import {layout,viewpoints} from '../../demo/grove/centre/sites.mjs';

const root='runs/three/Centre01/';
const read=file=>JSON.parse(fs.readFileSync(file));
const sites=layout(read(root+'baseline.json'),read('runs/centre/poses.json'));
const poses=viewpoints(sites);
const mode=process.argv.includes('--before')?'before':'after';
const dest=root+mode+'/';
fs.mkdirSync(dest,{recursive:true});
const browser=await chromium.launch({channel:'chrome',headless:true});
const errors=[],results=[];
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
try{
  const page=await browser.newPage({viewport:{width:1400,height:1000}});
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{
    if(m.type()==='error')errors.push(m.text().slice(0,900));
    if(m.text().startsWith('Centre'))console.log(m.text());
  });
  page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url());});
  page.setDefaultTimeout(65000);
  await page.goto(pathToFileURL(root+'index.html').href);
  await page.waitForFunction(()=>document.querySelector('#loader').hidden||document.querySelector('#loader').textContent.includes('Cannot'));
  assert.deepEqual(errors,[]);
  assert.equal(await page.locator('#compare').getAttribute('href'),'compare.html#beatnik');
  assert.equal(await page.locator('#detail').isVisible(),false);
  assert.equal(await page.locator('select option').count(),49+poses.length);
  const draw=()=>page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
  await draw();
  await page.screenshot({path:dest+'viewer.jpg',quality:93});
  await page.addStyleTag({content:'body{display:block}header,footer,#detail{display:none}main{height:100vh}'});
  for(const {name,size:[width,height]} of poses){
    await page.setViewportSize({width,height});
    await page.selectOption('select',name,{force:true});
    await draw();
    const bytes=await page.screenshot({type:'jpeg',quality:94});
    assert.ok(bytes.length>15000);
    fs.writeFileSync(dest+name+'.jpg',bytes);
    const sha256=hash(bytes);
    results.push({name,sha256});
    assert.deepEqual(errors,[]);
  }
  assert.equal(new Set(results.map(r=>r.sha256)).size,poses.length);
  const controls=['G04','Dial'];
  const survey=read('runs/three/SurveyTower02/scene.json').poses;
  const surveyViews=process.argv.includes('--all')?survey:survey.filter(p=>controls.includes(p.name));
  for(const {name:view,source} of surveyViews){
    await page.selectOption('select',view,{force:true});
    await page.waitForFunction(()=>document.querySelector('#status').dataset.state!=='loading');
    assert.equal(await page.getAttribute('#status','data-state'),source?'ready':'unavailable',view);
    assert.equal(await page.locator('#detail').getAttribute('hidden'),null);
    await draw();
    if(controls.includes(view))await page.screenshot({path:dest+view+'.jpg',quality:91});
    assert.deepEqual(errors,[]);
  }
  fs.writeFileSync(dest+'verified.json',JSON.stringify(results,null,2));
  console.log(mode,results.length,'distinct views and',surveyViews.length,'survey controls');
}finally{await browser.close()}
