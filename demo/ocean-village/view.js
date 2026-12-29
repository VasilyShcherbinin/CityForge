import {elevation,relief} from './terrain.js';
import {finish} from './surfaces.js';
import {review} from './review.js';
import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {Water} from 'three/addons/objects/Water.js';

const $=id=>document.getElementById(id),stage=$('stage'),data=window.DATA;
$('count').textContent=data.buildings;
$('piers').textContent=data.piers;
$('craft').textContent=data.boats;

const views={
  marina:{eye:[248,173,177],look:[7,7,11],angle:43, width:381,
    title:'Ocean Village Marina',
    note:'Mapped quays and pontoons frame the basin. The boats and berth layout are illustrative.'},
  hotel:{eye:[-24,25,112],look:[-102,14,37],angle:36,width:114,
    title:'Southampton Harbour Hotel',
    note:'The stepped decks and rounded bow are an interpretation of the waterfront hotel.'},
  tower:{eye:[-16,62,-20],look:[-149,42,-89],angle:44,width:102,
    title:'Moresby Tower',
    note:'The tower rises above the western quay. Window patterns and materials are reconstructed.'},
  waterline:{eye:[42,4,5],look:[-89,12,13],angle:39,width:0,
    title:'Across the basin',
    note:'A view from just above the water. Reflections and waves are generated in the viewer.'},
  plan:{eye:[0,580,.01],look:[0,0,0],angle:37,width:405,
    title:'Marina plan',
    note:'North is up. The marina opens onto the River Itchen to the east.'}
};

const expanded=data.buildings>data.originalCount;
if(expanded){
  Object.assign(views,{
    marys:{eye:[-243,124,-666],look:[-338,20,-826],angle:48,width:235,
      title:'St Mary’s Church',note:'The spire marks Chapel Road. Look north towards St Mary’s Stadium and the railway.'},
    stadium:{eye:[134,231,-993],look:[-38,8,-1150],angle:46,width:306,
      title:'St Mary’s Stadium',note:'The roof opening and football pitch follow mapped outlines. Seating and trusses are illustrative.'},
    bridge:{eye:[570,137,94],look:[405,14,-385],angle:43,width:860,
      title:'Itchen Bridge',note:'The A3025 crosses the River Itchen. The deck follows the measured rise, with simplified approaches and piers.'},
    plan:{eye:[240,2790,-569.99],look:[240,0,-570],angle:46,width:2070,
      title:'Southampton waterfront',note:'North is up. St Mary’s lies above Ocean Village, with Itchen Bridge crossing to the east.'}
  });
  for(const key of ['marys','stadium','bridge'])$(key).hidden=false;
}

if(data.bounds?.[0]<-1500){
  document.querySelector('h1').textContent='Southampton';
  document.querySelector('.brand small').textContent='CityForge / 3D map';
  const city={
    centre:{eye:[-712,524,-387],look:[-1185,10,-892],angle:49,width:1090,
      title:'City centre',note:'Follow the old town walls past Westquay to the Bargate. IKEA stands west of the shopping centre.'},
    bargate:{eye:[-959,15,-839],look:[-965,8,-800],angle:38,width:41,
      title:'The Bargate',note:'The twin towers face north along Above Bar Street. The archways and stonework come from the architectural study.'},
    westquay:{eye:[-981,140,-552],look:[-1173,19,-824],angle:47,width:382,
      title:'Westquay',note:'The ribbed façade of Westquay South overlooks the town walls. The larger shopping centre extends north towards Portland Terrace.'},
    ikea:{eye:[-1645,96,-773],look:[-1448,14,-861],angle:42,width:230,
      title:'IKEA Southampton',note:'The store faces West Quay Road. Its open parking decks sit to the south.'}
  };
  Object.assign(views,city);
  for(const key in city)$(key).hidden=false;
  const [west,south,east,north]=data.bounds;
  const x=(west+east)/2,z=-(north+south)/2;
  views.plan={eye:[x,3000,z+.01],look:[x,0,z],angle:43,width:(east-west)*1.06,
    title:'Southampton plan',note:'North is up. The map runs from the western docks through the city centre to St Mary’s and across the Itchen.'};
}

const v=xyz=>new T.Vector3(...xyz);
const sunDir=v([.41,.84,1.0]).normalize();

