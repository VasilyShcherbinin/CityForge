import {elevation} from './terrain.js';
import {checks} from './checks.js';
import * as T from 'three';

const $=id=>document.getElementById(id);
const museum='way/31861783';

export function review({data,district,scene,orbit,camera,canvas,requestDraw,enter,exit}){
  const records=data.records,byID=new Map(records.map(r=>[r.id,r]));
  const additions=new Set(records.slice(data.originalCount).map(r=>r.id));
  $('audit').hidden=!additions.size;
  const updateCheck=checks(data,byID,open);
  const batch=data.batch?.buildings||{};
  let prior={};
  if(data.batch){
    for(const hash of [data.batch.baseline,data.batch.earlier,data.batch.historic,data.batch.previous,data.marina,data.flat].filter(Boolean)){
      try{Object.assign(prior,JSON.parse(localStorage.getItem('cityforge/ocean/'+hash))||{});}catch{}
    }
  }else{
    for(const key of ['batch','views','fronts'])$('filter').querySelector('[value="'+key+'"]').remove();
  }
  const storage='cityforge/ocean/'+data.hash;
  let decisions={},current,queue=[],street=false,ship=false,down;
  try{decisions=JSON.parse(localStorage.getItem(storage))||{};}catch{}
  const line=new T.LineSegments(new T.BufferGeometry(),new T.LineBasicMaterial({color:0xffad39,depthTest:true}));
  line.renderOrder=9;
  scene.add(line);
  const status=r=>decisions[r.id]?.status||'open';
  const label=r=>r.name||r.address||r.use+' · '+r.id;
  function refresh(){
    const filter=$('filter').value,query=$('find').value.trim().toLowerCase();
    queue=records.filter(r=>(filter==='all'||(filter==='city'&&additions.has(r.id))||
      (filter==='worse'&&data.checks?.[r.id]?.worse)||(filter==='deferred'&&data.deferred?.[r.id])||(filter==='reviewed'&&data.checks?.[r.id]?.reviewed)||(filter==='leads'&&data.leads?.[r.id])||
      (filter==='occupant'&&r.occupant)||(filter==='regression'&&r.flags.includes('Roof error increased over 0.5 m'))||(filter==='updated'&&data.checks?.[r.id]?.updated)||(filter==='unresolved'&&data.checks?.[r.id]?.evidence?.startsWith('Unresolved'))||(filter==='samples'&&data.checks?.[r.id]?.photo)||(filter==='proposals'&&data.checks?.[r.id]?.proposal==='review')||(filter==='batch'&&batch[r.id])||(filter==='views'&&batch[r.id]?.view)||(filter==='fronts'&&batch[r.id]?.frontage)||(filter==='flags'?r.flags.length:filter===status(r)))&&
      [r.name,r.street,r.address,r.id,r.use,r.model,...r.flags].join(' ').toLowerCase().includes(query));
    $('pick').replaceChildren(...queue.map(r=>new Option((r.flags.length?'⚑ ':'')+label(r)+' — '+r.street,r.id)));
    $('progress').textContent=queue.length+' / '+records.length;
    $('prev').disabled=$('next').disabled=$('pick').disabled=!queue.length;
    if(!queue.length)$('pick').add(new Option('No matching buildings',''));
    if(current)$('pick').value=current.id;
  }
  function save(){
    decisions[current.id]={status:$('decision').value,notes:$('notes').value};
    try{
      localStorage.setItem(storage,JSON.stringify(decisions));
      $('saved').textContent='Saved in this browser for this model.';
    }catch{$('saved').textContent='Local storage unavailable. Export to keep your notes.';}
  }
  $('notes').oninput=save;
  $('decision').onchange=()=>{
    save();
    const next=queue[(queue.indexOf(current)+1)%queue.length];
    refresh();
    if(!queue.includes(current))select(queue.includes(next)?next:queue[0]);
  };
  $('download').onclick=()=>{
    const reviews=records.map(r=>({id:r.id,name:r.name,street:r.street,flags:r.flags,fit:r.fit,status:status(r),...decisions[r.id]}));
    const url=URL.createObjectURL(new Blob([JSON.stringify({glb_sha256:data.marina,reviews:reviews.slice(0,data.originalCount).filter(r=>!byID.get(r.id).before),
      district:{glb_sha256:data.hash,reviews:reviews.filter(r=>additions.has(r.id)||byID.get(r.id).before)}},null,2)],{type:'application/json'}));
    const a=document.createElement('a');
    a.href=url;a.download='ocean-reviews.json';a.click();
    setTimeout(()=>URL.revokeObjectURL(url),5000);
  };
  function frame(){
    if(!current)return;
    const r=current;
    const ground=r.ground??2.6;
    const points=r.outline.flat().map(([x,y])=>new T.Vector3(x,ground+.2,-y));
    const bounds=new T.Box3().setFromPoints(points);
    const centre=bounds.getCenter(new T.Vector3());
    centre.y+=r.height*.4;
    const size=bounds.getSize(new T.Vector3());
    const eye=new T.Vector3(r.eye[0],(r.eye_ground??2.6)+1.65,-r.eye[1]);
    const aim=new T.Vector3(r.target[0],ground+Math.min(6,r.height*.42),-r.target[1]);
    const pitch=T.MathUtils.radToDeg(Math.atan2(aim.y-eye.y,Math.hypot(aim.x-eye.x,aim.z-eye.z)));
    const url=new URL('https://www.google.com/maps/@');
    url.search=new URLSearchParams({api:1,map_action:'pano',viewpoint:[r.lat,r.lon].join(','),heading:r.heading,pitch:pitch.toFixed(1),fov:85});
    $('google').href=url.href;
    orbit.maxPolarAngle=Math.PI*.85;
    orbit.minDistance=.25;
    const pose=data.checks?.[r.id]?.photo?.pose||Object.values(data.tour||{}).find(item=>item.id===r.id)?.pose;
    if(pose)$('coverage').textContent='Street level adjusts the tour camera for local ground height. Google opens the planned road position and may snap to another panorama.';
    if(ship){
      const offset=elevation(data.terrain,-152,279)-2.6;
      camera.position.set(-141,17+offset,-257);
      orbit.target.set(-152,9+offset,-279);
      camera.fov=2*T.MathUtils.radToDeg(Math.atan(.71/Math.min(1.4,camera.aspect)));
    }else if(street&&pose){
      const [x,y,z]=pose.eye,[tx,ty,tz]=pose.target;
      camera.position.set(x,z+elevation(data.terrain,x,y)-2.6,-y);
      orbit.target.set(tx,tz+ground-2.6,-ty);
      camera.fov=T.MathUtils.radToDeg(2*Math.atan(18/pose.lens*Math.max(Math.min(1,pose.aspect),Math.min(1,1/pose.aspect)/camera.aspect)));
    }else if(street){
      camera.position.copy(eye);
      orbit.target.copy(aim);
      camera.fov=T.MathUtils.radToDeg(2*Math.atan(Math.tan(85*Math.PI/360)/camera.aspect));
    }else{
      const direction=eye.clone().sub(centre);
      if(r.id===museum)direction.set(-1,0,.22);
      if(r.id==='way/53669936')direction.set(1,0,.24);
      if(r.id==='relation/366200')direction.set(.85,0,.52);
      const waterfront=batch[r.id]?.frontage;
      if(waterfront){
        direction.set(1,0,waterfront==='quay' ? .06 : .68);
        centre.y+=r.height*.1;
      }
      direction.y=0;direction.normalize();
      direction.y=waterfront ? .18 : r.id==='relation/366200'?1.3:.55;
      const distance=Math.hypot(size.x,size.z,r.height)*1.32/Math.min(1,camera.aspect);
      camera.position.copy(centre).addScaledVector(direction.normalize(),Math.max(distance,12));
      orbit.target.copy(centre);
      camera.fov=47;
    }
    line.visible=!street&&!ship;
    $('ship').setAttribute('aria-pressed',String(ship));
    const segments=[];
    for(const ring of r.outline){
      for(let i=1;i<ring.length;i++){
        const [a,b]=ring[i-1],[dx,dy]=[ring[i][0]-a,ring[i][1]-b];
        const n=Math.max(1,Math.ceil(Math.hypot(dx,dy)/2));
        for(let j=0;j<n;j++)for(const t of [j/n,(j+1)/n]){
          const x=a+t*dx,y=b+t*dy;
          segments.push(new T.Vector3(x,Math.max(ground,elevation(data.terrain,x,y))+.21,-y));
        }
      }
    }
    line.geometry.dispose();
    line.geometry=new T.BufferGeometry().setFromPoints(segments);
    $('outside').setAttribute('aria-pressed',String(!street&&!ship));
    $('street').setAttribute('aria-pressed',String(street));
    orbit.update();enter();
  }
  function select(r){
    current=r;
    if(r)updateCheck(r.id);
    ship=false;
    $('ship').hidden=$('photo').hidden=r?.id!==museum;
    $('record').hidden=!r;
    if(!r){line.visible=false;requestDraw();return;}
    $('pick').value=r.id;
    $('subject').textContent=label(r);
    const leads=data.leads?.[r.id]||[];
    $('leads').open=false;
    $('leads').hidden=!leads.length;
    const link=(text,url)=>{
      const a=document.createElement('a');
      a.textContent=text;a.target='_blank';a.rel='noopener noreferrer';a.href=url;
      return a;
    };
    $('leadLinks').replaceChildren(...leads.map(v=>link('#'+v.page+' · '+v.match+' · '+v.distance+' m · '+v.title+' ↗','https://commons.wikimedia.org/?curid='+v.page)));
    const deferred=data.deferred?.[r.id];
    if(deferred)$('leadLinks').prepend(Object.assign(document.createElement('p'),{textContent:'Photo '+deferred.page+' · '+deferred.note}));
    $('mappedUse').replaceChildren();
    if(r.occupant){
      const {id,name,...uses}=r.occupant;
      $('mappedUse').append(link('Mapped occupant · '+[name,...Object.values(uses)].filter(Boolean).join(' · ')+' ↗','https://www.openstreetmap.org/'+id));
    }
    $('address').textContent=(r.address&&r.address!==r.street?r.address+' · ':'')+'View from '+r.street;
    $('usage').textContent=r.occupant?'Mapped occupant · '+r.use.replaceAll('_',' '):r.use.replaceAll('_',' ');
    $('osm').textContent='OSM '+r.id;
    $('osm').href='https://www.openstreetmap.org/'+r.id;
    $('kind').textContent=r.model+' · '+r.height.toFixed(1)+' m · '+r.source+(data.terrain?' · Base '+r.ground.toFixed(1)+' m ODN':'');
    $('coverage').textContent=(r.clear?'':'Potential obstruction. ')+'Opens the planned street view. Google may use a different position or have no coverage.';
    const f=r.fit;
    $('roof').textContent=f.hits?'Roof vs LiDAR · '+f.median.toFixed(2)+' m median absolute difference. '+f.large+' of '+f.hits+' samples differ by over 3 m.':'No comparable roof samples.';
    if(r.before?.median!=null) $('roof').textContent+=' Earlier city median '+r.before.median.toFixed(2)+' m.';
    const comparison=data.checks?.[r.id];
    if(comparison?.reviewed)$('roof').textContent+=' Before photo revision '+comparison.photoBaseline.toFixed(2)+' m.'+(comparison.worse?' Increased by over 0.50 m.':'');
    $('reasons').replaceChildren(...r.flags.map(reason=>{
      const div=document.createElement('div');div.textContent='⚑ '+reason;return div;
    }));
    const item=batch[r.id],old=prior[r.id];
    $('previous').textContent=old?'Previous assessment · '+old.status+' '+old.notes:'';
    $('history').hidden=!item;
    $('compare').hidden=!item?.view;
    $('facades').hidden=$('reference').hidden=!item?.frontage;
    if(item?.frontage){
      const admiral=item.frontage==='admirals';
      $('reference').textContent=admiral?'Architect’s photographs ↗':'Marina photographs ↗';
      $('reference').href=admiral?'https://hgp-architects.co.uk/projects/admirals-quay/':'https://www.mdlmarinas.co.uk/marinas/mdl-ocean-village-marina/photo-gallery/';
    }
    if(item){
      const f=item.before;
      $('delta').textContent=f.median+' m median difference · '+f.large+' of '+f.hits+' over 3 m.';
      $('check').textContent=item.check;
    }
    $('notes').value=decisions[r.id]?.notes||'';
    $('decision').value=status(r);
    $('saved').textContent='Reviews stay local. Export to share them.';
    frame();
  }
  function open(r){
    $('review').hidden=false;
    $('inspect').setAttribute('aria-pressed','true');
    document.querySelector('main').classList.add('reviewing');
    $('find').value='';$('filter').value='all';street=false;
    refresh();enter();select(r);
    $('review').scrollTop=0;
  }
  function close(){
    $('review').hidden=true;line.visible=false;
    $('inspect').setAttribute('aria-pressed','false');
    document.querySelector('main').classList.remove('reviewing');
    orbit.maxPolarAngle=Math.PI*.4999;
    orbit.minDistance=4;
  }
  $('compare').onclick=()=>compare(batch[current.id].view);
  $('facades').onclick=()=>compare(batch[current.id].frontage);
  function compare(key){
    const names={towers:'Western skyline',admirals:'Admiral’s Quay',quay:'Alexandra Quay'};
    $('compareName').textContent=names[key]||label(current);
    [$('oldView').src,$('newView').src]=data.photos[key];
    $('divider').value=50;
    $('divider').oninput();
    $('comparison').showModal();
  };
  $('divider').oninput=()=>document.querySelector('.pair').style.setProperty('--split',$('divider').value+'%');
  $('done').onclick=()=>$('comparison').close();
  $('inspect').onclick=()=>$('review').hidden?open(current||byID.get(museum)):exit();
  $('dismiss').onclick=exit;
  $('outside').onclick=()=>{ship=false;street=false;frame();};
  $('street').onclick=()=>{ship=false;street=true;frame();};
  $('ship').onclick=()=>{street=false;ship=true;frame();};
  $('filter').onchange=$('find').oninput=()=>{refresh();select(queue[0]);};
  $('pick').onchange=()=>select(byID.get($('pick').value));
  for(const [id,delta] of [['prev',-1],['next',1]]){
    $(id).onclick=()=>select(queue[(queue.indexOf(current)+queue.length+delta)%queue.length]);
  }
  const ray=new T.Raycaster();
  canvas.addEventListener('pointerdown',e=>{down=[e.clientX,e.clientY];});
  canvas.addEventListener('pointerup',e=>{
    if(!down||e.button!==0||Math.hypot(e.clientX-down[0],e.clientY-down[1])>4)return;
    const b=canvas.getBoundingClientRect();
    ray.setFromCamera({x:2*(e.clientX-b.left)/b.width-1,y:1-2*(e.clientY-b.top)/b.height},camera);
    if(!$('altitude').hidden){
      const [point]=ray.intersectObject(district.getObjectByName('Land'));
      $('reading').textContent=point?point.point.y.toFixed(1)+' m above datum':'Outside mapped land';
      return;
    }
    const [hit]=ray.intersectObject(district);
    if(!hit)return;
    if(hit.object.name==='Lightship'){open(byID.get(museum));$('ship').click();return;}
    const row=records.find(r=>{
      const range=r.faces[hit.object.name];
      return range&&hit.faceIndex>=range[0]&&hit.faceIndex<range[1];
    });
    if(row)open(row);
  });
  return {close,initial(){if(location.hash==='#benchmark')$('showChecks').click();const r=byID.get(location.hash.slice(1));if(r)open(r);}};
}
