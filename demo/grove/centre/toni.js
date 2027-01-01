// 134 Above Bar, August 2023. The pier grid continues over the sports bar.
export default function build({w,box:b,rod:r,text:t,panel:p}){
  const stone='stone:#e6e1d6',black='#24242c',ivory='#f4eedf',edge='metal:#69696c';
  const band=(y,z,h,d,c)=>b(w/2,y,z,w,h,d,c);
  band(8.1,-.29,9.83,.23,stone);
  band(12.97,.006,.086,.35,'metal:#777371');
  b(w-.408,8.566,.013,.816,8.82,.47,stone);
  for(let i=0;i<6;i++)b(w-.408,5.56+i*1.34,.251,.81,.017,.01,'#b7b3a7');
  const cols=[0,1.45,2.90,4.31];
  for(const x of cols.slice(1))b(x,8.36,.03,.158,7.85,.44,stone);
  for(let i=0;i<3;i++){
    const x=(cols[i]+cols[i+1])/2,span=cols[i+1]-cols[i]-.1;
    b(x,8.36,-.083,span,7.84,.07,'darkGlass:#2e2f39');
    // The openings carry a pale linked pattern across the dark spandrels.
    for(const y of [4.55,6.15,8.32,9.93,11.86]){
      b(x,y,.012,span,.082,.14,edge);
      b(x,y-.05,.022,span,.039,.14,'#48464a');
    }
    for(const base of [4.62,8.40,11.90]){
      const rows=base>11?1:4;
      for(let k=0;k<rows;k++){
        for(let j=0;j<3;j++){
          const cx=x+(j-1)*.391, cy=base+.131+k*.321+((j+k+i)%2)*.076;
          if((i+k+j*2)%5===0)continue;
          for(let a=0;a<5;a++){
            const pt=angle=>[cx+.169*Math.cos(angle),cy+.115*Math.sin(angle),.012];
            const a0=Math.PI*(1+a/5);
            r(...pt(a0),...pt(a0+Math.PI/5),.022,ivory);
          }
          b(cx+.15,cy+.058,.013,.051,.097,.041,'#d6d49c');
        }
      }
    }
    b(x,10.89,-.022,span,1.83,.025,'glass:#767575');
    const poster=['#ac3737','#243655','#a82a43'][i];
    b(x,7.24,.033,span-.082,2.08,.039,poster);
    for(const y of [6.24,8.24])b(x,y,.06,span-.12,.026,.014,ivory);
    if(i===2)for(const offset of [-.355,.355])b(x+offset,7.24,.063,.197,2,.014,ivory);
    if(i===1){
      t('TABLE TENNIS',x,7.73,.07,.925,.106,ivory);
      b(x,7.082,.072,.835,.472,.03,'#326ca2');
      b(x,7.082,.09,.012,.466,.019,ivory);
    }
    if(!i)for(let n=0;n<3;n++)b(x,6.694+n*.093,.07,.8-n*.042,.031,.015,'#efb06d');
    if(i<2)for(let n=0;n<3;n++)b(x,6.408+n*.075,.071,.62+n*.057,.02,.021,ivory);
  }
  // Cream frame, inset louvres and banner with light letters.
  band(3.777,.017,1.59,.448,stone);
  b(2.14,3.777,.245,4.244,.98,.082,'#37373c');
  for(let i=0;i<4;i++)b(.294+.428*i,3.777,.292,.39,.875,.029,'metal:#888781');
  for(let j=0;j<15;j++)b(.89,3.379+j*.056,.319,1.693,.021,.032,edge);
  b(2.848,3.784,.327,2.615,1.049,.051,'#585662');
  t('TONI&GUY',2.833,3.815,.358,1.979,.342,ivory);
  t('SOUTHAMPTON',3.176,3.542,.358,1.148,.071,ivory);
  b(4.626,3.995,.282,.163,.21,.125,'#dad4c7');

  // Glazed entry, two matching illuminated poster boxes and a dark soffit.
  band(1.39,-.391,3.326,.106,black);
  band(2.894,-.025,.179,.48,black);
  band(.054,-.097,.202,.537,'#414144');
  const panes=[.22,1.65,2.45,3.24,w-.48];
  for(let j=0;j<4;j++){
    const x=(panes[j]+panes[j+1])/2;
    b(x,1.444,-.134,panes[j+1]-panes[j],2.697,.056,'darkGlass');
    b(x,2.537,-.033,panes[j+1]-panes[j],.459,.038,'glass:#384340');
  }
  for(const x of panes)b(x,1.42,.014,.065,2.845,.122,edge);
  for(const x of [.117,w-.246])b(x,1.42,.014,x<1?.224:.483,3.021,.206,black);
  b(2.438,2.282,.011,4.482,.054,.174,edge);
  for(const x of [.918,3.928]){
    b(x,1.269,-.038,.867,1.72,.087,ivory);
    b(x,1.269,.009,.718,1.532,.016,'#191e23');
    b(x,1.246,.025,.532,1.281,.014,'#292a33');
  }
  for(const x of [2.352,2.548])r(x,.885,.089,x,1.403,.089,.017,'metal');
  // Outdoor pub tables continued in front of the salon in the fitting image.
  const timber='wood:#a57444';
  for(const x of [.314,4.332]){
    const z=1.24;
    b(x,.348,z,.703,.609,.604,'wood:#633f2e');
    for(const dx of [-.258,-.126,0,.126,.258])b(x+dx,.351,z+.314,.108,.607,.023,'wood:#81583e');
    b(x,.649,z,.756,.073,.679,timber);
    for(let j=0;j<26;j++){
      const a=j*2.4,dx=.383*Math.sin(a),dz=.352*Math.cos(a);
      p([[x,.629,z],[x+dx-.042,.986,z+dz],[x+dx*1.22,1.082+.143*Math.sin(j),z+dz*1.24],
        [x+dx+.04,.987,z+dz]],j%2?'#586d31':'#718644');
    }
  }
  for(const x of [.747,3.762]){
    for(const dx of [-.525,.525]){
      b(x+dx,.495,2.263,.292,.067,1.127,timber);
      for(const dz of [-.377,.377])b(x+dx,.25,2.263+dz,.091,.525,.122,timber);
    }
    for(const dx of [-.233,-.078,.078,.233])b(x+dx,.81,2.263,.145,.067,1.21,timber);
    for(const dz of [-.384,.384])for(const dx of [-.249,.249]){
      b(x+dx,.401,2.263+dz,.102,.811,.114,timber);
      b(x,.342,2.263+dz,1.122,.154,.064,timber);
    }
  }
}
