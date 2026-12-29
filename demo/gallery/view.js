import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';

const $=id=>document.getElementById(id), data=window.DATA, stage=$('stage');
const studies={
 guildhall:['The guildhall','Two gabled halls meet at right angles beside a flat-roofed porch. The pointed windows, stepped buttresses and portals use the same components as St Mary’s.','Synthetic design. The three zones are solid volumes with applied masonry. Hide the details to see the six closed body and roof meshes.',[-.68,.46,1]],
 st_marys:['St Mary’s','Southampton’s civic church, with a south-west tower, octagonal spire and seven nave bays. This rebuild matches the original exterior study byte for byte.','The 61 m finial is an estimate. Compare the LiDAR tab. The exterior has overlapping masses and raised windows. Plan data © OpenStreetMap contributors, ODbL.',[.52,.35,1]],
 lidar:['The measured site','Each column represents one square metre of Southampton. Its height is the last-return surface minus local terrain. Warmer colours mark the tower. Trees and nearby buildings remain visible.','The grid can miss a narrow finial. The 7.72 m difference remains unresolved. North is up in plan. Contains Environment Agency data © Environment Agency 2022, Open Government Licence v3.0.',[.48,.58,1]],
 reference_building:['Reference shell','Three storeys, eight windows and a door. The openings cut through the south wall. Look down through the open roof to see how the wall solids meet.','This synthetic shell passed the original structural checks. The terracotta roof colour is a viewer overlay.',[.65,.5,1]]
};
const scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.01,800);
const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));stage.append(renderer.domElement);
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
const controls=new OrbitControls(camera,renderer.domElement);
controls.maxPolarAngle=Math.PI/2-.005;controls.minZoom=.5;controls.maxZoom=15;
const sun=new T.DirectionalLight(0xffecd1,2.35);
sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
scene.add(sun,sun.target,new T.HemisphereLight(0xf5f8ff,0xe5ded0,1.66));
const ground=new T.Mesh(new T.PlaneGeometry(450,450),new T.ShadowMaterial({opacity:.2}));
ground.rotation.x=-Math.PI/2;ground.position.y=-.04;ground.receiveShadow=true;scene.add(ground);
function terrain(){
 const grid=data.lidar, m=new T.InstancedMesh(new T.BoxGeometry(1,1,1),new T.MeshStandardMaterial({roughness:1}),grid.length*grid[0].length);
 let i=0;
 grid.forEach((row,z)=>row.forEach((cm,x)=>{
  const h=Math.max(.02,cm/100);
  m.setMatrixAt(i,new T.Matrix4().makeScale(.99,h,.99).setPosition(x,h/2,z));
  const c=new T.Color('#c9dad5').lerp(new T.Color('#18657a'),Math.min(1,h/16)).lerp(new T.Color('#ff983e'),T.MathUtils.clamp((h-16)/24,0,1));
  m.setColorAt(i++,c);
 }));
 m.castShadow=m.receiveShadow=true;return m;
}
const models={},loader=new GLTFLoader();
function model(id){
 if(models[id])return models[id];
 if(id==='lidar')return models[id]=terrain();
 const bytes=Uint8Array.from(atob(data[id].glb),c=>c.charCodeAt(0));
 return models[id]=loader.parseAsync(bytes.buffer,'').then(g=>{
  g.scene.traverse(m=>{
   if(!m.isMesh)return;
   const painted=!!m.geometry.attributes.color;
   m.material=new T.MeshStandardMaterial({vertexColors:painted,flatShading:true,roughness:.88,color:painted?0xffffff:m.name==='mesh_roof'?0xab6447:0xe1d8bd});
   m.castShadow=m.receiveShadow=true;
  });
  return g.scene;
 });
}
let current,object,span,center,mode,hidden;
function draw(){renderer.render(scene,camera)}
controls.addEventListener('change',draw);
function size(){
 const w=stage.clientWidth,h=stage.clientHeight;
 renderer.setSize(w,h);
 if(!object)return;
 let v=Math.max(span[1]/.72,span[0]/.87*h/w);
 Object.assign(camera,{left:-v*w/h/2,right:v*w/h/2,top:v/2,bottom:-v/2});
 camera.updateProjectionMatrix();draw();
}
new ResizeObserver(size).observe(stage);
function view(which){
 mode=which;
 const dir=new T.Vector3(...(mode==='home'?studies[current][3]:mode==='front'?[0,0,1]:[0,1,.00001])).normalize();
 const dims=new T.Box3().setFromObject(object).getSize(new T.Vector3());
 const radius=dims.length();
 center=new T.Box3().setFromObject(object).getCenter(new T.Vector3());
 const [x,y,z]=dims.toArray();
 span=mode==='plan'?[x,z]:mode==='front'?[x,y]:[Math.hypot(x,z),y+Math.hypot(x,z)*dir.y*.62];
 if(mode==='home'&&current==='st_marys'){center.set(25,27,1);span=[72,70]}
 if(mode==='home'&&current==='lidar'){center.y=15;span=[112,87]}
 sun.target.position.copy(center);sun.position.copy(center).addScaledVector(new T.Vector3(-.7,1,.64),radius);
 Object.assign(sun.shadow.camera,{left:-radius*.65,right:radius*.65,top:radius*.65,bottom:-radius*.65,near:.1,far:radius*3});
 sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=radius*.00042;sun.shadow.bias=-.00005;
 controls.target.copy(center);camera.position.copy(center).addScaledVector(dir,200);camera.zoom=1;
 controls.update();size();
 for(const k of ['home','front','plan'])$(k).classList.toggle('on',mode===k);
}
function details(){
 const [name,part]={guildhall:['masonry','masonry'],reference_building:['mesh_roof','roof'],st_marys:['Spire','spire'],lidar:['','']}[current];
 $('detail').hidden=!name;
 $('detail').textContent=(hidden?'Show ':'Hide ')+part;
 if(name)object.getObjectByName(name).visible=!hidden;
 draw();
}
async function show(id){
 current=id;
 const next=await model(id);
 if(current!==id)return;
 if(object)scene.remove(object);
 object=next;scene.add(object);hidden=false;
 const [title,desc,note]=studies[id],report=data[id].report;
 $('title').textContent=title;$('desc').textContent=desc;$('note').textContent=note;
 $('type').textContent=report?.profile||'Southampton / 1 m LiDAR';
 $('download').hidden=!report;
 if(report){
  $('download').href='data:model/gltf-binary;base64,'+data[id].glb;
  $('download').download=id+'.glb';
 }
 const values=report?{'Model height':report.bounds_y_up_m[1][1]+' m','Mesh groups':Object.keys(report.triangles).length,'Triangles':Object.values(report.triangles).reduce((a,b)=>a+b).toLocaleString('en-GB'),'GLB validation':report.errors+' errors · '+report.warnings+' warnings'}:{'Tower sample':Math.max(...data.lidar.flat())/100+' m','Model finial':'61 m','Site extent':'90 × 70 m','Grid cells':'6,300'};
 $('metrics').innerHTML=Object.entries(values).map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+v+'</dd></div>').join('');
 $('scale').textContent=report?'GLB / metres':'EA / 1 m grid';
 for(const k of Object.keys(studies))$(k).classList.toggle('on',k===id);
 details();view('home');
}
for(const k of Object.keys(studies))$(k).onclick=()=>show(k);
for(const k of ['home','front','plan'])$(k).onclick=()=>view(k);
$('detail').onclick=()=>{hidden=!hidden;details()};
show('guildhall').catch(e=>{$('desc').textContent=e.message});
