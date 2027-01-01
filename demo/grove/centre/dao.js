// 107 Above Bar. The closed shop in the Newton Scott letting photograph.
export default function build({w,box:b,rod:r,panel:p,text:t}){
  const m=w/2, navy='#171d26', cream='stone:#e8e5d9', steel='metal:#989991';
  const band=(y,z,h,d,c)=>b(m,y,z,w,h,d,c);
  band(5.12,-.28,10.69,.24,'#23252a');

  // The first-floor blinds are down. The upper glazing is darker and reflects
  // the overhanging canopy. Both tiers have three lights and steel guardrails.
  const pitch=(w-.17)/3;
  for(const base of [3.94,7.12]){
    const high=base>5;
    for(let i=0;i<3;i++){
      const x=.085+(i+.5)*pitch;
      b(x,base+1.371,-.098,pitch-.07,2.74,.064,high?'glass:#434742':'glass:#a7a698');
      for(const s of [-1,1])b(x+s*(pitch/2-.088),base+1.37,-.033,.026,2.74,.053,'#a9a799');
      if(!high){
        b(x,base+2.659,-.046,pitch-.14,.106,.064,'#bbb9ad');
        b(x,base+.095,-.023,pitch-.14,.029,.036,'#797c76');
      }
    }
    for(let i=0;i<4;i++)b(.085+i*pitch,base+1.37,.021,.17,2.76,.328,cream);
    band(base-.245,.106,.29,.56,navy);
    band(base-.058,.088,.103,.584,cream);
    band(base+2.738,.035,.184,.44,cream);
    band(base+2.622,.153,.05,.097,'#bdb6aa');
    for(const y of [.054,1.076])r(.012,base+y,.381,w-.012,base+y,.381,.022,steel);
    for(let j=0;j<=52;j++){
      const x=.034+(w-.068)*j/52;
      r(x,base+.052,.381,x,base+1.08,.381,j%13===0?.018:.009,steel);
      if(j%13===0)r(x,base+1.074,.381,x,base+1.074,.122,.014,steel);
    }
  }
  band(10.147,.024,.55,.39,cream);
  band(10.431,.107,.074,.48,'metal:#636663');

  // A continuous dark shutter and inset lettering survive the strip-out.
  band(1.076,-.063,2.426,.144,'metal:#22252b');
  for(let j=0;j<48;j++)b(m,.084+j*.046,.011,w-.464,.008,.014,'#191c22');
  band(.059,.009,.102,.242,'#353436');
  for(const x of [.138,w-.138]){
    b(x,1.746,.026,.276,3.741,.343,navy);
    b(x,.186,.094,.305,.57,.31,'#202328');
    b(x,2.267,.19,.266,.081,.103,'#272832');
    b(x,3.397,.215,.303,.142,.103,'#302f31');
  }
  band(2.892,.026,1.267,.276,navy);
  b(m,2.832,.161,w-.596,.703,.037,'#111821');
  for(const y of [2.392,3.274])band(y,.187,.061,.107,'#20222a');
  t('Bella Italia',m,2.84,.207,2.03,.407,'#dbd3bd',{font:'Georgia, serif',weight:400});
  // Unreadable smaller type either side is represented only in relief.
  for(const x of [.946,w-.946])for(let j=0;j<18;j++){
    b(x+(j-8.5)*.047,2.812,.19,.017+.005*(j%3),.034+.01*(j%4),.009,'#7e8176');
  }
  b(.266,3.356,.264,.208,.148,.048,'#c5b390');
  b(.266,3.362,.292,.15,.058,.015,'#463933');

  // Folded estate agent board projects out from the first guardrail.
  const x=1.642, y=3.956;
  for(const s of [-1,1]){
    const at=(u,v)=>[x+s*.4*u,y+v-.11*u,.702-.303*u];
    for(const [lo,hi,c] of [[.11,.437,'#19243b'],[.438,1.2,'#eeeae1']])
      p([at(0,lo),at(1,lo),at(1,hi),at(0,hi)],c);
    for(const v of [.211,.327,.665,.812])r(...at(.102,v),...at(.907,v),.01,
      v<.4?'#c1c3c0':'#829098');
  }
  r(x,y+.104,.703,x,y+1.2,.703,.014,steel);
}
