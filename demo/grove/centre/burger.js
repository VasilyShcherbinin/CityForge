// No. 98, southern half of C163, shown in the 2012–16 trading period.
export default function build({w,box:b,text:t,rod:r}){
  const m=w/2, red='#c5271d', white='#f7f4eb', black='#242124';
  const trim='metal:#d3d2c9', stone='stone:#c0b7a4', granite='stone:#746d68';
  const band=(y,z,h,d,c)=>b(m,y,z,w,h,d,c);

  // Continue the five-light runs over Parkhouse. Broad lights have their
  // transoms near the head. The three narrow lights open near the sill.
  band(7.57,-.148,6.9,.29,'stone:#938677');
  const edge=.43, span=w-2*edge, pitch=span/7;
  for(const [base,end,rows] of [[4.2,4.94,3],[7.08,7.88,3],[10.07,10.97,4]]){
    const tileH=(end-base)/rows,tileW=span/22;
    for(let j=0;j<rows;j++)for(let k=0;k<22;k++){
      b(edge+tileW*(k+.5),base+tileH*(j+.5),.026,tileW-.01,tileH-.009,.06,
        [stone,'stone:#b4ac9a','stone:#c9c4b3','stone:#bdb6a7'][(k*k+3*j+k*j)%4]);
    }
  }
  for(const x of [edge/2,w-edge/2]){
    b(x,7.55,.055,edge,6.8,.211,'stone:#d6cdbb');
    for(let i=-2;i<=2;i++)b(x+.075*i,7.55,.166,.011,6.79,.016,'#aba593');
    for(let j=0;j<9;j++)b(x,4.48+.742*j,.176,edge,.012,.009,'#bab3a7');
  }
  for(const y of [4.94,7.88]){
    let x=edge;
    for(let i=0;i<5;i++){
      const wide=i%2, width=pitch*(1+wide);
      b(x+width/2,y+1.07,.049,width,2.14,.044,wide?'glass:#455560':'glass:#5f6a6f');
      b(x,y+1.07,.108,.056,2.19,.069,trim);
      b(x+width/2,y+(wide?1.78:.36),.112,width,.058,.07,trim);
      x+=width;
    }
    b(w-edge,y+1.07,.108,.056,2.19,.069,trim);
    for(const dy of [0,2.14])b(m,y+dy,.103,span+.08,.063,.083,trim);
    b(m,y-.064,.116,span+.07,.076,.231,'stone:#b9b5a8');
  }
  band(10.99,.061,.119,.35,'stone:#d0c8b7');

  // Paired entrance doors between broad display windows.
  band(2,-.39,4.37,.18,'#261e1f');
  for(const x of [.16,w-.16])b(x,2,.011,.32,4.37,.41,granite);
  band(4.178,.095,.081,.345,stone);
  band(3.624,.117,.995,.211,red);
  band(3.098,.085,.095,.261,'metal:#575351');
  const title={font:'Arial Black, Arial, sans-serif',weight:900};
  t('BURGER KING',m,3.635,.232,w-.98,.585,white,title);
  const posts=[.318,m-1.07,m,m+1.07,w-.318];
  for(let i=0;i<4;i++){
    const l=posts[i],h=posts[i+1],centre=(l+h)/2,door=i===1||i===2;
    const depth=door?-.156:.01;
    b(centre,1.51,depth,h-l,3,.061,door?'darkGlass':'glass:#243237');
    for(const y of [.076,2.422,2.991])b(centre,y,depth+.055,h-l,.086,.067,black);
    if(door){
      const x=m+(i===1?-.152:.152);
      r(x,.833,-.021,x,1.44,-.021,.018,trim);
      for(const y of [.868,1.392])r(x,y,-.11,x,y,-.02,.016,trim);
      for(let j=0;j<7;j++)b(l+.113+.134*j,1.195,depth+.035,.052,.052,.008,white);
    }else{
      b(centre,.159,.065,h-l,.327,.183,'metal:#393638');
      b(centre,.335,.112,h-l,.038,.161,trim);
    }
  }
  for(const x of posts)b(x,1.47,-.02,.084,3.152,.214,black);
  b(m,.013,-.074,2.186,.076,.524,granite);
  for(const x of [1.19,m,w-1.19])b(x,3.038,.08,.128,.024,.11,'#fff5db');

  // Outward-facing circular blade on the left and two suspended window notices.
  const cx=.176,cy=3.61,cz=.927;
  for(const y of [3.41,3.79])r(cx,y,.119,cx,y,.88,.034,black);
  r(cx-.085,cy,cz,cx+.085,cy,cz,.492,'#253d87');
  for(const s of [-1,1]){
    r(cx+s*.087,cy,cz,cx+s*.106,cy,cz,.429,white);
    for(const h of [-.276,.276])b(cx+s*.111,cy+h,cz,.012,.095,.442,'#efa630');
    for(const [word,y] of [['BURGER',cy+.086],['KING',cy-.083]])
      t(word,cx+s*.126,y,cz,.661,.152,red,{...title,yaw:s*Math.PI/2});
  }
  for(const [x,y,width,height] of [[1.22,2.211,1.38,.717],[w-1.04,2.16,.902,1.132]]){
    for(const d of [-1,1])r(x+d*width*.38,y+height/2,.076,x+d*width*.38,2.97,.076,.007,black);
    b(x,y,.074,width,height,.025,white);
  }
  t('NOW HIRING',1.22,2.297,.093,1.177,.18,red,title);
  t('FULL AND PART TIME',1.22,2.098,.093,1.088,.093,black);
  t('FREE',w-1.04,2.51,.093,.528,.124,red,title);
  t('WiFi',w-1.04,2.256,.093,.616,.208,black,title);
  for(const [word,y] of [['BURGER',1.996],['KING',1.859]])t(word,w-1.04,y,.093,.533,.112,red,title);
}
