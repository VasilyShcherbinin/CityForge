// Exercise photo links, the camera deep link and the scoped audit on local files.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import {chromium} from '../../runs/v2/node_modules/playwright-core/index.mjs'

const level=process.argv[2]
assert.match(level,/^SurveyPrecinct[A-Za-z0-9]+$/)
const root='runs/quality/'+level+'/'
const read=path=>JSON.parse(readFileSync(path,'utf8')).buildings
const prior=read('runs/quality/SurveyCentre10/audit.json')
const rows=read(root+'audit.json')
assert.equal(rows.length,4978)
const reviewed=rows.filter(r=>r.tags.includes('precinct'))
assert.equal(reviewed.length,12)
assert.equal(reviewed.filter(r=>r.grade==='P').length,8)
for(const [i,r] of rows.entries()){
  if(!reviewed.includes(r)) assert.deepEqual(r,prior[i])
  else {
    assert.equal(r.id,prior[i].id)
    for(const key of ['flags','fit','outline','centre']) assert.deepEqual(r[key],prior[i][key])
  }
}
const browser=await chromium.launch({channel:'chrome'})
try{
  const page=await browser.newPage({viewport:{width:1400,height:940}})
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.setDefaultTimeout(7000)
  const base=pathToFileURL(root+'index.html')
  for(const r of reviewed){
    await page.goto(base.href+'#'+r.id)
    const target=new URL(r.comparison,base)
    await page.waitForFunction(url=>Array.from(document.querySelectorAll('#detail a')).some(a=>a.href===url),target.href)
  }
  await page.goto(pathToFileURL('runs/precinct/photos.html').href)
  const sections=await page.locator('section').evaluateAll(nodes=>nodes.map(n=>'#'+n.id))
  assert.deepEqual(sections.sort(),reviewed.map(r=>new URL(r.comparison,base).hash).sort())
  await page.evaluate(async()=>{
    for(const img of document.images){
      img.loading='eager'
      await img.decode()
    }
  })
  assert.equal(await page.locator('figure:nth-child(2) img').count(),31)
  const photos=await page.locator('figure:first-child img').count()
  await page.goto(pathToFileURL('runs/precinct/index.html').href+'#B09')
  assert.equal(await page.inputValue('#cam'),'B09')
  assert.deepEqual(errors,[])
  console.log('Verified 12 reviews, 31 renders, '+photos+' local photo panels and 4966 unchanged records')
} finally {
  await browser.close()
}