// Seamless procedural panorama used for both the sky and the glass reflections.
function daylight(){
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

function waveNormals(){
  // Integer spatial frequencies keep the directional wave tile periodic.
  const n=256,pixels=new Uint8Array(4*n*n);
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){
    let u=x*2*Math.PI/n,v=y*2*Math.PI/n,i=4*(x+n*y);
    const roll=Math.sin(5*u+19*v+.9*Math.sin(3*u-4*v));
    const chop=Math.sin(12*u-8*v+Math.cos(3*u+5*v));
    const ripple=Math.sin(14*u+37*v+Math.sin(8*u-3*v));
    pixels[i]=128+13*roll+10*chop+4*ripple;
    pixels[i+1]=128+24*roll-8*chop+14*ripple;
    pixels[i+2]=251;pixels[i+3]=255;
  }
  const normal=new T.DataTexture(pixels,n,n);
  normal.wrapS=normal.wrapT=T.RepeatWrapping;
  normal.magFilter=T.LinearFilter;
  normal.generateMipmaps=true;
  normal.minFilter=T.LinearMipmapLinearFilter;
  normal.needsUpdate=true;
  return normal;
}

function surface(mesh){
  // Water expects local +Z as its plane normal. Keep the mapped shoreline.
  const geom=mesh.geometry.clone();
  geom.computeBoundingBox();
  const level=geom.boundingBox.max.y;
  geom.translate(0,-level,0).rotateX(Math.PI/2);
  const water=new Water(geom,{
    textureWidth:1024,textureHeight:768,waterNormals:waveNormals(),
    sunDirection:sunDir,sunColor:0x9ac2c7,waterColor:0x107b83,
    distortionScale:3.7,clipBias:.0001,fog:true
  });
  water.material.uniforms.size.value=7.3;
  water.rotation.x=-Math.PI/2;
  water.position.y=level;
  water.receiveShadow=true;
  mesh.visible=false;
  return water;
}

