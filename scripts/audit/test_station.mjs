// Check the audit links and export paired views at identical scale.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import {chromium} from '../../runs/v2/node_modules/playwright-core/index.mjs'

const level=process.argv[2]
assert.match(level,/^SurveyStation[A-Za-z0-9]+$/)
const root='runs/station/fit/'
const audit='runs/quality/'+level+'/'
const read=dir=>JSON.parse(readFileSync(dir+'audit.json','utf8')).buildings
const prior=read('runs/quality/SurveyStation04/')
const current=read(audit)
const touched=current.filter((r,i)=>JSON.stringify(r)!==JSON.stringify(prior[i]))
assert.deepEqual(touched.map(r=>r.id).sort(),['way/190710068'])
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
  assert.equal(names.length,11)
  for(const name of names){
    await page.locator('nav a[href="#'+name+'"]').click()
    await page.waitForFunction(name=>document.images[1].src.endsWith('/'+name+'.png'),name)
    const ref=await page.evaluate(name=>data.photos.find(p=>p.camera===name),name)
    if(ref){
      await page.evaluate(async()=>Promise.all([...document.images].map(i=>i.decode())))
      assert.ok((await page.locator('img').first().getAttribute('src')).endsWith('/refs/'+ref.file))
      assert.equal(await page.locator('#credit a').first().getAttribute('href'),ref.url)
      await page.locator('section').screenshot({path:root+level+'/'+name+'-photo.jpg',quality:96})
      await page.locator('button').click()
    }
    const files=await page.evaluate(async()=>{
      const pose=data.views.find(v=>document.images[1].src.endsWith('/'+v.name+'.png'))
      const [w,h]={Facey:[2348,3708],Flank:[2560,2400],Crossing:[2560,1792]}[pose.name]||[2560,2480]
      for(const im of document.images){
        await im.decode()
        if(im.naturalWidth!==w || im.naturalHeight!==h) throw Error(im.src)
      }
      return [...document.images].map(i=>i.src)
    })
    assert.ok(files[0].endsWith('/SurveyStation04/'+name+'.png'))
    assert.ok(files[1].endsWith('/'+level+'/'+name+'.png'))
    await page.locator('section').screenshot({path:root+level+'/'+name+'.jpg',quality:95})
  }
  assert.deepEqual(errors,[])
  console.log('Checked one linked record, eleven pairs and three photo comparisons')
} finally {
  await browser.close()
}
