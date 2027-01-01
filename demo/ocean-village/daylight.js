import * as T from 'three';

// Seamless procedural panorama used for both the sky and the glass reflections.
export function daylight(sunDir){
  const w=1024,h=512,buf=new Uint8Array(w*h*4);
  const rand=()=>T.MathUtils.seededRandom();
  T.MathUtils.seededRandom(5301);
  const noise=Float32Array.from({length:256*256},rand);
  const sample=(x,y)=>noise[((y&255)<<8)+(x&255)];
  function smooth(x,y){
    const x0=Math.floor(x),y0=Math.floor(y);
    let u=x-x0,v=y-y0;
    u=u*u*(3-2*u);v=v*v*(3-2*v);
    return ((1-u)*sample(x0,y0)+u*sample(x0+1,y0))*(1-v)
       +((1-u)*sample(x0,y0+1)+u*sample(x0+1,y0+1))*v;
  }
  const sky=new T.Color(),blue=new T.Color('#4388b9'),haze=new T.Color('#e1e9e7'),white=new T.Color('#fffaf0');
  for(let y=0;y<h;y++){
    const a=Math.PI*(y/h-.5),elev=Math.sin(a);
    for(let x=0;x<w;x++){
      const b=(x/w-.5)*Math.PI*2;
      const dx=Math.cos(a)*Math.cos(b),dz=Math.cos(a)*Math.sin(b);
      const u=dx/(Math.max(elev,0)+.055),v=dz/(Math.max(elev,0)+.055);
      const cloud=.52*smooth(u*1.7,v*2.7)+.28*smooth(u*3.4,v*5.4)
        +.14*smooth(u*7,v*11)+.06*smooth(u*15,v*23);
      const facing=Math.max(0,dx*sunDir.x+elev*sunDir.y+dz*sunDir.z);
      sky.copy(haze).lerp(blue,Math.sqrt(Math.max(0,elev)))
        .lerp(white,T.MathUtils.smoothstep(cloud,.5,.85)*.66*T.MathUtils.smoothstep(elev,.02,.18))
        .lerp(white,Math.pow(facing,10)*.52);

      sky.convertLinearToSRGB();
      let i=4*(x+y*w);
      buf[i]=sky.r*255;buf[i+1]=sky.g*255;buf[i+2]=sky.b*255;buf[i+3]=255;
    }
  }
  const tex=new T.DataTexture(buf,w,h);
  tex.mapping=T.EquirectangularReflectionMapping;
  tex.colorSpace=T.SRGBColorSpace;
  tex.minFilter=tex.magFilter=T.LinearFilter;
  tex.needsUpdate=true;
  return tex;
}
