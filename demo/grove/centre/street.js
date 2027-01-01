import {facade} from './facade.js';

// Park-edge railings and street furniture from the view across Above Bar.
// x increases south from 1538 N. z increases west from -1004 E.
// Levels interpolate the local SurveyCentre10 terrain along the two runs.
export function street(scene,maps){
  const site={key:'Park edge',e:-1004,n:1538,u:0,v:-1,ground:17};
  scene.add(facade(site,maps,scene.background,({box,rod,panel})=>{
    const iron='#252b2b';
    const fence=(x0,x1,z0,z1,h0,h1)=>{
      const span=Math.hypot(x1-x0,z1-z0);
      const n=Math.ceil(span/.145);
      const at=(t,y)=>[x0+(x1-x0)*t,h0+(h1-h0)*t+y,z0+(z1-z0)*t];
      for(const h of [.13,.91])rod(...at(0,h),...at(1,h),.021,iron);
      for(let i=0;i<=n;i++){
        const t=i/n,post=i%12===0;
        const [x,y,z]=at(t,1.04);
        rod(...at(t,post?-.18:.115),x,y,z,post?.026:.011,iron);
        const r=post?.048:.023;
        box(x,y-.014,z,2*r,.025,2*r,iron);
        for(const side of [-1,1]){
          panel([[x-r,y,z+side*r],[x+r,y,z+side*r],[x,y+.113,z]],iron);
          panel([[x+side*r,y,z-r],[x+side*r,y,z+r],[x,y+.113,z]],iron);
        }
      }
    };
    // Keep the ends open at the park entrances and existing zebra crossing.
    fence(-10,14,16.62,14.68,.69,.54);
    fence(14,26.2,14.68,13.7,.54,.46);
    fence(-17,-4.6,-1.55,-.66,.64,.55);
    fence(-4.6,-4.6,-.66,-10.4,.55,.61);
    box(13.1,.945,15.13,.82,.92,.37,'#546660');
    box(13.1,1.426,15.13,.87,.055,.4,'#38463e');
    for(let j=0;j<6;j++)box(12.91,.69+.04*j,14.935,.26,.016,.022,iron);
    // Slim grey pavement light beside the change in shop height.
    const x=8.2,z=3.83;
    rod(x,.29,z,x,1.55,z,.101,'metal:#797e7a');
    rod(x,1.55,z,x,8.65,z,.065,'metal:#9a9c96');
    for(const y of [1.54,2.91,3.74,8.51])rod(x,y,z,x,y+.055,z,.093,iron);
    rod(x,8.55,z,x,8.78,z+.87,.048,'metal');
    box(x,8.77,z+1.06,.29,.13,.72,'#6b706f');
    box(x,8.701,z+1.1,.25,.045,.56,'#ece7d5');
  }));
}
