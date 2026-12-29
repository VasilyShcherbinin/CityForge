import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const $=id=>document.getElementById(id),stage=$('stage'),photo=$('photo'),data=window.DATA;
const desc=$('desc').textContent;
$('download').href='data:model/gltf-binary;base64,'+data.glb;
function select(button){
 document.querySelectorAll('button').forEach(b=>b.classList.toggle('active',b===button));
}
const descriptions={
 home:desc,
 front:'The great west window rises above a pointed entrance. A small conical baptistery sits beside the north aisle, opposite the tower.',
 tower:'Paired louvres mark the bell chamber. Above them the square tower transitions to an octagonal spire, with small gabled openings called lucarnes.',
 rose:'Eight small lights surround the centre of the rose window. Three lancets sit below it on the south transept.',
 plan:'The orange line traces the mapped walls beneath the roof edges. West is on the left. The projecting tower and eastern vestries break the symmetry of the plan.',
 east:'Three tall windows rise above the eastern vestries. The middle lancet reaches highest, following the line of the gable.'
};
for(const [key,title,id] of [['south','South-east','home'],['west','West','front'],['belfry','Belfry','tower'],['east','Chancel','east']]){
 const b=document.createElement('button'),im=new Image();
 im.src='data:image/png;base64,'+data.views[key];im.alt='';
 b.append(im,document.createTextNode(title));
 b.onclick=()=>{
  $('spin').checked=false;
  photo.src=im.src;photo.alt=title;photo.hidden=false;
  $('caption').textContent=title;
  $('planNote').textContent='Blender render';
  $('desc').textContent=descriptions[id]; select(b);
 };
 $('renders').append(b);
}
function viewer(){
 const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));stage.append(renderer.domElement);
 const scene=new T.Scene(),camera=new T.OrthographicCamera(-44,44,44,-44,.1,400);
 const controls=new OrbitControls(camera,renderer.domElement);
 controls.minZoom=.5;controls.maxZoom=10;controls.autoRotateSpeed=.7;
 controls.maxPolarAngle=Math.PI/2-.008;
 const light=new T.DirectionalLight(0xffedcf,2.18);
 light.position.set(68,80,66);light.castShadow=true;light.target.position.set(25,18,0);
 Object.assign(light.shadow.camera,{left:-51,right:51,top:51,bottom:-51,near:1,far:200});
 light.shadow.mapSize.set(2048,2048);light.shadow.normalBias=.035;light.shadow.bias=-.00005;
 scene.add(light,light.target,new T.HemisphereLight(0xf2f6ff,0xf2e6db,1.63));
 const ground=new T.Mesh(new T.PlaneGeometry(270,270),new T.ShadowMaterial({opacity:.17}));
 ground.rotation.x=-Math.PI/2;ground.position.y=-.055;scene.add(ground);
 const outline=new T.Line(new T.BufferGeometry().setFromPoints(data.plan.map(([x,y])=>new T.Vector3(x,.2,-y))),new T.LineBasicMaterial({color:0xe54310,depthTest:false}));
 outline.renderOrder=10;scene.add(outline);
 const presets={
 home:[[25,27,1],[.54,.38,1],78,76],
 front:[[3,11,0],[-1,.08,.08],31,34],
 tower:[[5,29,10],[.45,.08,1],29,24],
 rose:[[34.4,8,9],[.17,.04,1],21,20],
 plan:[[27,0,1],[0,1,.00001],42,68]};
 let mode='home';
 function draw(){renderer.render(scene,camera)}
 function size(){
  const w=stage.clientWidth,h=stage.clientHeight,aspect=w/h;
  const height=Math.max(presets[mode][2],presets[mode][3]/aspect);
  Object.assign(camera,{left:-height*aspect/2,right:height*aspect/2,top:height/2,bottom:-height/2});
  camera.updateProjectionMatrix(); renderer.setSize(w,h);draw();
 }
 function set(id){
  mode=id;photo.hidden=true;$('spin').checked=false;
  $('caption').textContent='Drag to orbit · Scroll to zoom';
  $('desc').textContent=descriptions[id];$('planNote').textContent=id==='plan'?'OSM outline':'3D exterior';
  select($(id));outline.visible=id==='plan';
  const [centre,look]=presets[id]; controls.target.set(...centre);
  camera.position.copy(controls.target).add(new T.Vector3(...look).normalize().multiplyScalar(140));
  camera.zoom=1; controls.update();size();
 }
 for(const id in presets) $(id).onclick=()=>set(id);
 controls.addEventListener('change',draw);
 new ResizeObserver(size).observe(stage);
 $('spin').onchange=()=>{
  if(!$('spin').checked)return;
  set('home');$('spin').checked=true;
  function turn(){
   controls.autoRotate=$('spin').checked;
   if(controls.autoRotate){controls.update();requestAnimationFrame(turn)}
  }turn();
 };
 const bytes=Uint8Array.from(atob(data.glb),c=>c.charCodeAt(0));
 new GLTFLoader().parse(bytes.buffer,'',g=>{
  g.scene.traverse(m=>{
   if(!m.isMesh)return;
   m.material=new T.MeshStandardMaterial({vertexColors:true,flatShading:true,roughness:.9});
   m.castShadow=m.receiveShadow=true;
  });
  scene.add(g.scene);set('home');
 },fallback);
}
function fallback(){
 document.querySelector('nav').hidden=true;$('spin').disabled=true;
 $('renders').firstChild.click();
}
try{viewer()}catch(e){fallback()}
