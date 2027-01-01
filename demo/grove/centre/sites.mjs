// Coordinates follow the surveyed party walls, left to right from the pavement.
// Heights are relative to the pavement (ODN metres). The O’Neill’s setback is handled in replace.js.
export const sites = [
  ['beatnik',244,'Beatnik Emporium',168802130,0,17.48,10.3],
  ['dersim',242,'Dersim',168802134,1,17.4,8.95],
  ['blue',241,'Blue Island',168802131,0,17.35,8.84],
  ['crew',240,'Crew',168802133,0,17.32,8.55],
  ['belgium',234,'Belgium & Blues',360168476,0,17.08,11.05],
  ['mango',230,'Mango',360168469,3,17,10.39],
  ['inset',231,'Tudor Buildings entrance',360168474,3,17.02,10.4],
  ['yun',229,'The Art House',168802136,0,16.94,8.72],
  ['scholars',226,'The Scholars Arms',251744543,22,16.91,13.45],
  ['bangerz',159,'Parkhouse · 96 Above Bar',358519431,0,14.93,10.47],
  ['coffee',155,'Coffee#1',365061654,4,14.81,11.25],
  ['colours',228,'Show Off Your True Colours',168802140,0,16.94,8.96],
  ['nails',235,'The Nail Shop',168802138,0,17.11,9.86],
  ['lloyds',158,'Lloyds Bank',146617562,7,14.94,11.1],
  ['oneills',202,'O’Neill’s',396970862,0,15.97,16.72],
  ['toni',203,'TONI&GUY',396970757,0,16,13.12],
  ['sharkeys',204,'Sharkey’s',251744541,4,16.01,13.05],
  ['burger',163,'Burger King · 98 Above Bar',146617578,3,14.98,11.03],
  ['news',238,'Mikes News',168802139,0,17.18,9.62],
  ['slug',181,'Slug & Lettuce',251422065,2,15.37,10.1],
  ['dao',182,'Bella Italia · 107 Above Bar',358516162,3,15.4,10.55],
];

export function layout(audit,poses){
  return sites.map(([key,camera,label,way,edge,ground,height])=>{
    const id='way/'+way;
    const row=audit.buildings.find(x=>x.id===id);
    if(!row||poses[camera].id!==id)throw Error('City Centre camera mismatch for '+id);
    const wall=row.outline[0], [e,n]=wall[edge], [p,q]=wall[edge+(key==='oneills'?2:1)];
    let endE=p,endN=q;
    // Lloyds spans C158 and C157. The adjoining halves share one bank sign.
    if(key==='lloyds'){
      const adjacent=audit.buildings.find(r=>r.id==='way/146617563').outline[0];
      if(adjacent[7][0]!==endE||adjacent[7][1]!==endN)throw Error('Bank seam moved');
      [endE,endN]=adjacent[0];
    }
    const w=Math.hypot(endE-e,endN-n);
    const u=(endE-e)/w,v=(endN-n)/w;
    if(Math.abs(v)<.94)throw Error('Check street face of '+id);
    return {key,label,id,camera,e,n,u,v,w,ground,height};
  });
}

export function viewpoints(fronts){
  const size=[1200,1000],group='Above Bar · street study';
  const poses=[];
  for(const {key,label,e,n,u,v,w,ground,height} of fronts){
    if(key==='inset')continue;
    const east=v>0;
    const at=(x,y,z)=>[e+x*u+z*v,n+x*v-z*u,ground+y];
    const d=Math.max(height*1.08,w*.85,7);
    poses.push({name:key,label,group,east,size,eye:at(w/2+(key==='news'?2.9:0),1.65,d),target:at(w/2,height*.45,0),fov:66});
    poses.push({name:key+'-side',label:label+' · oblique',group,east,size,eye:at(w/2+(key==='dao'?4.8:-5.2),1.72,d*.8),target:at(w/2,height*.39,0),fov:74});
  }
  poses.push({name:'Bank',label:'90–96 Above Bar Street',group,size:[1600,920],eye:[-994.7,1104,16.7],target:[-972.55,1112,19.25],fov:71},
    {name:'Tudor',label:'Tudor Buildings',group,size:[1600,920],eye:[-1016.6,1482,19.05],target:[-1000,1476,21.9],fov:77},
    {name:'Parade',label:'196–202 Above Bar Street',group,size:[1600,920],eye:[-1021,1520,19.7],target:[-1004,1526,21.2],fov:83},
    {name:'Rooftops',label:'North end from the park',group,size:[1600,920],eye:[-1036,1543,34],target:[-1000,1511,21],fov:78});
  return poses;
}
