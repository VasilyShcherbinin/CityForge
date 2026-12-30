// Check the built file URLs, including cross-links and every full-resolution frame.
import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {pathToFileURL} from 'node:url'
import {chromium} from '../../runs/v2/node_modules/playwright-core/index.mjs'

const root='runs/centre/'
const {level,rows}=JSON.parse(await readFile(root+'comparison.json','utf8'))
assert.equal(rows.length,246)
assert.equal(new Set(rows.map(r=>r.id)).size,246)
const browser=await chromium.launch({channel:'chrome',headless:true})
const errors=[]
try {
  const p=await browser.newPage({viewport:{width:1440,height:950}})
  p.on('pageerror',e=>errors.push(e.message))
  p.setDefaultTimeout(6000)
  await p.goto(pathToFileURL(root+'index.html').href+'#relation/3369797')
  assert.equal(await p.inputValue('#site'),'relation/3369797')
  await p.locator('#slider').fill('50')
  await p.screenshot({path:root+'gallery.png'})
  for(const r of rows){
    await p.selectOption('#site',r.id)
    const record=await p.evaluate(async()=>{
      await Promise.all(Array.from(document.images,i=>i.decode()))
      return [location.hash.slice(1),document.querySelector('#ref').href, ...Array.from(document.images,i=>i.naturalWidth)]
    })
    assert.deepEqual(record,[r.id,new URL(r.evidence.url).href,1024,1024])
  }
  await p.selectOption('#grade','C')
  assert.equal(await p.locator('#site option').count(),Math.max(1,rows.filter(r=>r.grade==='C').length))
  await p.selectOption('#grade','')
  await p.fill('#search','733131-nonexistent')
  assert.equal(await p.locator('main').isVisible(),false)
  await p.fill('#search','Guildhall')
  await p.fill('#search','')
  await p.locator('#audit').click()
  await p.selectOption('#filter','centre')
  assert.equal(await p.textContent('#count'),'246 buildings')
  const audit=JSON.parse(await readFile('runs/quality/'+level+'/audit.json','utf8'))
  assert.equal(audit.buildings.length,4978)
  assert.deepEqual(errors,[])
  const roofs=JSON.parse(await readFile(root+'roofs.json','utf8'))
  const baseline=JSON.parse(await readFile('studies/city-centre/screen06.json','utf8'))
  const issues=Object.keys(roofs).filter(k=>!roofs[k].pass)
  assert.ok(issues.every(k=>baseline[k]&&!baseline[k].passed))
  for(const [file,count,width] of [['followup',90,1024],['angles',13,1440]]){
    await p.goto(pathToFileURL(root+file+'.html').href)
    const list=JSON.parse(await p.locator('#data').textContent())
    assert.equal(list.level,level)
    assert.equal(list.rows.length,count)
    for (const row of list.rows){
      await p.selectOption('#site',row.id)
      const pair=await p.evaluate(async()=>{
        await Promise.all([...document.images].map(i=>i.decode()))
        return [...document.images].map(i=>i.naturalWidth)
      })
      assert.deepEqual(pair,[width,width])
      assert.ok(row.before.includes('SurveyCentre06/'))
      assert.ok(row.after.includes(level+'/'))
    }
    if(file==='followup'){
      await p.selectOption('#issue','flag')
      assert.equal(await p.locator('#site option').count(),issues.length)
      await p.selectOption('#issue','fixed')
      assert.equal(await p.locator('#site option').count(),50-issues.length)
      await p.selectOption('#issue','')
      await p.selectOption('#scope','aerial')
      assert.equal(await p.locator('#site option').count(),10)
      await p.selectOption('#scope','')
      await p.fill('#search','C176')
      assert.equal(await p.locator('#site option').count(),1)
      await p.screenshot({path:root+'followup.png'})
    }
  }
  assert.deepEqual(errors,[])
  // Two unchanged Unreal frames per address, kept at their original 4:3 aspect ratio.
  const preview=await browser.newPage({viewport:{width:1440,height:1180}})
  await preview.goto(pathToFileURL(root+'angles.html').href)
  await preview.evaluate(async()=>{
    const {rows}=JSON.parse(document.querySelector('#data').textContent)
    const capture=(name)=>{
      const pair=rows.find(r=>r.camera===name)
      return '<h2>'+pair.title+'</h2><div><img src="'+pair.before+'"><img src="'+pair.after+'"></div>'
    }
    document.body.innerHTML='<style>body{margin:0;padding:0;width:1440px;background:#141c21}div{display:flex}img{position:static;width:720px;height:540px}h2{margin:0;padding:0 20px;font:500 20px/50px Segoe UI}h2::after{float:right;content:"Before     /     After";color:#9fe1d1;white-space:pre}</style>'+capture('A176')+capture('A209')
    await Promise.all([...document.images].map(i=>i.decode()))
  })
  await preview.screenshot({path:root+'before-after.png'})
  console.log('Verified 246 district pairs, 90 follow-up pairs, 13 additional pairs, evidence links and audit filters')
} finally {await browser.close()}
