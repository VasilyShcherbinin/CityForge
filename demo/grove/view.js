import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {splatLayer} from './splats.js';
import {ConvexGeometry} from 'three/addons/geometries/ConvexGeometry.js';
import {daylight} from '../ocean-village/daylight.js';
import {loadScans,surface} from './materials.js';

const $=s=>document.querySelector(s);
const data=window.DATA;
const point=([x,y,z])=>new T.Vector3(x,z,-y);
const rad=T.MathUtils.degToRad;

async function decode(){
  const bytes=Uint8Array.fromBase64?Uint8Array.fromBase64(data.geometry):
    Uint8Array.from(atob(data.geometry),c=>c.charCodeAt(0));
  data.geometry=null;
  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

function transform([x,y,z,yaw,pitch,roll,s,h=s]){
  const rotation=new T.Quaternion().setFromEuler(new T.Euler(rad(roll),rad(yaw),rad(pitch),'YZX'));
  return new T.Matrix4().compose(point([x,y,z]),rotation,new T.Vector3(s,h,s));
}

const cameraRange=eye=>Math.max(520,eye.y*5);

// Far trees retain the silhouette of their source crowns. Sample only for
// the hull so wide district views don't draw hundreds of millions of leaves.
function distantTrees(scene,source,transforms,update){
  const positions=source.attributes.position;
  const points=[];
  for(let i=0;i<positions.count;i+=Math.ceil(positions.count/210)){
    points.push(new T.Vector3().fromBufferAttribute(positions,i));
  }
  const hull=new ConvexGeometry(points);
  const material=new T.MeshStandardMaterial({flatShading:true,roughness:.88});
  const trees=new T.InstancedMesh(hull,material,transforms.length);
  const height=Math.min(...points.map(p=>p.y))+.75;
  const trunk=new T.InstancedMesh(new T.CylinderGeometry(.11,.19,height,5).translate(0,height/2,0),
    new T.MeshStandardMaterial({color:0x544435}),transforms.length);
  trees.castShadow=trees.receiveShadow=true;
  trunk.frustumCulled=trees.frustumCulled=false;
  scene.add(trees,trunk);
  const location=new T.Vector3(),color=new T.Color();
  update.push(eye=>{
    let count=0;
    for(const matrix of transforms){
      const d=location.setFromMatrixPosition(matrix).distanceTo(eye);
      if(d<=163 || d>cameraRange(eye))continue;
      trees.setMatrixAt(count,matrix);
      trunk.setMatrixAt(count,matrix);
      const noise=Math.sin(location.x*2.7+location.z*1.37);
      trees.setColorAt(count,color.setHSL(.102+.068*noise,.51,.29+.064*noise));
      count++;
    }
    trees.count=trunk.count=count;
    trees.instanceMatrix.needsUpdate=trunk.instanceMatrix.needsUpdate=true;
    if(trees.instanceColor)trees.instanceColor.needsUpdate=true;
  });
}

function populate(scene,buffer,maps){
  const update=[],materials=new Map();
  const transforms=Object.fromEntries(Object.entries(data.layout).map(([key,poses])=>
    [key,poses.map(transform)]));
  for(const item of data.meshes){
    const {name,group,count,level,attrs,vertices=count}=item;
    const geometry=new T.BufferGeometry();
    for(const [key,[offset,width]] of Object.entries(attrs)){
      if(key==='index'){
        const Index=width===2?Uint16Array:Uint32Array;
        geometry.setIndex(new T.BufferAttribute(new Index(buffer,offset,count),1));
        continue;
      }
      const Type=key==='color'?Uint8Array:Float32Array;
      geometry.setAttribute(key,new T.BufferAttribute(new Type(buffer,offset,vertices*width),width,key==='color'));
    }
    const matrices=transforms[group];
    const mesh=group?new T.InstancedMesh(geometry,undefined,matrices.length):new T.Mesh(geometry);
    mesh.name=name;
    const cached=materials.get(name);
    // Procedural surfaces also install a per-vertex finish attribute.
    if(cached)mesh.material=cached;
    else{
      mesh.material=surface(mesh,item,maps,scene.background);
      if(!geometry.hasAttribute('siteFinish'))materials.set(name,mesh.material);
    }
    mesh.castShadow=!['sail','jade','water','pane','lamp','litter','line','yellow','roadpaint','BayPaint',
      'grass','ground','paving','asphalt'].includes(item.role);
    mesh.receiveShadow=true;
    scene.add(mesh);
    if(!group && data.level){
      geometry.computeBoundingSphere();
      const sphere=geometry.boundingSphere;
      update.push(eye=>{mesh.visible=sphere.center.distanceTo(eye)<sphere.radius+cameraRange(eye);});
    }
    if(!group)continue;
    if(data.level && level==='far')distantTrees(scene,geometry,matrices,update);
    // Cull individual instances, including in the shadow pass. Keep a margin
    // for trees behind the eye that cast onto the visible street.
    mesh.frustumCulled=false;
    const range=group.startsWith('Tree')?163:group.startsWith('Car')?125:85;
    const origin=new T.Vector3();
    update.push(eye=>{
      mesh.count=0;
      for(const matrix of matrices){
        const d=origin.setFromMatrixPosition(matrix).distanceTo(eye);
        if(d>range || (level==='near' && d>36) || (level==='far' && d<=36))continue;
        mesh.setMatrixAt(mesh.count++,matrix);
      }
      mesh.visible=mesh.count>0;
      mesh.instanceMatrix.needsUpdate=true;
    });
  }
  return eye=>update.forEach(fn=>fn(eye));
}

async function start(){
  const stage=$('main'), select=$('select');
  const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.75));
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.autoUpdate=false;
  renderer.shadowMap.type=T.PCFShadowMap;
  renderer.toneMapping=T.ACESFilmicToneMapping;
  renderer.toneMappingExposure=.91;
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(50,1,.12,600);
  const orbit=new OrbitControls(camera,renderer.domElement);
  orbit.minDistance=1;
  orbit.maxDistance=data.level?4500:140;
  const direction=new T.Vector3(.515,.577,.857).normalize();
  const afternoon=new T.Vector3(-.82,.91,.54).normalize();
  scene.background=daylight(direction);
  scene.backgroundIntensity=.86;
  scene.fog=new T.FogExp2(0xc7d7eb,.004);
  const sun=new T.DirectionalLight(0xffefdb,5.15);
  sun.castShadow=true;
  sun.shadow.mapSize.setScalar(Math.min(4096,renderer.capabilities.maxTextureSize));
  Object.assign(sun.shadow.camera,{left:-54,right:54,bottom:-54,top:54,near:1,far:260});
  sun.shadow.camera.updateProjectionMatrix();
  sun.shadow.bias=-.000055;
  sun.shadow.normalBias=.018;
  sun.shadow.radius=2;
  scene.add(sun,sun.target,new T.HemisphereLight(0xc7dfff,0xffdfbe,1.18));
  const [buffer,maps]=await Promise.all([decode(),loadScans(data)]);
  data.scans=data.land=null;
  const instances=populate(scene,buffer,maps);
  const reflect=window.installCentre?.(scene,maps,data.fronts);
  stage.append(renderer.domElement);

  const field=data.level?splatLayer(renderer,scene,instances,queue,camera.position):null;
  const last=new T.Vector3(Infinity,0,0);
  let pending=false;
  function draw(){
    pending=false;
    if(last.distanceTo(camera.position)>1){
      if(data.level){
        const r=Math.max(54,Math.min(650,orbit.getDistance()*.53));
        const distance=orbit.getDistance();
        camera.far=Math.max(800,distance*3.2);
        camera.near=Math.max(.12,distance*.0025);
        camera.updateProjectionMatrix();
        scene.fog.density=Math.min(.0042, .52/distance);
        Object.assign(sun.shadow.camera,{left:-r,right:r,top:r,bottom:-r,far:5*r});
        sun.shadow.camera.updateProjectionMatrix();
      }
      last.copy(camera.position);
      instances(last);
      reflect?.(renderer,last);
      sun.target.position.copy(last).addScaledVector(camera.getWorldDirection(new T.Vector3()),data.level?Math.min(orbit.getDistance(),Math.max(22,orbit.getDistance()*.87)):18);
      sun.position.copy(sun.target.position).addScaledVector(direction,2.4*sun.shadow.camera.right);
      renderer.shadowMap.needsUpdate=true;
    }
    field?.update(camera);
    renderer.render(scene,camera);
  }
  function queue(){
    if(!pending)requestAnimationFrame(draw);
    pending=true;
  }
  const categories={SurveyTower02:"Civic Centre",SurveyPrecinct03:"Westquay and Bargate",SurveyGrove04:"Above Bar Street"};
  let parent=select;
  for(const pose of data.poses){
    if(data.level){
      const title=pose.group||categories[pose.source]||'District views';
      if(parent.label!==title){
        parent=document.createElement('optgroup');
        parent.label=title;
        select.append(parent);
      }
    }
    parent.append(new Option(pose.label===pose.name?pose.name:pose.name+' · '+pose.label,pose.name));
  }
  function resize(){
    const {clientWidth:w,clientHeight:h}=stage;
    renderer.setSize(w,h,false);
    const pose=data.poses[select.selectedIndex];
    camera.aspect=w/h;
    // Keep the surveyed horizontal field of view at the reference aspect ratio.
    camera.fov=T.MathUtils.radToDeg(2*Math.atan(Math.tan(rad(pose.fov/2))/Math.min(pose.size[0]/pose.size[1],camera.aspect)));
    camera.updateProjectionMatrix();
    queue();
  }
  function go(index){
    const poses=data.poses,pose=poses[(index+poses.length)%poses.length];
    select.value=pose.name;
    if(data.fronts){
      $('#compare').href='compare.html#'+(pose.group?pose.name:'Parade');
      $('#detail').hidden=Boolean(pose.group);
      $('#ply').hidden=Boolean(pose.group);
    }
    history.replaceState(null,'','#'+pose.name);
    // The matching comparison pairs use afternoon light on the west-facing shops.
    if(data.fronts)direction.copy(pose.group&&!pose.east?afternoon:new T.Vector3(.515,.577,.857).normalize());
    last.set(Infinity,0,0);
    camera.position.copy(point(pose.eye));
    orbit.target.copy(point(pose.target));
    orbit.update();
    resize();
    field?.select(pose);
  }
  select.onchange=()=>{go(select.selectedIndex);select.blur();};
  $('#prev').onclick=()=>go(select.selectedIndex-1);
  $('#next').onclick=()=>go(select.selectedIndex+1);
  $('#reset').onclick=()=>go(select.selectedIndex);
  $('#save').onclick=()=>{
    draw();
    const link=document.createElement('a');
    link.href=renderer.domElement.toDataURL('image/png');
    link.download='Southampton-'+select.value+'.png';
    link.click();
  };
  window.addEventListener('keydown',e=>{
    if(e.target===select||e.target.type==='range')return;
    if(e.key==='ArrowRight')$('#next').click();
    if(e.key==='ArrowLeft')$('#prev').click();
  });
  const preset=location.hash.slice(1)||(data.fronts?data.fronts[0].key:data.level?'Dial':'B01');
  go(Math.max(0,data.poses.findIndex(p=>p.name===preset)));
  orbit.addEventListener('change',queue);
  if(data.level){
    // Translate the eye and target together, preserving the viewing direction.
    const keys=new Set();
    const forward=new T.Vector3(),right=new T.Vector3(),travel=new T.Vector3();
    let previous=0;
    function move(now){
      if(!keys.size)return;
      const dt=Math.min(.06,(now-previous)*.001);
      previous=now;
      camera.getWorldDirection(forward);
      right.crossVectors(forward,camera.up).normalize();
      travel.copy(forward).multiplyScalar(keys.has('w')-keys.has('s'));
      travel.addScaledVector(right,keys.has('d')-keys.has('a'));
      travel.y+=keys.has('e')-keys.has('q');
      travel.normalize().multiplyScalar(dt*Math.max(4,orbit.getDistance()*.28));
      camera.position.add(travel);
      orbit.target.add(travel);
      orbit.update();
      requestAnimationFrame(move);
    }
    window.addEventListener('keydown',e=>{
      const key=e.key.toLowerCase();
      if(e.ctrlKey||e.altKey||e.metaKey||e.target===select||!['w','a','s','d','e','q'].includes(key))return;
      if(!keys.size){previous=performance.now();requestAnimationFrame(move);}
      keys.add(key);
    });
    window.addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));
    window.addEventListener('blur',()=>keys.clear());
  }
  new ResizeObserver(resize).observe(stage);
  draw();
  $('#loader').hidden=true;
}

start().catch(error=>{
  console.error(error);
  $('#loader').textContent='Cannot open the street view. '+error.message;
});
