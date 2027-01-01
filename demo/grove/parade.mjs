// Reuse the street study's actual geometry, camera frames and lettering in Unreal.
import fs from 'node:fs';
import {layout,viewpoints} from './centre/sites.mjs';
import {build} from 'esbuild';
import {chromium} from '../../runs/v2/node_modules/playwright-core/index.mjs';

const root='runs/parade/';
const read=file=>JSON.parse(fs.readFileSync(file));
const pin=read(root+'baseline.json');
if(pin.level!=='SurveyStation06')throw Error('Wrong parent');
const sites=layout(pin,read('runs/centre/poses.json'));
const poses=[...viewpoints(sites),read('runs/station/fit/poses.json')[0]];
if(process.argv.includes('--poses')){
  fs.writeFileSync(root+'poses.json',JSON.stringify(poses,null,2));
  process.exit(0);
}
if(JSON.stringify(poses)!==JSON.stringify(read(root+'poses.json')))throw Error('Changed cameras');
// Export local Three.js buffers after the same builders have run in Chrome.
// Pack the actual sign canvases so the typography survives the engine change.
const entry="import * as T from 'three'; import {install} from './centre/replace.js';\n"+
  sites.map(({key})=>key==='inset'?"import {inset} from './centre/mango.js';":"import "+key+" from './centre/"+key+".js';").join('\n')+
  "\nwindow.assemble=()=>{const scene=new T.Scene(),maps={brick:[new T.Texture(),new T.Texture()],ashlar:[new T.Texture(),new T.Texture()]};"+
  "install(scene,maps,"+JSON.stringify(sites)+",{"+sites.map(s=>s.key).join(',')+"});return {scene,maps}};";
const js=(await build({stdin:{contents:entry,resolveDir:'demo/grove'},bundle:true,write:false})).outputFiles[0].text;
const out='unreal/CityForge/Saved/Parade/';
fs.mkdirSync(out,{recursive:true});
const browser=await chromium.launch({channel:'chrome',headless:true});
try{
  const page=await browser.newPage();
  await page.exposeFunction('saveBlock',(name,bytes)=>fs.writeFileSync(out+name,Buffer.from(bytes,'base64')));
  await page.addScriptTag({content:js});
  const report=await page.evaluate(async()=>{
    const {scene,maps}=window.assemble(),signs=[],parts={};
    scene.updateMatrixWorld(true);
    scene.traverse(m=>{
      if(!m.isMesh)return;
      const mat=m.material;
      if(mat.map?.isCanvasTexture){signs.push(m);return}
      const role=mat.map===maps.brick[0]?'brick':mat.map===maps.ashlar[0]?'ashlar':
        mat.userData.reflect?'window':mat.metalness>.4?'metal':'enamel';
      (parts[role]??=[]).push(m);
    });
    const size=4096,gap=8;
    let x=size,y=size,h=0,atlas=-1,canvas,ctx;
    const flush=()=>window.saveBlock('T_AB_sign'+atlas+'.png',canvas.toDataURL().split(',')[1]);
    for(const m of signs.sort((a,b)=>b.material.map.image.height-a.material.map.image.height)){
      const img=m.material.map.image;
      if(x+img.width+gap>size){x=gap;y+=h+gap*2;h=0}
      if(y+img.height+gap>size){
        if(canvas)await flush();
        atlas++;canvas=document.createElement('canvas');canvas.width=canvas.height=size;
        ctx=canvas.getContext('2d');x=y=gap;
      }
      ctx.drawImage(img,x,y);
      const uv=m.geometry.attributes.uv;
      for(let j=0;j<uv.count;j++)uv.setXY(j,(x+uv.getX(j)*img.width)/size,1-(y+(1-uv.getY(j))*img.height)/size);
      (parts['sign'+atlas]??=[]).push(m);
      x+=img.width+gap*2;h=Math.max(h,img.height);
    }
    await flush();
    const counts={};
    for(const [role,meshes] of Object.entries(parts)){
      const n=meshes.reduce((n,m)=>n+(m.geometry.index?.count??m.geometry.attributes.position.count),0);
      const verts=new Float32Array(8*n);
      let k=0;
      for(const m of meshes){
        const geo=m.geometry.clone().applyMatrix4(m.matrixWorld);
        const {position:p,uv}=geo.attributes;
        const c=m.material.color;
        for(let j=0;j<(geo.index?.count??p.count);j++){
          const i=geo.index?geo.index.getX(j):j;
          verts.set([p.getX(i),-p.getZ(i),p.getY(i),c.r,c.g,c.b,uv?.getX(i)||0,uv?.getY(i)||0],k);
          k+=8;
        }
      }
      const data=new Uint8Array(verts.buffer),chunks=[];
      for(let i=0;i<data.length;i+=32768)chunks.push(String.fromCharCode(...data.subarray(i,i+32768)));
      await window.saveBlock(role+'.bin',btoa(chunks.join('')));
      counts[role]=n/3;
    }
    return {signs:signs.length,counts};
  });
  console.log(report);
  fs.writeFileSync(out+'batches.json',JSON.stringify(report,null,2));
}finally{await browser.close()}
