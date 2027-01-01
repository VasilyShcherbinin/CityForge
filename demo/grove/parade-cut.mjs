// Feed the same indexed face selection back to Blender, preserving all other
// coordinates in their original centimetre precision.
import fs from 'node:fs';
import * as T from 'three';
import {detail,replaceFront} from './centre/cut.mjs';
import {layout} from './centre/sites.mjs';

const read=file=>JSON.parse(fs.readFileSync(file));
const sites=layout(read('runs/parade/baseline.json'),read('runs/centre/poses.json'));
const stage='unreal/CityForge/Saved/Parade/';
if(process.argv.includes('--list')){
  const scene=read('runs/parade/SurveyStation06/surfaces.json');
  console.log(JSON.stringify(Object.values(scene).map(a=>a[0]).filter(n=>detail.test(n))));
}else{
  const name=process.argv[2];
  if(!detail.test(name))throw Error(name);
  const original=new Float32Array(new Uint8Array(fs.readFileSync(stage+'input.bin')).buffer);
  const attr=new T.BufferAttribute(original.slice(),3);
  const geometry=new T.BufferGeometry().setAttribute('position',attr);
  const removed=replaceFront(geometry,sites,name);
  const mask=new Uint8Array(attr.count/3);
  if(removed){
    mask.fill(1);
    const keep=geometry.index.array;
    for(let i=0;i<keep.length;i+=3)mask[keep[i]/3]=0;
  }
  const offsets=[];
  for(let j=0;j<attr.count;j++){
    if(attr.getX(j)!==original[j*3]||attr.getZ(j)!==original[j*3+2]){
      offsets.push([j,attr.getX(j),-attr.getZ(j)]);
    }
  }
  fs.writeFileSync(stage+'cut.bin',mask);
  console.log(JSON.stringify(offsets));
}
