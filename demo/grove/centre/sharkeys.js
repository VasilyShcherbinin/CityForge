// 136 Above Bar Street. Carry the salon's pattern and slab levels across the party line.
export default function build({w,box:b,rod:r,text:t,panel:p}){
  const stone='stone:#e6e1d6',black='#24242c',ivory='#f4eedf',edge='metal:#69696c';
  const band=(y,z,h,d,c)=>b(w/2,y,z,w,h,d,c);
  band(8.1,-.29,9.83,.23,stone);
  band(12.97,.006,.086,.35,'metal:#777371');
  b(.192,8.56,.011,.384,8.8,.47,stone);
  const cols=[.38,1.691,3.00,w];
  for(const x of cols)b(x,8.36,.03,.158,7.85,.44,stone);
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
          const cx=x+(j-1)*.352, cy=base+.131+k*.321+((j+k+i)%2)*.076;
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
    // Three banners align with the adjoining salon. Recreate major fields and lettering.
    b(x,7.24,.033,span-.082,2.08,.039,[ivory,'#91334a','#249eab'][i]);
    const ink=i?ivory:'#345268';
    for(const y of [6.24,8.24])b(x,y,.06,span-.12,.026,.014,ink);
    t(['STUDENT MONDAYS','UCL TUESDAYS','PITCHER SPECIAL'][i],x,7.73,.073,.897,.098,ink);
    for(let j=0;j<3;j++){
      b(x,7.54-.064*j,.07,.77-.035*j,.018,.018,ink);
      b(x+(j-1)*.257,6.76,.071,.218,.49,.025,
        [['#46819d','#814766','#52873b'],['#475c9e','#f1d04a','#364681'],['#facb50','#f5ca53','#ffb955']][i][j]);
    }
  }

  // Granite jambs, single leaf at left and paired entrance below a ventilation grille.
  const join='metal:#535763',dark='#1b1b2a',blue='#2044ac',aqua='#5fe5f5';
  band(1.35,-.285,3.54,.222,dark);
  band(.01,.038,.139,.461,edge);
  band(3.738,.04,1.678,.449,stone);
  for(const x of [.091,w-.091])b(x,1.431,.025,.182,3.012,.35,'stone:#454247');
  t('136',.091,2.453,.201,.14,.082,ivory);
  b(.091,1.503,.232,.177,.355,.148,black);
  b(.091,1.633,.309,.139,.02,.011,edge);
  const grid=[.185,.871,1.751,2.69,3.405,w-.185];
  for(let i=0;i<5;i++){
    const x=(grid[i]+grid[i+1])/2,s=grid[i+1]-grid[i];
    b(x,1.071,-.052,s,2.155,.062,'darkGlass:#292939');
    if(i<3)b(x,2.526,-.052,s,.818,.062,'glass');
    if(i===1||i===2)continue;
    b(x,1.812,.024,.298,.054,.026,aqua);
    t('SHARKEY’S',x,1.816,.043,.255,.041,ivory);
    if(i!==3)for(let j=0;j<7;j++)b(x,1.541-.043*j,.026,.3-j*.008,.014,.012,ivory);
  }
  for(const x of grid)b(x,1.48,.008,.055,2.94,.135,join);
  band(2.152,.046,.066,.088,join);
  for(const x of [.782,3.352,3.462])b(x,1.021,.112,.065,.193,.053,ivory);
  for(let i=0;i<16;i++)b(3.42,2.203+i*.047,.056,1.405,.031,.09,join);

  // Cobalt fascia and projecting blade with a curved cyan fin and oval name.
  band(3.749,.322,1.54,.165,ivory);
  b(w/2,3.749,.417,w-.066,1.468,.022,blue);
  const arc=(x,y,z,rx,ry,ink)=>{
    const point=i=>[x+rx*Math.cos(i*Math.PI/15),y+ry*Math.sin(i*Math.PI/15),z];
    for(let i=0;i<30;i++)r(...point(i),...point(i+1),.018,ink);
  };
  arc(w/2,3.743,.461,.418,.639,aqua);
  b(w/2,3.743,.475,1.462,.256,.055,'#141e64');
  arc(w/2,3.743,.508,.887,.164,aqua);
  t('SHARKEY’S',w/2,3.744,.526,1.257,.159,ivory);
  b(.585,4.993,.63,.129,.121,1.14,join);
  r(.49,4.968,.969,.679,4.968,.969,.432,blue);
  for(const s of [-1,1]){
    b(.585+s*.092,4.956,.969,.081,.255,1.026,'#111f5e');
    t('SHARKEY’S',.585+s*.137,4.956,.969,.869,.142,aqua,{yaw:s*Math.PI/2});
  }
  // Dark timber planters in front of the fixed glazing and turquoise picnic tables.
  const wood='wood:#66402f',sea='wood:#469fa9';
  for(const x of [1.168,2.139]){
    b(x,.251,.676,.911,.554,.47,wood);
    for(let j=0;j<5;j++)b(x,.062+j*.111,.921,.932,.094,.053,'wood:#855439');
    for(let j=0;j<22;j++){
      const z=.676+.201*Math.cos(j*2.4),u=x+.495*Math.sin(j*2.4);
      p([[x,.461,.676],[u-.055,.862,z],[u,1+.216*Math.sin(j),z],[u+.055,.862,z]],j%2?'#526f36':'#809656');
    }
  }
  for(const x of [.711,2.064]){
    for(const dz of [-.565,.565])b(x,.43,2.211+dz,1.26,.061,.271,sea);
    for(let j=-2;j<=2;j++)b(x,.786,2.211+j*.13,1.271,.069,.122,sea);
    for(const dx of [-.432,.432]){
      b(x+dx,.34,2.211,.101,.133,1.356,wood);
      for(const sign of [-1,1])r(x+dx,-.091,2.211+sign*.521,x+dx,.755,2.211-sign*.251,.061,wood);
    }
  }
}
