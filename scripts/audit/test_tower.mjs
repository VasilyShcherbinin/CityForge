// Check the audit links and export paired views at identical scale.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import {chromium} from '../../runs/v2/node_modules/playwright-core/index.mjs'

const level=process.argv[2]
assert.match(level,/^SurveyTower[A-Za-z0-9]+$/)
const root='runs/tower/'
const audit='runs/quality/'+level+'/'
const read=dir=>JSON.parse(readFileSync(dir+'audit.json','utf8')).buildings
const prior=read('runs/quality/SurveyPrecinct03/')
const current=read(audit)
const touched=current.filter((r,i)=>JSON.stringify(r)!==JSON.stringify(prior[i]))
assert.deepEqual(touched.map(r=>r.id).sort(),['way/251061517','way/251430771','way/251430777'])
const browser=await chromium.launch({channel:'chrome'})
try{
  const page=await browser.newPage({viewport:{width:1520,height:1100}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.setDefaultTimeout(6500)
  const base=pathToFileURL(audit+'index.html')
  for(const r of touched){
    await page.goto(base.href+'#'+r.id)
    await page.waitForFunction(url=>Array.from(document.querySelectorAll('#detail a')).some(a=>a.href===url),new URL(r.comparison,base).href)
  }
  await page.goto(pathToFileURL(root+'index.html').href)
  const names=await page.locator('nav a').evaluateAll(links=>links.map(a=>a.hash.slice(1)))
  assert.equal(names.length,8)
  for(const name of names){
    await page.locator('nav a[href="#'+name+'"]').click()
    await page.waitForFunction(name=>document.images[1].src.endsWith('/'+name+'.png'),name)
    const files=await page.evaluate(async()=>{
      for(const im of document.images){
        await im.decode()
        if(im.naturalWidth!==2560 || im.naturalHeight!==2480) throw Error(im.src)
      }
      return [...document.images].map(i=>i.src)
    })
    assert.ok(files[0].endsWith('/SurveyPrecinct03/'+name+'.png'))
    assert.ok(files[1].endsWith('/'+level+'/'+name+'.png'))
    await page.locator('section').screenshot({path:root+level+'/'+name+'.jpg',quality:95})
  }
  assert.deepEqual(errors,[])
  console.log('Checked three linked records and eight pairs')
} finally {
  await browser.close()
}
