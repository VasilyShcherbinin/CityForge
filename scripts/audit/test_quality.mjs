// Exercise the generated local files with an isolated Chrome profile.
import assert from 'node:assert/strict'
import {mkdtemp, readFile, rm} from 'node:fs/promises'
import {pathToFileURL} from 'node:url'
import {chromium} from '../../runs/v2/node_modules/playwright-core/index.mjs'

const root='runs/quality/drive/'
const url=pathToFileURL(root+'index.html').href
const profile=await mkdtemp('runs/quality/profile-')
const errors=[]
let browser
async function launch() {
  browser=await chromium.launchPersistentContext(profile,{
    channel:'chrome',headless:true,viewport:{width:1400,height:860}
  })
  const p=await browser.newPage()
  p.setDefaultTimeout(5000)
  p.on('pageerror',error=>errors.push(error.message))
  await p.goto(url)
  return p
}
try {
  let p=await launch()
  assert.equal(await p.textContent('#count'),'4,978 buildings')
  await p.screenshot({path:'runs/quality/plan.png'})
  await p.selectOption('#filter','start')
  await p.locator('#grades button').nth(4).click()
  assert.equal(await p.textContent('#count'),'1 building')
  const canvas=await p.locator('canvas').boundingBox()
  await p.mouse.click(canvas.x+canvas.width/2,canvas.y+canvas.height/2)
  assert.equal(await p.textContent('#detail h2'),'Empress Heights')
  await p.screenshot({path:'runs/quality/empress.png'})
  await p.click('#detail .primary')
  await p.selectOption('#choice','B')
  await p.fill('#comment','Synthetic local test <b>plain text</b>')
  await p.fill('#source','Test camera')
  await p.click('#review .primary')
  assert.equal(await p.textContent('#count'),'0 buildings')
  await browser.close()
  p=await launch()
  await p.selectOption('#filter','reviewed')
  assert.equal(await p.textContent('#count'),'1 building')
  await p.click('#results button')
  assert.equal(await p.textContent('#detail .badge'),'B')
  assert.equal(await p.textContent('#detail .note'),'Synthetic local test <b>plain text</b>')
  await p.click('#backup')
  const [download]=await Promise.all([p.waitForEvent('download'),p.click('#export')])
  const json=await readFile(await download.path())
  assert.equal(JSON.parse(json).reviews[0].id,'way/31119372')
  const [csv]=await Promise.all([p.waitForEvent('download'),p.click('#csv')])
  assert.match(await readFile(await csv.path(),'utf8'),/"way\/31119372".*"B","D"/)
  await p.click('#io form button')
  await p.click('#detail .primary')
  p.once('dialog',dialog=>dialog.accept())
  await p.click('#undo')
  assert.equal(await p.textContent('#count'),'0 buildings')
  await p.click('#backup')
  await p.setInputFiles('#file',{name:'reviews.json',mimeType:'application/json',buffer:json})
  await p.waitForSelector('#results button')
  assert.equal(await p.textContent('#count'),'1 building')
  await p.click('#clear')
  await p.fill('#search','100 Canute Road')
  await p.click('#results button')
  assert.equal(await p.textContent('#detail h2'),'Union Castle House')
  assert.equal(await p.textContent('#detail .badge'),'B')
  const comparisons=await p.evaluate(()=>JSON.parse(document.querySelector('#data').textContent)
    .buildings.map(r=>r.comparison).filter(Boolean))
  assert.ok(comparisons.length)
  for(const link of new Set(comparisons)) {
    await p.goto(link)
    await p.reload()
    assert.equal(await p.inputValue('#view'),link.split('/').at(-1))
    assert.equal(await p.inputValue('#result'),'CityDetail')
    assert.ok(await p.evaluate(()=>[...document.images].every(img=>img.naturalWidth>0)))
  }
  await p.goto(pathToFileURL('runs/quality/v2/index.html').href+'#way/184359502')
  assert.equal(await p.textContent('#detail .badge'),'D')
  await p.click('#detail button')
  await p.selectOption('#filter','reviewed')
  assert.equal(await p.textContent('#count'),'0 buildings')
  assert.deepEqual(errors,[])
  console.log('Passed map selection, search, grades, Chrome restart, export, reset, import and',
    new Set(comparisons).size,'Unreal cameras')
} finally {
  await browser?.close()
  await rm(profile,{recursive:true,force:true})
}
