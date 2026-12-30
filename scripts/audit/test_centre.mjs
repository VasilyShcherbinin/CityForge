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
  console.log('Verified all 492 captures, evidence links, filters and City Centre selection')
} finally {await browser.close()}
