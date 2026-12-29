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
grid.material.transparent=true;grid.material.opacity=.16;grid.position.y=-.03;scene.add(grid);
const models={},loader=new GLTFLoader();
const metres=x=>x.toFixed(2)+' m';
const ramp=['#173e59','#117789','#60b1a2','#eccc79','#df6939'];
function colour(t){
 const v=T.MathUtils.clamp(t,0,1)*(ramp.length-1),i=Math.min(Math.floor(v),ramp.length-2);
 return new T.Color(ramp[i]).lerp(new T.Color(ramp[i+1]),v-i);
}
function build(site,g){
 const {cells,report}=data[site], peak=report.observed_peak_m;
 const mesh=g.scene.getObjectByName(site);
 const geo=mesh.geometry.toNonIndexed(),verts=geo.attributes.position;
 const colors=[];
 for(let i=0;i<verts.count;i+=3){
  const wall=Math.min(verts.getY(i),verts.getY(i+1),verts.getY(i+2))===0;
  for(let j=i;j<i+3;j++){
   const h=verts.getY(j);
   const c=wall?new T.Color(h?'#e8dbbd':'#b2a38e'):colour(h/peak);
   colors.push(...c.toArray());
  }
 }
 geo.setAttribute('color',new T.Float32BufferAttribute(colors,3));
 const roof=new T.Mesh(geo,new T.MeshStandardMaterial({flatShading:true,vertexColors:true}));
 roof.castShadow=roof.receiveShadow=true;
 const lines=new T.LineSegments(new T.WireframeGeometry(mesh.geometry),new T.LineBasicMaterial({color:0x073942,transparent:true,opacity:.095}));
 roof.add(lines);
 const samples=new T.InstancedMesh(new T.BoxGeometry(.9,1,.9),new T.MeshStandardMaterial(),cells.length);
 const error=new T.InstancedMesh(new T.BoxGeometry(.96,.05,.96),new T.MeshBasicMaterial(),cells.length);
 cells.forEach(([x,y,h,pred],i)=>{
  const height=Math.max(.05,h);
  samples.setMatrixAt(i,new T.Matrix4().makeScale(1,height,1).setPosition(x,height/2,-y));
  samples.setColorAt(i,colour(h/peak));
  error.setMatrixAt(i,new T.Matrix4().makeTranslation(x,.1,-y));
  error.setColorAt(i,new T.Color('#f8f6e8').lerp(new T.Color(pred>h?'#c93e17':'#125997'),Math.min(1,Math.sqrt(Math.abs(pred-h)/5))));
 });
 samples.castShadow=samples.receiveShadow=true;
 return {roof,samples,error};
}
let site='st_marys',mode='roof',shown,span;
function draw(){renderer.render(scene,cam)}
function resize(){
 if(!shown)return;
 const w=stage.clientWidth,h=stage.clientHeight;
 renderer.setSize(w,h);
 const v=Math.max(span[0]*h/w/.82,span[1]/.7);
 Object.assign(cam,{left:-v*w/h/2,right:v*w/h/2,top:v/2,bottom:-v/2});
 cam.updateProjectionMatrix();draw();
}
orbit.addEventListener('change',draw);
new ResizeObserver(resize).observe(stage);
function view(){
 const plan=mode==='error',church=site==='st_marys';
 const bounds=new T.Box3().setFromObject(models[site].roof);
 const center=bounds.getCenter(new T.Vector3()),dims=bounds.getSize(new T.Vector3());
 const r=dims.length();
 const direction=plan?[0,1,.00001]:church?[.48,.49,1]:[-.57,.66,1];
 if(plan)center.y=0;
 if(church&&!plan)center.y-=4;
 span=plan?[dims.x,dims.z]:church?[67,64]:[23,22];
 sun.target.position.copy(center);sun.position.copy(center).addScaledVector(new T.Vector3(-.7,1,.64),r);
 Object.assign(sun.shadow.camera,{left:-r*.7,right:r*.7,top:r*.7,bottom:-r*.7,near:.1,far:r*3});
 sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=r*.0005;sun.shadow.bias=-.00005;
 orbit.target.copy(center);cam.position.copy(center).addScaledVector(new T.Vector3(...direction).normalize(),180);
 cam.zoom=1;orbit.enableRotate=!plan;orbit.update();resize();
}
function display(){
 if(shown)scene.remove(shown);
 shown=models[site][mode];scene.add(shown);
 const {report:r,glb}=data[site], scores=r.scores.all;
 for(const id of [...Object.keys(data),'roof','samples','error'])$(id).classList.toggle('on',id===site||id===mode);
 $('name').textContent=site==='st_marys'?'St Mary’s Church':'The Bargate';
 $('caption').textContent=mode==='error'?'Each cell was withheld once. Blue means the prediction was too low, orange too high. Colour saturates at 5 m.':mode==='samples'?'One column per metre inside the mapped walls. Heights come from the last-return surface minus the terrain.':site==='st_marys'?'The nave and tower emerge from the height grid alone. The narrow spire tip is unresolved.':'The roof follows the mapped perimeter. This solid envelope fills the archway beneath the gate.';
 $('area').textContent=r.area_m2.toFixed(1)+' m²';
 $('height').textContent=metres(r.model_height_m);$('peak').textContent=metres(r.observed_peak_m);
 const max=Math.max(scores.surface.mae_m,scores.flat.mae_m);
 for(const [id,score] of [['fit',scores.surface],['flat',scores.flat]]){
  $(id).textContent=metres(score.mae_m);
  $(id+'bar').style.width=100*score.mae_m/max+'%';
 }
 $('note').textContent='Tested on '+scores.surface.count.toLocaleString('en-GB')+' withheld cells. '+(site==='st_marys'?'Errors are largest near the walls. Heights are relative to local ground.':'The fitted roof improves overall error. Beyond 1.5 m from the walls, the flat estimate is closer.');
 $('key').innerHTML=mode==='error'?'−5 m <i style="background:linear-gradient(90deg,#125997,#f8f6e8,#c93e17)"></i> +5 m':'0 m <i style="background:linear-gradient(90deg,'+ramp.join(',')+')"></i> '+metres(r.observed_peak_m);
 $('hint').textContent=mode==='error'?'North ↑ · 1 m cells':'Drag to orbit · 5 m grid';
 $('credit').textContent=r.credit;
 $('save').href='data:model/gltf-binary;base64,'+glb;$('save').download=site+'-draft.glb';
 view();
}
async function init(){
 await Promise.all(Object.keys(data).map(async id=>{
  const bytes=Uint8Array.from(atob(data[id].glb),c=>c.charCodeAt(0));
  models[id]=build(id,await loader.parseAsync(bytes.buffer,''));
  $(id).onclick=()=>{site=id;display()};
 }));
 for(const key of ['roof','samples','error'])$(key).onclick=()=>{mode=key;display()};
 $('reset').onclick=view;
 display();
}
init().catch(e=>{$('caption').textContent=e.message;console.error(e)});
