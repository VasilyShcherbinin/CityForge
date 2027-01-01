// C159, 96 Above Bar Street. Parkhouse shop in the 2021 letting photograph.
// The survey labels the later restaurant. One shop spans the shared footprint.
export default function build({w,box:b,rod:r,panel:p,text:t}){
  const mid=w/2,grey='stone:#a39985',trim='#e5e3d8',ink='#272d34';
  const band=(y,z,h,d,c)=>b(mid,y,z,w,h,d,c);
  const serif={font:'Georgia, serif',weight:400};
  band(7.34,-.105,6.23,.22,grey);
  // Small square tiles in the spandrels between the pale fluted uprights.
  for(const base of [4.23,7.14,9.99]){
    const rows=base>9?2:3, step=base>9?.20:.251;
    for(let j=0;j<rows;j++)for(let i=0;i<20;i++){
      const pitch=(w-1.1)/20;
      b(.55+(i+.5)*pitch,base+(j+.5)*step,.03,pitch-.008,step-.009,.059,
        ['stone:#bbb3a0','stone:#c1b8a5','stone:#bfb6a6'][(i*2+j)%3]);
    }
  }
  band(10.42,.028,.125,.265,'stone:#ccc3b2');
  for(const side of [0,w-.55]){
    b(side+.275,7.31,.07,.55,6.13,.183,'stone:#d2c9b6');
    for(let i=1;i<6;i++)b(side+i*.092,7.31,.163,.018,6.12,.018,'#afa693');
    for(let y=4.3;y<10;y+=.72)b(side+.275,y,.173,.55,.01,.012,'#aca797');
  }
  // In the two broad panes the transom is high. In the three narrow
  // panes it sits close to the sill, as in the Acuitus oblique.
  for(const y of [4.99,7.895]){
    const pitch=(w-1.1)/7;
    let left=.55;
    for(let i=0;i<5;i++){
      const wide=i%2, width=wide?pitch*2:pitch, x=left+width/2;
      b(x,y+1.05,.057,width,2.1,.056,'glass:#627077');
      b(left,y+1.05,.114,.06,2.12,.079,trim);
      b(x,y+(wide?1.69:.34),.118,width,.058,.072,trim);
      if(wide && y<6){
        b(x,y+.892,.091,width-.081,1.51,.008,'#8c9697');
        t('PARKHOUSE',x,y+.946,.099,1.11,.147,ink,serif);
        t('HAMPSHIRE',x,y+.807,.099,.44,.048,ink,serif);
      }
      left+=width;
    }
    b(w-.55,y+1.05,.114,.062,2.12,.079,trim);
    for(const dy of [.01,2.1])b(mid,y+dy,.115,w-1.05,.067,.078,trim);
    b(mid,y-.071,.107,w-1.03,.077,.217,'#bbb9af');
  }
  // Granite portico with a deeply set three-part security shutter.
  const granite='stone:#544f50';
  band(1.99,-.205,4.52,.15,ink);
  for(const x of [.235,w-.235])b(x,1.994,.054,.47,4.47,.346,granite);
  band(3.423,.054,1.61,.346,granite);
  band(4.236,.11,.065,.393,'stone:#c7bea9');
  b(mid,2.624,.19,w-.88,.055,.116,'metal:#ded4c2');
  const pitch=(w-.94)/3;
  for(let i=0;i<3;i++){
    const x=.47+pitch*(i+.5);
    b(x,1.20,-.039,pitch-.018,2.77,.105,'metal:#343f49');
    for(let j=0;j<46;j++)b(x,.034+j*.056,.018,pitch-.024,.014,.012,'#273440');
    if(i===1)continue;
    t('WE HAVE MOVED TO A',x,1.995,.031,1.05,.067,trim);
    t('NEW HOME',x,1.822,.031,1.09,.152,'#76bde0',{...serif,italic:true});
    t('Westquay, Southampton',x,1.638,.031,1.04,.059,trim,serif);
    t('OPEN FROM 13TH SEPTEMBER',x,1.403,.031,1.21,.048,trim);
    t('laingshampshire.com',x,1.058,.031,.8,.065,trim,serif);
  }
  for(let i=0;i<=3;i++)b(.47+pitch*i,1.21,.039,.045,2.77,.044,'metal:#28353c');
  b(mid,3.489,.305,4.32,.93,.183,'#aca292');
  t('PARKHOUSE',mid,3.552,.409,2.67,.394,'#fbf9f3',serif);
  t('H A M P S H I R E',mid,3.205,.409,.8,.076,trim);
  for(const x of [1.02,w-1.02]){
    r(x,4.26,.147,x,4.53,.244,.036,'metal');
    r(x,4.48,.223,x,4.54,.255,.064,'#c3c1b5');
  }
  const ax=w-.39;
  p([[ax-.136,4.42,.187],[ax+.136,4.42,.187],[ax,4.66,.187]],'#28607a');
  t('A',ax,4.497,.19,.088,.089,trim);
  // Folded letting plate across the right end of the original sign.
  const yaw=-.32;
  const board=(y,h,c,z)=>p([[4.67,y-h/2,z],[5.53,y-h/2,z+.285],
    [5.53,y+h/2,z+.285],[4.67,y+h/2,z]],c);
  board(3.505,.977,trim,.413);
  board(3.72,.445,'#203260',.424);
  t('SHOP',5.1,3.841,.584,.415,.138,trim,{yaw});
  board(3.625,.151,'#cc252c',.437);
  t('UNDER OFFER',5.1,3.625,.591,.7,.086,trim,{yaw});
  t('Keygrove',5.1,3.334,.58,.727,.174,'#203260',{...serif,yaw});
  // Photographed pavement litter bin. Retain pedestrian clearance at the wall.
  const x=2.67,z=3.01;
  b(x,.578,z,.714,1.263,.693,'metal:#343d42');
  b(x,1.233,z,.747,.083,.727,'metal:#969b99');
  b(x,.531,z+.357,.642,1.002,.038,'#71b6d2');
  b(x,.781,z+.381,.625,.48,.019,'#f3ebd7');
  b(x,1.088,z+.353,.601,.11,.019,'#111b20');
  t('WHY ARE PEOPLE',x,.911,z+.398,.499,.058,ink);
  t('DROPPING LITTER?',x,.821,z+.398,.524,.06,ink);
  for(let i=0;i<3;i++)b(x,.709-i*.038,z+.396,.453,.012,.009,'#766b3b');
  b(x-.348,.586,z,.041,.924,.569,'#ddd4b0');
}
