import * as T from 'three';
import rules from './surfaces.json' with {type:'json'};

// Ordered by siteFinish. Each layer is a repeating tile in metres. Keep the
// material table and shader lookup together so the ground and wall scales agree.
const finishes = {
  plain: .85, brick: .79, buff: .8, tile: .62, stone: .74, paint: .52,
  clay: .68, mortar: .88, glass: .1, ashlar: .69, asphalt: .89, ground: .83,
  grass: .95, slate: .57,
};
export const roles = Object.fromEntries(Object.keys(finishes).map((key,i)=>[key,i]));
const modules = {...rules.modules, slate: rules.modules.tile,
  ground: {width:.6, height:.3, joint:.009}};

export function repeat(role){
  const m=modules[role];
  return m ? [m.width*8,m.height*16] : [4,4];
}

// Linear RG stores tangent normal XY, B roughness and A the albedo multiplier
// divided by two. One sampler handles mixed finishes without splitting meshes.
export function generateTextures(size=512){
  const area=size*size, layers=Object.keys(finishes);
  const pixels=new Uint8ClampedArray(4*area*layers.length);
  const height=new Float32Array(area);
  for(const role of layers){
    const layer=roles[role], m=modules[role], [w,h]=repeat(role);
    const grain=role==='grass' ? .32 : role==='asphalt' ? .23 : role==='paint' ? .045 : .11;
    let seed=231+layer;
    const random=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)-.5;
    const pieces=Float32Array.from({length:128},random);
    for(let y=0;y<size;y++)for(let x=0;x<size;x++){
      const i=x+size*y, offset=4*(area*layer+i);
      const noise=random()+random();
      let relief=0, value=1+grain*noise;
      if(m){
        const v=(y+.5)*16/size, row=Math.floor(v);
        const u=(x+.5)*8/size+.5*(row%2);
        const edge=Math.min(Math.abs(u-Math.round(u))*m.width,Math.abs(v-Math.round(v))*m.height);
        const seam=1-T.MathUtils.smoothstep(edge,m.joint*.21,m.joint*.83);
        const piece=pieces[row*8+Math.floor(u)%8];
        value+=.29*piece-(role==='tile'||role==='slate' ? .57 : .32)*seam;
        relief=.001*piece-.0038*seam;
      }
      height[i]=relief+.004*grain*noise;
      pixels[offset+2]=255*(finishes[role]+grain*noise*.6);
      pixels[offset+3]=128*value;
    }
    // Wrapped central differences, including at the four tile borders.
    const at=(x,y)=>height[(x+size)%size+size*((y+size)%size)];
    for(let y=0;y<size;y++)for(let x=0;x<size;x++){
      const i=4*(area*layer+x+size*y);
      const dx=(at(x-1,y)-at(x+1,y))*size/(2*w);
      const dy=(at(x,y-1)-at(x,y+1))*size/(2*h);
      const scale=127/Math.hypot(dx,dy,1);
      pixels[i]=128+scale*dx;
      pixels[i+1]=128+scale*dy;
    }
  }
  const map=new T.DataArrayTexture(new Uint8Array(pixels.buffer),size,size,layers.length);
  map.wrapS=map.wrapT=T.RepeatWrapping;
  map.magFilter=T.LinearFilter;
  map.minFilter=T.LinearMipmapLinearFilter;
  map.generateMipmaps=true;
  map.anisotropy=4;
  map.needsUpdate=true;
  return map;
}