async function start(){
  const bytes=Uint8Array.from(atob(data.model),c=>c.charCodeAt(0));
  data.model=null;
  const inflating=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  const asset=await new Response(inflating).arrayBuffer();
  $('export').href=URL.createObjectURL(new Blob([asset],{type:'model/gltf-binary'}));
  $('export').hidden=false;

  const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio,1.75));
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=T.PCFShadowMap;
  renderer.shadowMap.autoUpdate=false;
  stage.append(renderer.domElement);

  const scene=new T.Scene(),camera=new T.PerspectiveCamera(43,1,.25,6500);
  const orbit=new OrbitControls(camera,renderer.domElement);
  orbit.minDistance=4;
  orbit.maxDistance=4100;
  orbit.maxPolarAngle=Math.PI*.4999;
  orbit.screenSpacePanning=false;
  const sun=new T.DirectionalLight(0xffefd4,2.54);
  sun.position.copy(sunDir).multiplyScalar(750);
  sun.castShadow=true;
  const pixels=Math.min(3072,renderer.capabilities.maxTextureSize);
  sun.shadow.mapSize.set(pixels,pixels);
  sun.shadow.normalBias=.083;
  sun.shadow.bias=-.000036;
  sun.shadow.radius=1.35;
  Object.assign(sun.shadow.camera,{left:-325,right:325,top:325,bottom:-325,near:1,far:1500});
  sun.shadow.camera.updateProjectionMatrix();
  scene.add(sun,sun.target,new T.HemisphereLight(0xe6f5ff,0xf9e2c9,1.24));
  scene.fog=new T.Fog(0xe1e9e7,260,860);
  scene.background=daylight();

  const district=(await new GLTFLoader().parseAsync(asset,'')).scene;
  let boats,water;
  district.traverse(m=>{
    if(!m.isMesh)return;
    if(m.name==='Water'&&renderer.extensions.has('EXT_color_buffer_float')){
      water=surface(m);
      return;
    }
    if(m.name==='Boats')boats=m;
    m.material=finish(m,scene.background);
    m.castShadow=m.name!=='Balustrades'&&m.name!=='Water';
    m.receiveShadow=true;
  });
  if(water)scene.add(water);
  scene.add(district);
  if(!boats)throw Error('The model is missing its boats.');

  const waterMask=district.getObjectByName('Water');
  const down=new T.Raycaster(new T.Vector3(),new T.Vector3(0,-1,0));
  function floorAt(p){
    const [west,south,east,north]=data.bounds;
    if(p.x<west||p.x>east||-p.z<south||-p.z>north)return 0;
    down.ray.origin.set(p.x,100,p.z);
    return down.intersectObject(waterMask).length?0:elevation(data.terrain,p.x,-p.z);
  }
  let waiting=false,active='marina';
  function draw(){
    // Follow uphill pans and prevent close zooms from going beneath the mesh.
    if(data.terrain&&active!=='review'){
      const lift=Math.max(0,floorAt(orbit.target)-orbit.target.y);
      orbit.target.y+=lift;
      camera.position.y+=lift;
      if(camera.position.y<36){
        camera.position.y=Math.max(camera.position.y,floorAt(camera.position)+.45);
        camera.lookAt(orbit.target);
      }
    }
    // Keep the subject clear when zooming out from a close-up preset.
    scene.fog.near=orbit.getDistance();
    // Separate the centimetre-spaced paving layers at district scale.
    camera.near=active==='review' ? .25:Math.max(.25,scene.fog.near*.045);
    camera.updateProjectionMatrix();
    scene.fog.far=scene.fog.near+Math.max(455,scene.fog.near*1.45);
    if(expanded){
      const focus=orbit.target;
      const radius=Math.min(2200,Math.max(325,orbit.getDistance()*.86));
      if(sun.target.position.distanceTo(focus)>radius*.2||Math.abs(radius-sun.shadow.camera.right)>radius*.18){
        sun.target.position.copy(focus);
        sun.position.copy(focus).addScaledVector(sunDir,radius*2.2);
        Object.assign(sun.shadow.camera,{left:-radius,right:radius,top:radius,bottom:-radius,far:radius*4.4});
        sun.shadow.camera.updateProjectionMatrix();
        renderer.shadowMap.needsUpdate=true;
      }
    }
    $('north').querySelector('svg').style.transform='rotate('+orbit.getAzimuthalAngle()+'rad)';
    renderer.render(scene,camera);
    waiting=false;
  }
  function requestDraw(){
    if(!waiting)requestAnimationFrame(draw);
    waiting=true;
  }
  const setRelief=relief(district,renderer,requestDraw);
  function frame(){
    const width=stage.clientWidth,height=stage.clientHeight,bar=document.querySelector('.key').offsetHeight;
    renderer.setSize(width,height);
    camera.aspect=width/height;
    if(active==="review"){camera.clearViewOffset();camera.updateProjectionMatrix();requestDraw();return;}
    const {angle,width:span,eye,look}=views[active];
    const distance=v(eye).distanceTo(v(look));
    const radius=Math.tan(T.MathUtils.degToRad(angle/2));
    const scale=Math.max(radius/(1-bar/height),span/(2*distance*camera.aspect));
    camera.fov=T.MathUtils.radToDeg(2*Math.atan(Math.min(active==='plan'?2:1.26,scale)));
    camera.setViewOffset(width,height,0,(active==='plan'&&expanded ? bar+20 : bar*.9)/2,width,height);
    camera.updateProjectionMatrix();
    requestDraw();
  }
  function go(id){
    inspector.close();
    setRelief(false);
    active=id;
    const {eye,look,title,note}=views[id];
    orbit.target.copy(v(look));camera.position.copy(v(eye));
    if(data.terrain&&!['plan','waterline','marina','bridge'].includes(id)){
      const shift=elevation(data.terrain,look[0],-look[2])-2.6;
      camera.position.y+=shift;
      orbit.target.y+=shift;
    }
    camera.zoom=1;
    orbit.update();
    for(const key in views)$(key).setAttribute('aria-pressed',String(key===id));
    $('caption').textContent=title;
    $('note').textContent=note;
    frame();
  }
  function zoom(scale){
    camera.position.sub(orbit.target).multiplyScalar(scale).add(orbit.target);
    orbit.update();
  }
  const inspector=review({data,district,scene,orbit,camera,canvas:renderer.domElement,requestDraw,
    enter(){setRelief(false);active='review';frame();},exit(){go('marina');}});
  $('closer').onclick=()=>zoom(.77);
  $('further').onclick=()=>zoom(1/.77);
  $('reset').onclick=()=>go('marina');
  $('north').onclick=()=>go('plan');
  $('boats').onclick=()=>{
    boats.visible=!boats.visible;
    $('boats').setAttribute('aria-pressed',String(boats.visible));
    $('boats').querySelector('span').textContent=boats.visible?'Hide boats':'Show boats';
    renderer.shadowMap.needsUpdate=true;
    requestDraw();
  };
  for(const key in views)$(key).onclick=()=>go(key);
  renderer.shadowMap.needsUpdate=true;
  const preset=location.hash.slice(1);
  go(preset==='terrain'?'plan':Object.hasOwn(views,preset)?preset:'marina');
  if(preset==='terrain')setRelief(true);
  inspector.initial();
  draw();
  $('loader').hidden=true;
  orbit.addEventListener('change',requestDraw);
  new ResizeObserver(frame).observe(stage);
}
start().catch(error=>{
  console.error(error);
  $('loader').textContent='The 3D view could not start. Open this file in a current WebGL 2 browser. '+error.message;
});
