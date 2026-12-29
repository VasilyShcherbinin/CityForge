import * as T from 'three';
import rules from './surfaces.json';

// The same authored colours drive the Blender material slots. Keeping the
// index buffer untouched is important for the inspector's face ownership.
const roles={brick:1,buff:2,tile:3,stone:4,paint:5,clay:6,mortar:7,glass:8,ashlar:9,asphalt:10};
const moduleCode=Object.entries(rules.modules).map(([role,m])=>
  `if(finishId==${roles[role]})moduleSize=vec3(${m.width},${m.height},${m.joint});`
).join('\n');
function attributes(mesh){
  const name=mesh.name.replace(/^District_/,'');
  const {count}=mesh.geometry.attributes.position;
  const codes=new Uint8Array(count);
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
float paneReflection=0.;
float screenSpan=max(length(dFdx(vSite)),length(dFdy(vSite)));
if(finishId==8){
  // Small departures from planarity break up broad bands of reflected sky.
  if(screenSpan<.55){
    vec2 ripple=vec2(weather(vSite*.58),weather(vSite*.71+13.1));
    vec3 warp=mat3(viewMatrix)*vec3(ripple.x,ripple.y,-ripple.x);
    normal=normalize(normal+.013*warp*(1.-smoothstep(.15,.55,screenSpan)));
  }
  float grazing=1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.);
  paneReflection=.095+.68*pow(grazing,5.);
}else if(finishId>0 && screenSpan<.85){
  float streak=weather(vSite*vec3(1.5,.45,1.5));
  bool mineral=finishId==4 || finishId==9 || finishId==10;
  float scale= mineral?78.:32.;
  float grain=0.;
  if(screenSpan*scale<1.5)
    grain=weather(vSite*scale)*(1.-smoothstep(.32,1.5,screenSpan*scale));
  float amount=(finishId==5?.10:finishId==4?.30:.22)*(1.-smoothstep(.25,.85,screenSpan));
  vec3 tint=diffuseColor.rgb;
  if(finishId==7)tint=mix(tint,vec3(.49,.37,.29),.11);
  tint*=1.+amount*(streak+.8*grain);
  if((finishId<=3 || finishId==9) && screenSpan<.12){
    // A continuous projection based on the derivative normal swims at
    // kilometre offsets. Pick the nearest axis or diagonal instead.
    vec3 n=transformNormalByInverseViewMatrix(normal,viewMatrix);
    bool tile=finishId==3;
    vec3 moduleSize=vec3(1.);
    ${moduleCode}
    vec2 size=moduleSize.xy;
    vec2 planar=abs(n.xz);
    bool diagonal=min(planar.x,planar.y)>.414214*max(planar.x,planar.y);
    vec3 along=diagonal?vec3(.707107,0.,-.707107*sign(n.x*n.z)):
        (planar.y>planar.x?vec3(1.,0.,0.):vec3(0.,0.,1.));
    float x=dot(vSite,along);
    float z=(vSite.y-(finishId==2?7.5145:2.6))/max(.25,length(n.xz));
    vec2 uv=vec2(x,z)/size;
    uv.x+=.5*mod(floor(uv.y),2.);
    vec2 edge=(.5-abs(fract(uv)-.5))*size;
    float joint=min(edge.x,edge.y);
    float blur=max(.0005,screenSpan*.45);
    float halfJoint=.5*moduleSize.z;
    float seam=(1.-smoothstep(halfJoint-blur,halfJoint+blur,joint))
      *min(1.,halfJoint/blur);
    float fade=(1.-smoothstep(.026,.095,screenSpan))*(1.-smoothstep(.93,.99,abs(n.y)));
    vec3 piece=tint*(.82+.36*grainHash(vec3(floor(uv),1.)));
    vec3 grout=tile?tint*.4:finishId==9?tint*.76:mix(tint,vec3(.40,.35,.29),.72);
    piece=mix(piece,grout,seam);
    // Local bevel at visible joint shoulders. No extra texture or derivatives.
    if(screenSpan<.021 && joint<halfJoint+.006){
      vec3 up=normalize(vec3(0.,1.,0.)-n*n.y+vec3(0.00001,0.,0.));
      vec2 side=sign(fract(uv)-.5);
      vec3 slope=edge.x<edge.y?along*side.x:up*side.y;
      float bevel=1.-smoothstep(0.,.006,abs(joint-halfJoint));
      normal=normalize(normal+mat3(viewMatrix)*slope*(.21*fade*bevel*
        (1.-smoothstep(.003,.021,screenSpan))));
    }
    tint=mix(tint,piece,fade);
  }
  diffuseColor.rgb=tint;
}
`;

function install(shader){
  shader.vertexShader='attribute float siteFinish; varying float vSurface; varying vec3 vSite;\n'+
    shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\n vSurface=siteFinish; vSite=(modelMatrix*vec4(position,1.)).xyz;');
  shader.fragmentShader=helpers+shader.fragmentShader
    .replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\n'+detail)
    .replace('#include <lights_phong_fragment>',`#include <lights_phong_fragment>
      if(finishId==8){material.specularColor=vec3(.24,.28,.32);material.specularShininess=76.;}`)
    .replace('#include <envmap_fragment>','specularStrength*=paneReflection;\n#include <envmap_fragment>');
}

export function finish(mesh,sky){
  const codes=attributes(mesh);
  const glass=codes?.includes(roles.glass);
  const material=new T.MeshPhongMaterial({
    vertexColors:!!mesh.geometry.attributes.color,flatShading:true,
    specular:0x121516,shininess:9,
    envMap:glass?sky:null,combine:T.MixOperation,reflectivity:1
  });
  if(codes){
    mesh.geometry.setAttribute('siteFinish',new T.BufferAttribute(codes,1));
    material.onBeforeCompile=install;
  }
  if(mesh.name.endsWith('Balustrades')){
    Object.assign(material,{transparent:true,opacity:.22,depthWrite:false,side:T.DoubleSide});
  }
  return material;
}
