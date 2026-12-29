const $=id=>document.getElementById(id);

export function checks(data,byID,open){
  const dialog=$('bench'),pick=$('sample');
  const photos=Object.entries(data.checks||{}).filter(([,r])=>r.photo);
  if(!photos.length){
    for(const key of ['samples','proposals','updated','unresolved'])$('filter').querySelector('[value="'+key+'"]').remove();
    return ()=>{};
  }
  const order=['moresby','national_oceanography_centre','hawkins','alexandra','harbour_hotel','harbour_lights','solent_sky','canute','curtis','royal_albert'];
  const views=new Map();
  function group(label,items){
    const section=document.createElement('optgroup');
    section.label=label;
    for(const [key,item] of items){
      views.set(key,item);
      section.append(new Option(item.title||byID.get(item.id).name,key));
    }
    pick.append(section);
  }
  group('Photographs and models',photos.map(([id,r])=>[r.photo.camera,{id,title:byID.get(id).name,photo:r.photo}])
    .sort(([a],[b])=>order.indexOf(a)-order.indexOf(b)));
  const tours=Object.entries(data.tour);
  group('Ocean Village streets',tours.filter(([,item])=>!item.city));
  const city=tours.filter(([,item])=>item.city);
  if(city.length){
    group('Across Southampton',city.filter(([k])=>!k.startsWith('site')));
    group('Street photo review',city.filter(([k])=>k.startsWith('site')));
  }
  const keys=[...views.keys()];
  function show(key){
    const item=views.get(key),p=item.photo,row=byID.get(item.id);
    const check=data.checks[item.id];
    const ref=item.reference;
    pick.value=key;
    $('position').textContent=(pick.selectedIndex+1)+' / '+keys.length;
    $('more').open=$('earliest').open=false;
    $('more').hidden=!p?.change;
    $('primary').hidden=!(p||ref);
    $('followup').hidden=!p;
    $('earliest').hidden=!item.original;
    if(item.original)$('firstImage').src=item.original;
    $('priorPane').hidden=false;
    $('tourSource').hidden=!!(p||ref);
    dialog.querySelector('.panes').classList.toggle('trio',!!(p||ref));
    $('currentView').textContent='After / rebuilt model';
    const title=item.title||row.name;
    $('priorImage').src=(p||item).before;
    $('priorImage').alt='Previous model of '+title;
    const previous=item.previous??p?.change?.before.median??check.before;
    $('priorCaption').textContent='Same camera as the rebuild · median roof error '+previous+' m';
    $('synthetic').src=(p||item).render;
    $('synthetic').alt='CityForge view of '+title;
    $('grades').replaceChildren();
    if(p){
      $('real').src=p.image;
      $('real').alt=p.title;
      $('origin').textContent=p.independent?'Independent photograph':'Modelling reference · reused';
      $('credit').textContent=p.title+' · '+p.author;
      $('credit').href=p.url;
      $('licence').textContent=p.license;
      $('licence').href=p.license_url;
      $('context').textContent=p.note;
      if(p.change){
        $('altImage').src=p.detail;
        $('altImage').alt='Second CityForge view of '+title;
        $('altNote').textContent=p.change.check;
        $('altLink').textContent='Open photograph · '+p.change.source+' ↗';
        $('altLink').href=p.change.url;
      }
      const v=check.visual;
      for(const field of ['silhouette','openings','materials']){
        const badge=document.createElement('span');
        badge.className=v[field];
        badge.textContent=field+' · '+v[field];
        $('grades').append(badge);
      }
      $('finding').textContent=v.finding;
      $('action').textContent=v.action;
    }else if(item.evidence){
      const e=item.evidence;
      if(ref){
        $('real').src=ref.image;
        $('real').alt=ref.title;
        $('origin').textContent='Modelling reference · '+ref.date;
        $('credit').textContent=ref.author+' · Commons ↗';
        $('credit').href=ref.url;
        $('licence').textContent=ref.license;
        $('licence').href=ref.license_url;
        $('context').textContent='Used to revise the model. Camera position is approximate.';
      }else{
        $('tourSource').textContent='Open modelling photograph ↗';
        $('tourSource').href=e.url;
      }
      $('finding').textContent=[e.observed,e.change,e.unknown].join(' ');
    }else{
      $('tourSource').textContent=check.evidence+' · Open source ↗';
      $('tourSource').href=item.url;
      $('finding').textContent=item.note;
    }
    $('distance').textContent=(row.name||row.address||row.id)+' · Median roof error '+row.fit.median+' m · '+row.fit.hits+' of '+row.fit.cells+' cells · same survey used for modelling';
    if(!dialog.open)dialog.showModal();
    dialog.scrollTop=0;
  }
  pick.onchange=()=>show(pick.value);
  for(const [key,step] of [['back',-1],['forward',1]]){
    $(key).onclick=()=>show(keys[(pick.selectedIndex+step+keys.length)%keys.length]);
  }
  $('toModel').onclick=()=>{dialog.close();open(byID.get(views.get(pick.value).id));};
  $('leave').onclick=()=>dialog.close();
  $('showChecks').hidden=false;
  $('showChecks').onclick=()=>show(keys[0]);
  const linked=location.hash.slice('#benchmark/'.length);
  if(location.hash.startsWith('#benchmark/')&&views.has(linked))show(linked);
  return id=>{
    const record=data.checks[id];
    const key=keys.find(k=>views.get(k).id===id);
    $('paired').hidden=!key;
    $('paired').textContent=(record?.photo||views.get(key)?.reference)?'Compare photograph':'Compare models';
    $('paired').onclick=()=>show(key);
    $('triage').textContent=record?record.evidence+' · '+record.route+(record.proposal==='review'&&record.route!=='Roof proposal'?' · Roof proposal available':''):'';
  };
}
