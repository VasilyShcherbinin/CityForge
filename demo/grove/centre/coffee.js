// Coffee#1, 90 Above Bar Street. The Acuitus photograph shows the summer
// opening arrangement, with the two pavement seating areas clear of the door.
export default function build({w,box:b,rod:r,text:t,panel:p}) {
  const m=w/2, chalk='#eeebe4', frame='metal:#b8b7b1', teal='#122e2d';
  const coal='#1e2422', bone='#fff4d5', oak='wood:#855c3f';
  const strip=(y,z,h,d,c)=>b(m,y,z,w,h,d,c);
  strip(7.83,-.19,6.78,.29,chalk);
  for(const x of [.15,w-.15]) {
    b(x,7.83,-.019,.3,6.78,.24,'stone:#d9cfbd');
    b(x,2.18,-.035,.31,4.72,.25,'stone:#938f89');
    for(let i=1;i<7;i++)b(x,i*.65,.094,.302,.011,.008,'#706e6a');
  }
  // Narrow panels have low ventilators, the wider lights have high ones.
  for(const base of [5.21,8.52]) {
    const cuts=[.30,1.07,2.78,3.55,5.26,w-.30];
    for(let i=0;i<5;i++) {
      const x=(cuts[i]+cuts[i+1])*.5, span=cuts[i+1]-cuts[i];
      b(x,base+.98,.004,span,1.96,.068,i===2?'glass:#7d8e98':'glass');
      const h=i%2?1.56:.44;
      b(x,base+h,.074,span,.05,.083,frame);
      b(x,base+h-.04,.069,span-.04,.019,.082,'#696965');
      if(i===0||i===4){
        for(let j=0;j<6;j++)b(x-.24+j*.095,base+1.19,.042,.067,1.43,.006,'#a3a4a1');
      }
    }
    for(const x of cuts)b(x,base+.98,.073,.052,2,.088,frame);
    for(const y of [base,base+1.96])b(m,y,.066,w-.58,.054,.114,frame);
    b(m,base-.053,.093,w-.54,.046,.212,'metal:#898982');
  }
  strip(11.19,.023,.085,.29,'metal:#77716a');
  strip(4.61,.042,.121,.242,'stone:#ded6c7');

  // Three openings with paired, patterned transom lights and an open centre.
  b(m,1.68,-.72,w,3.93,.12,'#171613');
  b(m,.056,-.236,w-.6,.23,.95,'#574940');
  const jambs=[.31,2.15,4.16,w-.31];
  for(const x of jambs){
    b(x,1.52,-.24,.15,3.38,.66,teal);
    b(x,1.57,.112,.078,3.19,.054,'#254340');
  }
  for(const x of [2.24,4.07]){
    b(x,1.32,-.25,.048,2.42,.82,'darkGlass');
    for(const y of [.21,2.53])b(x,y,-.25,.096,.09,.82,teal);
    r(x,1.05,.137,x,1.4,.137,.019,'metal:#d4bd82');
  }
  for(let i=0;i<3;i++){
    const x=(jambs[i]+jambs[i+1])*.5, width=jambs[i+1]-jambs[i];
    for(const side of [-1,1]){
      const at=x+side*width/4;
      b(at,2.93,.06,width/2,.68,.056,'glass:#647071');
      t('C',at,2.942,.1,.449,.515,'#2d3935',{font:'Georgia'});
      t('#1',at+.08,2.962,.106,.239,.199,'#d0c7aa');
    }
    b(x,2.94,.129,.086,.7,.089,teal);
    if(i!==1){
      b(x,1.36,-.585,width-.17,2.31,.053,'darkGlass');
      r(x,2.57,-.301,x,2.26,-.301,.014,coal);
      b(x,2.246,-.301,.385,.081,.27,coal);
      b(x,2.19,-.301,.281,.034,.242,'#ffcd71');
      b(x,.91,-.31,width-.17,.078,.42,oak);
    }
  }
  b(m,2.581,.088,w-.61,.107,.17,teal);
  b(m,3.89,-.021,w-.57,1.335,.335,teal);
  for(const y of [3.279,4.49])b(m,y,.172,w-.55,.049,.113,'#1e3935');
  const serif={font:'Georgia, serif',weight:600};
  t('Coffee',m-.252,3.901,.157,1.531,.349,bone,serif);
  t('#',m+.654,3.991,.159,.2,.197,bone,serif);
  t('1',m+.904,3.902,.159,.224,.344,bone,serif);
  for(const x of [m-.69,m,m+.69]){
    r(x,4.489,.155,x,4.508,.457,.025,coal);
    r(x,4.53,.471,x,4.421,.414,.074,coal);
    r(x,4.426,.414,x,4.404,.405,.055,bone);
  }
  b(.16,3.367,.146,.175,.232,.108,chalk);

  // Powder-coated chairs with splayed legs and a rolled back.
  for(const [x,z] of [[1.08,1.05],[5.18,1.02]]){
    b(x,.866,z,.735,.044,.701,oak);
    r(x,.136,z,x,.851,z,.042,coal);
    b(x,.139,z,.46,.064,.46,coal);
    for(const side of [-1,1]){
      const c=side===1?'#c33c31':x<m?'#adbbb6':'#edc42b';
      const a=x+.62*side,back=a+side*.205;
      b(a,.564,z,.427,.044,.445,c);
      for(const s of [-1,1])for(const k of [-1,1])
        r(a+s*.237,.009,z+k*.228,a+s*.174,.553,z+k*.17,.018,c);
      for(let k=-2;k<=2;k++){
        const z1=z+k*.096;
        r(back,.57,z1,back+side*.055,1.003,z1,.015,c);
      }
      r(back+side*.055,1.006,z-.202,back+side*.055,1.006,z+.202,.024,c);
    }
  }
  // Folding pavement board beside the left cluster, outside the entrance.
  for(const side of [-1,1]){
    const x=1.97, z=2.02;
    for(const edge of [x-.262,x+.262])r(edge,0,z+side*.248,edge,1.104,z,.025,coal);
    p([[x-.25,.25,z+.191*side],[x+.25,.25,z+.191*side],
       [x+.25,1.074,z],[x-.25,1.074,z]],coal);
  }
  t('Coffee#1',1.97,.932,2.074,.4,.074,bone,serif);
  b(1.965,.64,2.151,.314,.291,.059,'#944931');
  t('☕',1.964,.655,2.185,.192,.194,bone,{font:'Segoe UI Symbol'});
}
