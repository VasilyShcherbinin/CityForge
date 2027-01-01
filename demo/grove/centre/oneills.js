// O'Neill's, 130–132 Above Bar Street. Pete Horn's 2019 frontage.
export default function build({w,box:b,rod:r,panel:p,text:t}){
  const m=w/2, black='#191b21', cream='stone:#d8d1c2', light='#f6f2e6';
  const blue='metal:#287288', grey='metal:#9a9ea0', charcoal='#292932';
  const script={font:'"Brush Script MT", "Segoe Script", cursive',italic:true};
  const band=(y,z,h,d,c)=>b(m,y,z,w,h,d,c);

  // The staggered roofline is distinct from the two full office floors.
  band(9.31,-.21,8.93,.35,cream);
  for(const x of [.04,w-.04])b(x,6.8,-1.175,.096,13.99,2.38,cream);
  band(13.75,-1.07,.14,2.59,'#a09d93');
  band(15.17,-2.26,2.83,.24,'#a9b3ac');
  for(let x=.075;x<w;x+=.105)b(x,15.17,-2.125,.033,2.8,.031,'#c8c7ba');
  for(let i=0;i<7;i++){
    const x=m+(i-3)*1.57;
    b(x,14.05,-2.09,1.5,.5,.05,'glass:#627570');
  }
  band(16.57,-2.17,.117,.42,'#62615d');
  for(const x of [.51,w-.51])b(x,9.22,.044,1.02,8.89,.188,cream);
  const pitch=(w-2.04)/3;
  for(let j=0;j<3;j++){
    const a=1.02+j*pitch;
    b(a+pitch/2,8.91,.008,pitch,8.05,.083,'#4595b6');
    if(j)b(a,8.94,.129,.208,8.15,.199,cream);
    for(const y of [5.66,9.61]){
      const h=2.49;
      for(let i=0;i<3;i++){
        const x=a+(i+.5)*pitch/3;
        const c=i===1?'darkGlass:#283544':'glass:#324552';
        b(x,y+h/2,.062,pitch/3-.065,h,.047,c);
        b(x,y+(i===1?.57:1.95),.136,pitch/3-.067,.055,.085,blue);
        if(i!==1)b(x,y+1.916,.178,pitch/3-.071,.028,.112,blue);
      }
      for(let i=0;i<=3;i++){
        const x=a+i*pitch/3;
        b(x,y+h/2,.118,.068,h,.083,blue);
      }
      for(const dy of [0,h])b(a+pitch/2,y+dy,.111,pitch,.069,.13,blue);
    }
  }
  band(4.14,.054,1.78,.438,charcoal);
  band(5.046,.127,.051,.34,'metal');
  band(3.262,.192,.124,.31,black);
  for(const [y,z,c] of [[4.14,.297,black],[4.18,.343,light]])
    t("O’Neill’s",m,y,z,3.18,1.06,c,script);
  t('PURVEYORS OF WHISKEY,',2.98,4.31,.282,2.968,.23,light);
  t('STOUT & CRAFT ALES',2.98,3.97,.282,2.946,.23,light);
  t('SOUTHAMPTON',w-3.31,4.163,.283,2.46,.26,light);
  const x=w-.677;
  b(x,4.18,.451,.082,.507,.427,black);
  r(x-.086,4.18,.919,x+.086,4.18,.919,.531,black);
  for(const s of [-1,1]){
    t("O’Neill’s",x+.093*s,4.197,.919,.86,.284,light,{...script,yaw:s*Math.PI/2});
    for(let i=0;i<30;i++){
      const pt=j=>[x+.088*s,4.18+.473*Math.sin(j*Math.PI/15),.919+.473*Math.cos(j*Math.PI/15)];
      r(...pt(i),...pt(i+1),.008,light);
    }
  }

  // Paired black shopfronts, with a tiled central recessed entrance.
  band(1.57,-.79,3.56,.112,'#131212');
  b(m,1.56,-.654,2.397,3.19,.11,'darkGlass');
  b(m,.033,-.284,2.51,.08,1.429,'#60463b');
  b(m,1.5,-.571,.085,3,.113,black);
  for(const s of [-1,1]){
    const at=d=>m+s*d;
    const u=at(1.353);
    b(u,1.54,-.25,.414,3.46,.976,'#eceae5');
    for(let j=0;j<31;j++)b(u,j*.104,.24,.413,.006,.018,'#b7b5b0');
    for(const y of [.37,.595])b(u,y,.244,.418,.118,.024,'#999c9c');
    b(at(.135),1.16,-.506,.038,.547,.056,grey);
    r(u,2.68,.163,u,2.68,.589,.046,grey);
    r(u,2.68,.589,u,2.485,.589,.046,grey);
    r(u,2.524,.589,u,2.414,.589,.159,grey);
    r(u,2.432,.589,u,2.395,.589,.218,grey);
    r(u,2.402,.589,u,2.372,.589,.177,'#f1c290');
    for(const d of [5.17,6.886]){
      b(at(d),1.56,-.025,d>6?.746:.328,3.47,.383,'brick:#b0795a');
      b(at(d),.284,.011,d>6?.746:.33,.758,.39,black);
    }
    for(const [d,span,count] of [[3.28,3.42,3],[5.92,1.17,1]]){
      const a=at(d);
      b(a,1.506,.001,span,3.438,.222,black);
      b(a,2.93,.13,span-.09,.433,.047,'glass:#3b4a46');
      for(let i=0;i<count;i++){
        const q=a+span*((i+.5)/count-.5);
        b(q,1.827,.129,span/count-.177,1.526,.039,'darkGlass');
        b(q,.559,.125,span/count-.18,.784,.061,'#292729');
        b(q,.559,.161,span/count-.253,.707,.025,'#1d1e20');
      }
    }
    const l=at(4.08)-2.766,h=l+5.532;
    p([[l,3.239,.28],[h,3.239,.28],[h,2.951,1.66],[l,2.951,1.66]],black);
    b(at(4.08),2.835,1.652,h-l,.236,.044,black);
    r(l,2.955,1.671,h,2.955,1.671,.051,light);
    for(const a of [l+.069,h-.069])r(a,3.094,.228,a,2.94,1.608,.028,light);
    t("O’Neill’s",l+.55,2.827,1.68,.787,.162,light,script);

    // Two mesh terrace bays, metal seats and square timber tabletops.
    for(const offset of [3.35,5.17,6.99]){
      const a=at(offset);
      r(a,-.12,2.65,a,1.143,2.65,.029,black);
      r(a,-.038,2.65,a,.071,2.65,.154,black);
      if(offset>6)continue;
      const q=a+s*1.82;
      for(const y of [.17,1.069])r(a,y,2.65,q,y,2.65,.024,black);
      for(let i=0;i<27;i++)r(a,.187+i*.033,2.65,q,.187+i*.033,2.65,.012,'#353538');
      t("O’Neill’s",(a+q)/2,.644,2.674,1.018,.325,'#ceccbd',script);
      const xc=(a+q)/2;
      b(xc,.791,1.565,.71,.066,.697,'wood:#985831');
      r(xc,-.113,1.565,xc,.76,1.565,.047,black);
      for(const dir of [-1,1]){
        const pos=xc+dir*.642;
        const c=dir>0?'#deb033':offset>4?grey:black;
        b(pos,.465,1.57,.403,.048,.402,c);
        for(const k of [-1,1]){
          for(const side of [-1,1])r(pos+k*.219,-.07,1.57+side*.239,pos+k*.139,.464,1.57+side*.159,.016,c);
          r(pos+dir*.157,.466,1.57+k*.181,pos+dir*.204,.88,1.57+k*.181,.021,c);
        }
        b(pos+dir*.20,.839,1.57,.05,.147,.399,c);
      }
    }
  }
  // Square lantern and small parking restriction plate visible in 2023.
  r(m,-.286,4.248,m,3.71,4.248,.110,grey);
  r(m,3.70,4.248,m,11.24,4.248,.077,grey);
  b(m,11.26,4.36,.646,.083,.523,'metal');
  b(m,2.45,4.383,.461,.78,.055,light);
  b(m,2.598,4.421,.461,.474,.036,'#dfad37');
  for(let i=0;i<3;i++)b(m,2.122+i*.087,4.421,.356,.014,.023,black);
}
