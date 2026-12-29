import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';

const $=id=>document.getElementById(id),data=window.DATA,stage=$('stage');
const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.01,800);
const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
stage.append(renderer.domElement);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFShadowMap;
const orbit=new OrbitControls(cam,renderer.domElement);
orbit.minZoom=.5;orbit.maxZoom=12;orbit.maxPolarAngle=Math.PI/2-.01;
const sun=new T.DirectionalLight(0xffedce,2.35);
sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
scene.add(sun,sun.target,new T.HemisphereLight(0xf6fbff,0xf2e6db,1.7));
const ground=new T.Mesh(new T.PlaneGeometry(500,500),new T.ShadowMaterial({opacity:.2}));
ground.rotation.x=-Math.PI/2;ground.position.y=-.04;ground.receiveShadow=true;scene.add(ground);
const grid=new T.GridHelper(400,80,0x799493,0x799493);
grid.material.transparent=true;grid.material.opacity=.095;grid.position.y=-.03;scene.add(grid);
const models={},loader=new GLTFLoader();

import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';

const views={
 bargate:{
 'South gate':[[8,5.8,-6],[.5,.32,1],24,19],
 'North towers':[[8,6,-7],[-.48,.34,-1],24,19],
 'Passage':[[8.17,5.6,0],[0,.006,1],19,14],
 'Plan':[[8,0,-7],[0,1,.0001],19,18]},
 st_marys:{
 'South-east':[[25,24,1],[.57,.39,1],74,67],
 'East windows':[[48,10,0],[1,.14,.13],26,23],
 'South door':[[5.25,3,14.8],[-.26,.08,1],9,7],
 'Belfry':[[5,35,10],[.52,.23,1],32,30],
 'West':[[4,11,0],[-1,.12,.1],36,30],
 'Plan':[[27,0,1],[0,1,.0001],65,39]}
};
const originals=new WeakMap();
let site='bargate',mode='model',span,shown;
const values={};
function meshes(obj,fn){obj.traverse(m=>{if(m.isMesh)fn(m)})}
async function load(id,type){
 const d=data[id],bytes=Uint8Array.from(atob(d[type]),v=>v.charCodeAt(0));
 const {scene:obj}=await loader.parseAsync(bytes.buffer,'');
 meshes(obj,m=>{
  m.castShadow=m.receiveShadow=true;
  m.material=new T.MeshStandardMaterial({vertexColors:type==='model',color:type==='model'?0xffffff:0x629699,flatShading:true,roughness:.9});
  m.geometry.name=m.name;
  const pos=m.geometry.attributes.position;
  if(type==='draft'){
   const {origin_xy_m:[u,v],axis_xy:[a,b]}=d.report.diagnostics;
   for(let i=0;i<pos.count;i++){
    const x=pos.getX(i)-u,y=-pos.getZ(i)-v;
    pos.setXYZ(i,a*x+b*y,pos.getY(i),b*x-a*y);
   }
   m.geometry.computeBoundingSphere();
  }else originals.set(m,pos.array.slice());
 });
 models[id][type]=obj;
}
function draw(){renderer.render(scene,cam)}
function resize(){
 if(!span)return;
 const w=stage.clientWidth,h=stage.clientHeight;
 renderer.setSize(w,h);
 const v=Math.max(span[0]*h/w/.86,span[1]/.78);
 Object.assign(cam,{left:-v*w/h/2,right:v*w/h/2,top:v/2,bottom:-v/2});
 cam.updateProjectionMatrix();draw();
}
orbit.addEventListener('change',draw);
new ResizeObserver(resize).observe(stage);
function view(){
 let [center,dir,w,h]=views[site][$('camera').value];
 const part=$('parts').value;
 if(part && mode==='model'){
  const box=new T.Box3().setFromObject(shown.getObjectByName(part));
  center=box.getCenter(new T.Vector3()).toArray();
  w=h=box.getSize(new T.Vector3()).length();
  if(part==='EastLancets')dir=[1,.05,.1];
  if(part==='SouthDoor')dir=[-.2,.06,1];
 }
 span=[w,h];
 const r=site==='st_marys'?85:31;
 orbit.target.fromArray(center);
 sun.target.position.copy(orbit.target);sun.position.copy(orbit.target).addScaledVector(new T.Vector3(dir[2]<0?-.65:.68,1,dir[2]<0?-.82:.8),r);
 Object.assign(sun.shadow.camera,{left:-r*.65,right:r*.65,top:r*.65,bottom:-r*.65,near:.1,far:r*3});
 sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=r*.00038;sun.shadow.bias=-.00005;
 cam.position.copy(orbit.target).addScaledVector(new T.Vector3(...dir).normalize(),180);
 cam.zoom=1;orbit.update();resize();
}
function select(next,reset=true){
 if(shown)scene.remove(shown);
 mode=next;shown=models[site][mode];scene.add(shown);
 const part=$('parts').value;
 meshes(shown,m=>{m.visible=mode==='draft'||!part||part===m.name});
 for(const id of ['model','draft'])$(id).classList.toggle('on',id===mode);
 $('caption').textContent=mode==='draft'?'1 m LiDAR · fixed':part||'Full model · 5 m grid';
 if(reset)view();else draw();
}
function scale(t,x,y){
 if(t<0)return t;
 for(let i=1;i<x.length;i++)if(t<=x[i])return y[i-1]+(t-x[i-1])*(y[i]-y[i-1])/(x[i]-x[i-1]);
 return y.at(-1)+t-x.at(-1);
}
function update(){
 const p=data[site].report.params,v=values[site];
 const changed=Object.keys(v).some(k=>v[k]!==p[k]);
 $('state').textContent=changed?'Edited dimensions':'Starting dimensions';
 for(const [k,n] of Object.entries(v))$('out-'+k).textContent=n.toFixed(2)+' m';
 meshes(models[site].model,m=>{
  const pos=m.geometry.attributes.position,src=originals.get(m);
  let a,b;
  if(site==='bargate'){
   a=[0,p.arch_height,p.wall_height,p.peak];b=[0,v.arch_height,p.wall_height,v.peak];
  }else if(['Tower','Spire','Stair','SouthDoor'].includes(m.name)){
   a=[0,p.tower_height,p.peak];b=[0,v.tower_height,v.peak];
  }else{a=[0,p.eaves,p.ridge];b=[0,p.eaves,v.ridge]}
  for(let i=0;i<pos.count;i++){
   let x=src[3*i],h=src[3*i+1];
   if(site==='bargate'){
    const c=p.width/2;
    x=c+Math.sign(x-c)*scale(Math.abs(x-c),[0,p.arch_width/2,c],[0,v.arch_width/2,c]);
   }
   pos.setXYZ(i,x,scale(h,a,b),src[3*i+2]);
  }
  pos.needsUpdate=true;m.geometry.computeBoundingBox();m.geometry.computeBoundingSphere();
 });
 if(mode==='draft')select('model');else draw();
}
function show(id){
 site=id;
 const church=site==='st_marys',d=data[site],r=d.report;
 for(const k of Object.keys(data))$(k).classList.toggle('on',k===site);
 $('title').textContent=church?'St Mary’s Church':'The Bargate';
 $('desc').textContent=church?'The measured roof profile guides the nave. Three east windows follow the spacing and relative heights found in a photograph.':'A central arch cuts through the gatehouse. Four gated recesses flank the entrance. Turn to the north to see the twin towers.';
 $('note').textContent=church?'The 1 m grid may miss the tip. Try 61 m to compare the earlier estimate. The tower shoulder is also uncertain.':'The passage dimensions are photo estimates. Edits move nearby stonework too. Exports contain the complete building.';
 $('credit').textContent=d.credit;
 $('camera').replaceChildren(...Object.keys(views[id]).map(k=>new Option(k,k)));
 $('parts').replaceChildren(new Option('All components',''),...Object.keys(r.triangles).map(k=>new Option(k.replace(/([a-z])([A-Z])/g,'$1 $2'),k)));
 $('sliders').replaceChildren();
 for(const [key,[label,min,max]] of Object.entries(r.limits)){
  const row=document.createElement('label');
  row.innerHTML='<output id="out-'+key+'"></output>'+label+'<input id="'+key+'" type="range" step="0.001" min="'+min+'" max="'+max+'">';
  $('sliders').append(row);
  $(key).value=values[id][key];
  $(key).oninput=e=>{values[site][key]=+e.target.value;update()};
 }
 select('model');update();
}
function save(blob,ext,id=site){
 const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=id+'-architecture.'+ext;a.click();
 setTimeout(()=>URL.revokeObjectURL(a.href),10000);
}
async function init(){
 await Promise.all(Object.keys(data).map(async id=>{
  models[id]={};values[id]={...data[id].report.controls.values};
  await Promise.all(['model','draft'].map(k=>load(id,k)));
 }));
 for(const id of Object.keys(data))$(id).onclick=()=>show(id);
 $('camera').onchange=()=>{$('parts').value='';select(mode)};
 $('parts').onchange=()=>select('model');
 $('draft').onclick=()=>{const isolated=$('parts').value;$('parts').value='';select('draft',!!isolated)};
 $('model').onclick=()=>select('model',false);
 $('reset').onclick=()=>{values[site]={...data[site].report.controls.values};show(site)};
 $('json').onclick=()=>save(new Blob([JSON.stringify({...data[site].report.controls,values:values[site]},null,2)]),'json');
 $('load').onclick=()=>$('file').click();
 $('file').onchange=async e=>{
  const file=e.target.files[0];e.target.value='';
  if(!file)return;
  try{
   if(file.size>4096)throw Error();
   const request=JSON.parse(await file.text()), id=request.site;
   if(!Object.hasOwn(data,id))throw Error();
   const r=data[id].report,edited=request.values;
   if(request.version!==1||request.source!==r.controls.source||Object.keys(request).length!==4||
       Object.keys(edited).length!==Object.keys(r.limits).length)throw Error();
   for(const [k,[,lo,hi]] of Object.entries(r.limits)){
    if(!Number.isFinite(edited[k])||edited[k]<lo||edited[k]>hi)throw Error();
   }
   values[id]=edited;show(id);
  }catch{$('note').textContent='Could not load these controls. Choose a saved JSON file for this study.'}
 };
 $('glb').onclick=async()=>{
  const obj=models[site].model,exportSite=site;
  const changed=Object.entries(values[site]).some(([k,v])=>data[site].report.params[k]!==v);
  const bytes=changed?await new GLTFExporter().parseAsync(obj,{binary:true,onlyVisible:false}):Uint8Array.from(atob(data[site].model),v=>v.charCodeAt(0));
  save(new Blob([bytes],{type:'model/gltf-binary'}),'glb',exportSite);
 };
 show('bargate');
}
init().catch(e=>{$('caption').textContent=e.message;console.error(e)});
