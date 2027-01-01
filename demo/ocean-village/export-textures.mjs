// Export the same Three.js tiles used at runtime as untagged, linear PNG maps.
import {createHash} from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import {crc32,deflateSync} from 'node:zlib';
import {generateTextures,repeat,roles} from './textures.mjs';

const output=path.resolve(process.argv[2]??'runs/three/textures');
const {data,width,height}=generateTextures().image;
fs.mkdirSync(output,{recursive:true});

function uint(value){
  const b=Buffer.alloc(4);
  b.writeUInt32BE(value);
  return b;
}

function chunk(name,bytes){
  const body=Buffer.concat([Buffer.from(name),bytes]);
  return Buffer.concat([uint(bytes.length),body,uint(crc32(body))]);
}

function save(file,pixels,channels){
  // PNG filter 0, 8 bits per channel, grayscale or RGB.
  const header=Buffer.concat([uint(width),uint(height),Buffer.from([8,channels===1?0:2,0,0,0])]);
  const stride=width*channels;
  const rows=Buffer.alloc(height*(stride+1));
  for(let y=0;y<height;y++){
    const start=(height-1-y)*stride;
    rows.set(pixels.subarray(start,start+stride),y*(stride+1)+1);
  }
  const png=Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),
    chunk('IHDR',header),chunk('IDAT',deflateSync(rows)),chunk('IEND',Buffer.alloc(0))]);
  fs.writeFileSync(path.join(output,file),png);
  return {file,sha256:createHash('sha256').update(png).digest('hex')};
}

const manifest={};
const count=width*height;
for(const [role,layer] of Object.entries(roles)){
  if(role==='glass'||role==='plain')continue;
  const normal=new Uint8Array(3*count),roughness=new Uint8Array(count),modulation=new Uint8Array(count);
  for(let i=0;i<count;i++){
    const j=4*(layer*count+i), x=data[j]/127.5-1, y=data[j+1]/127.5-1;
    normal[3*i]=data[j];
    normal[3*i+1]=data[j+1];
    normal[3*i+2]=Math.round(127.5*(1+Math.sqrt(Math.max(0,1-x*x-y*y))));
    roughness[i]=data[j+2];
    modulation[i]=data[j+3];
  }
  manifest[role]={
    repeat_m:repeat(role),
    modulation:save(role+'-modulation.png',modulation,1),
    normal:save(role+'-normal.png',normal,3),
    roughness:save(role+'-roughness.png',roughness,1),
  };
}
fs.writeFileSync(path.join(output,'textures.json'),JSON.stringify(manifest,null,2)+'\n');
console.log('Wrote',Object.keys(manifest).length,'material sets to',output);
