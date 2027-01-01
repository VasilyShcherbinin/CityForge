// Exercise the local comparison and export a labelled contact sheet.
import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'
import {chromium} from '../../runs/v2/node_modules/playwright-core/index.mjs'

const portrait=process.argv.includes('--portrait')
const grove=process.argv.includes('--grove')
const precinct=process.argv.includes('--precinct')
const root = precinct?'runs/precinct/':grove?'runs/grove/':portrait?'runs/portrait/':'runs/benchmark/'
const browser = await chromium.launch({channel:'chrome', headless:true})
try {
  const page = await browser.newPage({viewport:{width:1440,height:960}})
  const errors = []
  page.on('pageerror',e=>errors.push(e.message))
  page.setDefaultTimeout(6000)
  await page.goto(pathToFileURL(root+'index.html').href)
  assert.equal(await page.locator('#rows tr').count(),precinct?16:grove?14:10)
  const pairs = []
  for (let i=1;i<=(precinct?24:grove?12:portrait?10:5);i++) {
    assert.equal(await page.inputValue('#cam'),'B'+String(i).padStart(2,'0'))
    pairs.push(await page.evaluate(async()=>{
      const src = await Promise.all(['left','right'].map(async id=>{
        const img=document.getElementById(id)
        await img.decode()
        if(img.naturalWidth!==3200 || img.naturalHeight!==2400) throw Error(img.src)
        return img.src
      }))
      return [document.querySelector('#cam option:checked').textContent,...src]
    }))
    await page.click('#next')
  }
  assert.equal(await page.inputValue('#cam'),'B01')
  await page.locator('#split').press('Home')
  assert.equal(await page.locator('#boundary').evaluate(e=>e.style.left),'0%')
  assert.deepEqual(errors,[])
  await page.setViewportSize({width:1600,height:648*pairs.length})
  await page.evaluate(async pairs=>{
    const sheet=document.createElement('main')
    sheet.style.cssText='max-width:none;width:1600px;padding:0'
    document.body.replaceChildren(sheet)
    for(const [name,before,after] of pairs){
      const heading=document.createElement('div')
      heading.style.cssText='font:600 20px/48px system-ui;padding:0 20px'
      heading.textContent=name+'   /   Before and after'
      sheet.append(heading)
      for(const src of [before,after]){
        const img=new Image(800,600)
        img.src=src
        img.style.verticalAlign='top'
        await img.decode()
        sheet.append(img)
      }
    }
  },pairs)
  await page.screenshot({path:root+'before-after.jpg',quality:94})
  await page.screenshot({path:root+(precinct?'entrance.jpg':'prudential.jpg'),quality:94,clip:{x:0,y:0,width:1600,height:648}})
  if(portrait || grove || precinct) {
    const picks = precinct
      ? [['john-lewis',1],['arundel',3],['portland',4],['amphitheatre',5],['garden',6],['cinema',7],['watermark',8],['bridge',10],['deck',14],['aerial',15],['bargate',16],['gate-north',17],['gallery',19],['interior',21]] : grove
      ? [['guildhall',2],['east-park',10],['avenue',4],['canopy',11]]
      : [['guildhall',2],['shops',6],['elevation',8],['park',1]]
    for(const [name,row] of picks){
      await page.screenshot({path:root+name+'.jpg',quality:94,clip:{x:0,y:648*row,width:1600,height:648}})
    }
  }
  console.log('Verified camera pairs, slider and performance table')
} finally {
  await browser.close()
}
