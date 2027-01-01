// 176 Above Bar, west front as photographed in 2023.
export default function build({w,box:b,panel,rod,text}){
  const m=w/2, chalk='stone:#e4dbca', stone='stone:#b6ac97';
  const oak='wood:#56413e', ink='#26232e', paper='#f4eff3';
  const band=(y,z,h,d,mat)=>b(m,y,z,w,h,d,mat);
  const pen={font:'"Segoe Print",cursive',weight:400};

  // The ageing render wraps two deep window slots. The middle pair
  // of lights is wider and has thin dark divisions beneath the lintel.
  band(4.32,-.21,9.05,.32,chalk);
  band(8.841,.039,.106,.31,stone);
  band(8.746,.043,.069,.228,chalk);
  for(const x of [.11,w-.11])b(x,6.52,.004,.17,4.36,.16,chalk);
  for(const [base,top] of [[4.26,5.47],[6.47,8.095]]){
    const y=(top+base)/2;
    b(m,y,-.018,w-.93,top-base,.06,'darkGlass:#383b43');
    for(let j=0;j<22;j++){
      const x=.545+j*(w-1.09)/21;
      b(x,y,.014,.036,top-base-.04,.003,j%3?'glass:#33373e':'darkGlass:#343638');
    }
    for(const x of [.49,.77,1.69,1.94,3.49,3.76,4.63,w-.495])
      b(x,y,.046,.044,top-base,.065,'metal:#aaa595');
    for(const h of [base,top])b(m,h,.056,w-.88,.068,.21,stone);
    for(const x of [.326,w-.326])b(x,y,.013,.268,top-base,.203,chalk);
    for(let i=0;i<39;i++){
      const x=.56+i*.113, h=.045+.159*Math.abs(Math.sin(i*22.73));
      b(x,base-h*.5-.034,-.038,.116,h,.034,['#bcab9c','#b6a598','#988878','#d5cabb'][i%4]);
    }
  }
  b(m,8.184,.042,w-.85,.096,.237,'#817771');
  b(m,8.27,.045,w-.76,.106,.235,chalk);
  b(w-.326,5.09,.119,.189,1.461,.033,'#695547');
  for(let i=0;i<9;i++)b(w-.326,4.45+i*.156,.141,.114,.125,.021,'#3c322d');

  // Fascia and fluted pilasters lined through to the Art House.
  band(.105,.018,.483,.218,stone);
  band(3.695,.044,.882,.198,ink);
  for(const y of [3.258,4.144,4.226])band(y,.146,.066,.204,chalk);
  for(let i=0;i<52;i++)b(.052+i*(w-.104)/51,4.15,.228,.063,.083,.098,chalk);
  for(const x of [.162,w-.162]){
    b(x,2.09,.06,.33,4.183,.24,chalk);
    b(x,.2,.084,.351,.52,.272,stone);
    for(const h of [3.253,3.336,4.069,4.16])b(x,h,.142,.403,.073,.267,chalk);
    for(let i=-2;i<=2;i++)b(x+i*.055,3.702,.182,.017,.567,.016,'#aea394');
  }
  text('Show off your true',2.397,3.796,.155,3.669,.365,paper,pen);
  for(const [i,c] of [...'Colours'].entries()){
    const colours=['#f7f5e8','#de5e65','#c9c8a9','#99ceaf','#9bbcd8','#e0e5ea','#faf5ee'];
    text(c,3.67+i*.173,3.51+.031*Math.sin(i*1.43),.157,.171,i===0?.297:.246,colours[i],pen);
  }

  // Three blocked display bays. Hand-built wing motifs vary by
  // scale and tilt, leaving the central black sign field uncovered.
  b(m,1.789,.05,w-.63,2.89,.183,paper);
  b(m,1.789,.15,1.554,2.89,.026,ink);
  for(const x of [.348,m-.782,m+.782,w-.348])b(x,1.79,.164,.058,2.909,.093,oak);
  for(const y of [.364,2.514,3.205])b(m,y,.162,w-.65,.067,.097,oak);
  const pigments=['#af7799','#d78958','#5c83a4','#afa163','#8c76b8','#baaebc','#789879'];
  function butterfly(x,y,size,angle,colour){
    const a=Math.cos(angle)*size, d=Math.sin(angle)*size;
    const point=(u,v,z)=>[x+u*a-v*d,y+u*d+v*a,z];
    for(const sign of [-1,1]){
      for(const [scale,z,c] of [[1,.17,'#594156'],[.91,.173,colour]]){
        const p=(u,v)=>point(u*sign*scale,v*scale,z);
        panel([p(0,0),p(.28,.38),p(.58,.49),p(.49,.118),p(.29,-.05)],c);
        panel([p(0,0),p(.385,-.07),p(.318,-.37),p(.146,-.429)],c);
      }
      rod(...point(0,0,.177),...point(.436*sign,.313,.177),size*.014,'#645260');
      rod(...point(0,.183,.177),...point(.093*sign,.375,.177),size*.012,ink);
    }
    rod(...point(0,-.245,.179),...point(0,.206,.179),size*.039,'#3c343a');
  }
  for(const side of [-1,1]){
    butterfly(m+side*.137,2.858,.422,.2*side,paper);
    butterfly(m+side*1.054,2.761,.357,.335*side,'#765591');
    butterfly(m+side*1.522,2.682,.205,-side*.06,'#b4a8c9');
    for(let i=0;i<17;i++){
      const y=.563+i*.112, x=1.76-.838*i/17-.229*Math.sin(i*2.42);
      butterfly(m+side*x,y,.104+.073*(i%3),.52*Math.sin(i*4.26),pigments[(i+side+2)%7]);
    }
    butterfly(m+side*1.875,side===-1?1.09:1.84,.429,.36*side,side===-1?'#dd764f':'#b78964');
    for(let i=0;i<4;i++)b(m+side*1.207,.48+i*.034,.17,.694,.012,.012,'#aca6a7');
  }
  // Simplified colour and silhouette of the pink mural on the right
  // half of the covered entrance. The inscriptions are illegible.
  for(const [x,y,r,colour] of [[3.032,1.079,.577,'#559c94'],[3.038,1.079,.511,'#ba5ca6']]){
    for(let i=0;i<24;i++){
      const dx=Math.cos(i*Math.PI/12),dy=Math.sin(i*Math.PI/12);
      const z=colour==='#559c94'?.172:.18;
      const step=(i+1)*Math.PI/12;
      panel([[x,y,z],[x+r*dx,y+r*dy,z],[x+r*Math.cos(step),y+r*Math.sin(step),z]],colour);
      if(z===.172)b(x+dx*(r+.026),y+dy*(r+.026),.176,.042,.042,.011,'#93cabd');
    }
  }
  for(const x of [2.842,3.133]){
    rod(x,1.193,.183,x,1.193,.192,.103,ink);
    rod(x+.019,1.218,.192,x+.019,1.218,.195,.039,'#dfbcce');
  }
  for(let i=0;i<8;i++)b(2.761+i*.081,.888+.008*(i-3.5)**2,.19,.059,.123,.017,paper);
  for(let i=0;i<5;i++)b(2.704,2.125-i*.077,.182,.723-(i%3)*.12,.018,.018,'#706b70');
}
