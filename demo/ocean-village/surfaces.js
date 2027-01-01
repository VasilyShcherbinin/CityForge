import * as T from 'three';
import rules from './surfaces.json';
import {generateTextures,repeat,roles} from './textures.mjs';

// The same authored colours drive the Blender material slots. Keeping the
// index buffer untouched is important for the inspector's face ownership.
const moduleCode=Object.entries(roles).map(([name,id])=>
  `if(finishId==${id}) period=vec2(${repeat(name).map(v=>v.toFixed(5))});`
).join('\n');

function attributes(mesh){
  const name=mesh.name.replace(/^District_/,'');
  const {count}=mesh.geometry.attributes.position;
  const codes=new Uint8Array(count);
  if(name==='Land')return codes.fill(roles.ground);
  if(name==='Grass')return codes.fill(roles.grass);
  const mix=rules.mixed.find(entry=>entry.names.includes(name));
  if(!mix){
    const role=Object.keys(rules.solid).find(key=>rules.solid[key].some(
      n=>n.startsWith('*')?name.endsWith(n.slice(1)):name===n));
    if(!role)return null;
    return codes.fill(roles[role]);
  }
  const palette=[];
  for(const [role,colors] of Object.entries(mix)){
    if(role==='names')continue;
    // Assembly.scene stores rounded linear bytes on the GLB vertices.
    for(const rgb of colors)palette.push([roles[role],...rgb.map(c=>Math.round(255*(c/255)**2.2))]);
  }
  const color=mesh.geometry.attributes.color;
  for(let i=0;i<count;i++){
    const r=color.getX(i)*255,g=color.getY(i)*255,b=color.getZ(i)*255;
    for(const [code,x,y,z] of palette){
      if(Math.max(Math.abs(x-r),Math.abs(y-g),Math.abs(z-b))<.5)codes[i]=code;
    }
  }
  return codes;
}

const helpers=`
varying float vSurface;
varying vec3 vSite;
float grainHash(vec3 p) {
  p=fract(p*vec3(.1031,.1030,.0973));
  p+=dot(p,p.yxz+33.33);
  return fract((p.x+p.y)*p.z);
}
float weather(vec3 p) {
  vec3 i=floor(p), f=fract(p);
  f=f*f*(3.-2.*f);
  vec3 x=vec3(1,0,0),y=x.zxy,z=x.yzx;
  return mix(mix(mix(grainHash(i),grainHash(i+x),f.x),
                 mix(grainHash(i+y),grainHash(i+x+y),f.x),f.y),
             mix(mix(grainHash(i+z),grainHash(i+x+z),f.x),
                 mix(grainHash(i+y+z),grainHash(i+x+y+z),f.x),f.y),f.z)-.5;
}
`;

const detail=`
int finishId=int(vSurface+.5);
float screenSpan=max(length(dFdx(vSite)),length(dFdy(vSite)));
if(finishId==${roles.glass}){
  vec2 ripple=vec2(weather(vSite*.58),weather(vSite*.71+13.1));
  vec3 warp=mat3(viewMatrix)*vec3(ripple.x,ripple.y,-ripple.x);
  normal=normalize(normal+.013*warp*(1.-smoothstep(.15,.55,screenSpan)));
  roughnessFactor=.105;
  metalnessFactor=.32;
}else if(finishId>0){
  vec3 n=transformNormalByInverseViewMatrix(normal,viewMatrix);
  // Quantise the heading to avoid derivative noise at kilometre offsets.
  vec3 along=vec3(1.,0.,0.), up=vec3(0.,0.,-1.);
  if(abs(n.y)<.65){
    vec2 planar=abs(n.xz);
    bool diagonal=min(planar.x,planar.y)>.414214*max(planar.x,planar.y);
    along=diagonal?vec3(.707107,0.,-.707107*sign(n.x*n.z)):
        (planar.y>planar.x?vec3(1.,0.,0.):vec3(0.,0.,1.));
    up=vec3(0.,1.,0.);
  }
  vec2 period=vec2(4.);
  ${moduleCode}
  float offset=finishId==${roles.buff}?7.5145:2.6;
  vec2 uv=vec2(dot(vSite,along),dot(vSite,up)-up.y*offset)/period;
  vec4 texel=texture(cityTiles,vec3(uv,float(finishId)));
  if(finishId==${roles.brick}||finishId==${roles.buff}||finishId==${roles.ashlar}){
    texel=mix(texel,vec4(.5,.5,.8,.5),smoothstep(.93,.99,abs(n.y)));
  }
  vec2 slope=texel.rg*2.-1.;
  normal=normalize(normal+mat3(viewMatrix)*(along*slope.x+up*slope.y));
  roughnessFactor=texel.b;
  float patina=weather(vSite*vec3(1.5,.45,1.5));
  diffuseColor.rgb*=texel.a*2.*(1.+.16*patina*(1.-smoothstep(.25,.85,screenSpan)));
}
`;

let tiles;
function install(shader){
  shader.uniforms.cityTiles={value:tiles??=generateTextures()};
  shader.vertexShader='attribute float siteFinish; varying float vSurface; varying vec3 vSite;\n'+
    shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\n vSurface=siteFinish; vSite=(modelMatrix*vec4(position,1.)).xyz;');
  shader.fragmentShader='uniform highp sampler2DArray cityTiles;\n'+helpers+shader.fragmentShader
    .replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\n'+detail);
}

export function finish(mesh,sky,role){
  const {geometry}=mesh;
  const codes=role ? new Uint8Array(geometry.attributes.position.count).fill(roles[role]) : attributes(mesh);
  const glass=codes?.includes(roles.glass);
  const material=new T.MeshStandardMaterial({
    vertexColors:!!geometry.attributes.color,flatShading:true,
    roughness:.82,envMap:glass?sky:null,envMapIntensity:.73
  });
  if(codes){
    geometry.setAttribute('siteFinish',new T.BufferAttribute(codes,1));
    material.onBeforeCompile=install;
  }
  if(mesh.name.endsWith('Balustrades')){
    Object.assign(material,{transparent:true,opacity:.22,depthWrite:false,side:T.DoubleSide});
  }
  return material;
}
