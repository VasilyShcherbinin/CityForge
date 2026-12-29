import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const $=id=>document.getElementById(id),stage=$('stage'),photo=$('photo'),data=window.DATA;
$('download').href='data:model/gltf-binary;base64,'+data.glb;
function select(button){
 document.querySelectorAll('button').forEach(b=>b.classList.toggle('active',b===button));
}
function picture(id,button){
 photo.src='data:image/png;base64,'+data.views[id];
 photo.alt='Blender · '+id;
 photo.hidden=false;
 $('caption').textContent='';
 select(button);
}
for(const id of ['south','southwest','southeast','overhead']){
 const b=document.createElement('button');
 b.textContent=id[0].toUpperCase()+id.slice(1);
 b.onclick=()=>picture(id,b);
 $('renders').append(b);
}
function viewer(){
 const renderer=new T.WebGLRenderer({antialias:true,alpha:true});
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));
 stage.append(renderer.domElement);
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-10,10,10,-10,.1,160);
 const controls=new OrbitControls(cam,renderer.domElement);
 controls.enablePan=false;controls.minZoom=.55;controls.maxZoom=4;
 controls.maxPolarAngle=Math.PI/2+.15;
 const light=new T.DirectionalLight(0xfff6e5,2.45);
 light.position.set(8,20,14);
 light.castShadow=true;
 Object.assign(light.shadow.camera,{left:-17,right:17,top:17,bottom:-17,near:.1,far:70});
 light.shadow.mapSize.set(2048,2048);light.shadow.normalBias=.008;light.shadow.bias=-.0001;
 const floor=new T.Mesh(new T.PlaneGeometry(64,64),new T.ShadowMaterial({opacity:.16}));
 floor.rotation.x=-Math.PI/2;floor.position.y=-4.53;floor.receiveShadow=true;scene.add(floor);
 scene.add(light,new T.HemisphereLight(0xf1f7ff,0x9b978c,1.28));
 const grid=new T.GridHelper(36,36,0xb5bdb9,0xc4cac5);
 grid.position.y=-4.52;grid.material.transparent=true;grid.material.opacity=.46;scene.add(grid);
 const parts=[];
 const draw=()=>renderer.render(scene,cam);
 function size(){
   let w=stage.clientWidth,h=stage.clientHeight,aspect=w/h;
   const height=Math.max(20+Number($('gap').value)*3,19/aspect);
   Object.assign(cam,{left:-height*aspect/2,right:height*aspect/2,top:height/2,bottom:-height/2});
   cam.updateProjectionMatrix();renderer.setSize(w,h);draw();
 }
 function show(){
   photo.hidden=true;
   $('caption').textContent='Drag to orbit · Scroll to zoom';
   select($('home'));
 }
 function setView(x,y,z,id){
   show();select($(id));cam.position.copy(controls.target).add(new T.Vector3(x,y,z));
   cam.zoom=1;controls.update();size();
 }
 function update(){
   show();
   let gap=Number($('gap').value);
   $('amount').value=gap.toFixed(1)+' m';
   const dy=gap*1.5-controls.target.y;
   controls.target.y+=dy;cam.position.y+=dy;
   for(const [mesh,i] of parts){
      mesh.position.y=i*gap;
      mesh.visible=i!==3||$('roof').checked;
   }
   controls.update();size();
 }
 $('gap').oninput=$('roof').onchange=update;
 $('home').onclick=()=>setView(-17,13,26,'home');
 $('front').onclick=()=>setView(0,0,30,'front');
 $('top').onclick=()=>setView(0,30,.001,'top');
 $('reset').onclick=()=>{$('gap').value=0;$('roof').checked=true;update();$('home').click()};
 $('cut').onclick=()=>{$('gap').value=1.6;$('roof').checked=false;update();setView(-14,24,22,'home')};
 controls.addEventListener('change',draw);
 new ResizeObserver(size).observe(stage);
 const bytes=Uint8Array.from(atob(data.glb),c=>c.charCodeAt(0));
 new GLTFLoader().parse(bytes.buffer,'',g=>{
    const group=g.scene;group.position.set(-6,-4.5,4);scene.add(group);
    group.traverse(m=>{
       if(!m.isMesh)return;
       const level=data.levels[m.name];
       if(!Number.isInteger(level))throw Error(m.name);
       m.castShadow=m.receiveShadow=true;
       m.material=new T.MeshStandardMaterial({color:level===3?0xb95332:0xfff4de,flatShading:true,roughness:1});
       const edges=new T.LineSegments(new T.EdgesGeometry(m.geometry,25),new T.LineBasicMaterial({color:0x324340,transparent:true,opacity:.64}));
       m.add(edges);
       parts.push([m,level]);
    });
    if(parts.length!==13)throw Error('Incomplete model');
    $('reset').click();
 },fallback);
}
function fallback(){
 $('tools').disabled=true;
 $('renders').children[1].click();
 document.querySelector('nav').style.display='none';
 $('caption').textContent='WebGL unavailable · Blender views';
 $('caption').style.color='white';
}
try{viewer()}catch(e){fallback()}
