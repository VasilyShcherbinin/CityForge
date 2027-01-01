// 178 Above Bar Street, the summer 2023 Art House frontage.
export default function build({w,box:b,rod,panel,text}) {
  const m=w/2, pale='stone:#ebdfca', coal='#242129', rust='#d45124';
  const bone='#f8f2e7', gold='metal:#b99d68', timber='#543632';
  const pen={font:'"Segoe Print", cursive',weight:400};
  const type={font:'"Courier New",monospace'};
  const band=(y,z,h,d,colour)=>b(m,y,z,w,h,d,colour);
  // Recessed passage under the raised grille. Keep a dark backing and
  // return the door jambs and display windows into the passage.
  band(1.99,-.49,4.54,.12,'#25181a');
  b(m,.016,-.128,1.7,.08,.68,'#72514b');
  for(let i=-3;i<=3;i++)b(m+i*.216,.058,-.13,.009,.005,.66,'#b0907d');
  b(3.32,1,-.4,.46,2,.035,'#56272d');
  b(3.16,1.04,-.36,.038,.27,.04,gold);
  for(const side of [-1,1]){
    const x=m+side*.798;
    b(x,1.24,-.151,.068,2.56,.584,'darkGlass');
    b(x,1.23,.12,.062,2.48,.07,gold);
    b(m+side*.88,1.32,.147,.068,2.22,.066,rust);
    b(m+side*1.73,1.335,.057,1.688,2.25,.12,'darkGlass');
    b(m+side*1.73,.116,.039,1.694,.43,.268,'stone:#a19d91');
    b(m+side*1.73,.329,.14,1.72,.056,.153,rust);
    for(const x of [m+side*1.552,m+side*2.48]){
      b(x,1.41,.18,.065,2.16,.072,rust);
      for(const y of [.475,2.311])b(x,y,.18,.089,.048,.087,'#c45d37');
    }
    for(const x of [m+side*1.32,m+side*2.11]){
      rod(x,2.43,.141,x,2.21,.141,.009,coal);
      b(x,2.17,.142,.027,.058,.035,'#ffdc85');
    }
    // Fluted pilasters frame the painted sign band.
    const pier=m+side*(m-.185);
    b(pier,2.06,-.079,.375,4.37,.52,pale);
    b(pier,.136,.046,.389,.45,.331,'stone:#c3bda9');
    for(const y of [3.295,4.114,4.205])b(pier,y,.116,.433,.072,.263,pale);
    for(let k=-2;k<=2;k++)b(pier+k*.064,3.72,.181,.018,.543,.013,'#b4ad9e');
  }
  for(let i=0;i<6;i++)b(m,1.992+i*.079,.111,1.558,.009,.016,gold);
  for(let i=-6;i<=6;i++)b(m+i*.117,2.19,.104,.009,.444,.013,'metal');
  b(m,1.988,.142,1.6,.068,.058,gold);
  // Painted display, pantry crate, pale window panel and small turquoise lamp.
  b(1.434,.732,.136,.544,.71,.029,'#454841');
  for(let i=0;i<6;i++)b(1.434,.421+.12*i,.16,.54,.016,.017,coal);
  text('PANTRY',1.426,.835,.174,.388,.072,bone,type);
  b(.83,.551,.154,.032,.311,.025,'wood');
  panel([[.59,.65,.17],[1.066,.65,.17],[.948,.903,.17],[.682,.903,.17]],'#4d9f8c');
  b(4.181,.873,.139,.587,1.06,.041,bone);
  for(const x of [.834,4.97]){
    b(x,1.657,.149,.259,.389,.04,bone);
    for(let i=0;i<8;i++)b(x,1.527+i*.039,.175,.204,.011,.01,i===7?rust:'#69605a');
  }
  b(w-.18,1.601,.202,.253,.413,.041,'metal:#a8aaae');
  // Red butterfly panels, white lettering and multicolour drips.
  b(m,3.303,.074,w-.65,1.723,.172,coal);
  b(m,2.448,.165,w-.636,.047,.102,rust);
  for(const y of [3.265,4.142])band(y,.16,.055,.157,pale);
  for(const side of [-1,1]){
    const x=m+side*2.034, wing=side===-1?bone:coal;
    b(x,2.852,.168,.835,.735,.032,'#be4b43');
    for(const d of [-1,1]){
      const a=x+d*.303;
      panel([[x,2.85,.198],[a,3.098+d*.06,.198],[a+d*.035,2.895,.198],[x+d*.156,2.82,.198]],wing);
      panel([[x,2.853,.2],[a,2.817,.2],[x+d*.145,2.635,.2]],wing);
      b(x+d*.43,2.851,.184,.051,.772,.068,timber);
    }
    b(x,2.84,.211,.026,.231,.019,wing);
  }
  text('Performance Venue',m,3.05,.186,2.45,.19,bone,type);
  text('&',m,2.855,.187,.128,.138,bone,type);
  text('Social Centre',m,2.645,.188,1.796,.18,bone,type);
  for(let i=0;i<159;i++){
    const len=.171+.426*Math.abs(Math.sin(i*44.85)*Math.cos(i*2.29));
    b(.413+i*(w-.826)/158,4.106-len*.5,.166,.016,len,.009,
      ['#68a8c6','#8275a3','#7e477d','#7ea8ce'][i%4]);
  }
  text('The',m-1.292,3.695,.19,.862,.342,bone,pen);
  text('ART',m,3.722,.19,.868,.716,bone,pen);
  text('house',m+1.24,3.686,.19,1.091,.371,bone,pen);
  // Strip window, gathered side curtains and striped concertina canopy.
  band(4.232,.103,.112,.35,pale);
  for(let i=0;i<55;i++)b(.057+i*(w-.114)/54,4.156,.222,.064,.081,.095,pale);
  band(5.04,-.061,1.555,.19,'darkGlass');
  for(const side of [-1,1]){
    b(m+side*2.627,5.04,.028,.55,1.6,.242,pale);
    for(let j=0;j<14;j++)b(m+side*(1.657+j*.052),5,.069,.05,1.337,.04,j%2?'#642731':'#772936');
    rod(m+side*2.392,5.625,.158,m+side*1.846,5.387,.473,.019,'metal');
  }
  for(const x of [.515,1.776,2.353,3.472,4.061,w-.52])b(x,5.006,.104,.049,1.397,.069,'#aaa9a1');
  band(5.802,.083,.125,.36,'metal:#bdbbb3');
  const drop=x=>5.719-.344*Math.sin(Math.PI*x);
  for(let i=0;i<44;i++){
    const a=i/44,c=(i+1)/44, x=t=>.546+t*(w-1.092);
    panel([[x(a),5.731,.216],[x(c),5.731,.216],[x(c),drop(c),.477],[x(a),drop(a),.477]],i%2?'#d7d6d2':'#404763');
  }
  // Measured three-axis brick stage. Each sash has a coloured lower pane.
  band(7.237,-.099,2.826,.228,'brick:#a4604e');
  band(8.68,.016,.091,.287,'stone:#94877a');
  for(let i=0;i<3;i++){
    const x=[1.16,2.889,4.583][i], width=i===1?1.064:.791;
    b(x,7.012,.029,width,1.603,.044,'darkGlass');
    b(x,6.618,.059,width-.066,.649,.024,['#c8758e','#48b8aa','#cfca81'][i]);
    text(['ART','FOOD','MUSIC'][i],x,6.615,.084,width-.109,.523,coal,{weight:400});
    for(const side of [-1,1])b(x+side*width*.5,7.012,.087,.045,1.602,.083,timber);
    b(x,6.987,.087,width,.05,.07,timber);
    if(i===1)b(x,7.391,.09,.043,.781,.065,timber);
    b(x,6.182,.092,width+.195,.102,.235,pale);
    for(let k=-5;k<=5;k++)b(x+k*width*.105,7.97,.037,width*.097,.305,.048,k%2?'#9a4935':'#a95c43');
    if(i===1)b(x,7.978,.059,.158,.382,.061,pale);
  }
  // Pavement chalkboard and paired folding slats to the right of the entry.
  b(3.995,.334,.681,.411,.635,.046,'#232629');
  text('COME IN!',3.995,.496,.708,.338,.094,bone,pen);
  for(let i=0;i<5;i++)b(3.982,.174+i*.046,.708,.245-.025*(i%3),.01,.01,'#b6b5a6');
  for(const side of [-1,1]){
    const x=3.995+side*.218;
    rod(x,.655,.67,x,-.054,.36,.02,coal);
    rod(x,.655,.67,x,-.054,.688,.021,coal);
    for(const u of [5.42,5.73])rod(u,.57,.65,u,-.05,.65+side*.347,.018,'#67584b');
    for(let i=0;i<5;i++)b(5.575,.552-i*.115,.65+side*(.022+i*.063),.384,.049,.044,'#8f8375');
  }
  // Buff pedestrian approach and the slim square-headed lamp beside No.176.
  const steel='metal:#858681', lamp=w+.30;
  rod(lamp,-.13,3.03,lamp,2.45,3.03,.091,steel);
  rod(lamp,2.45,3.03,lamp,8.51,3.03,.054,steel);
  for(const y of [1.91,2.42,8.28])rod(lamp,y,3.03,lamp,y+.038,3.03,.096,'metal');
  b(lamp,8.52,3.08,.53,.061,.67,'metal');
  b(lamp,8.48,3.08,.49,.018,.536,'#ece8d8');
  b(lamp,2.139,3.13,.296,.404,.028,'#e3e2db');
  for(const [y,c] of [[2.24,'#733f6d'],[2.152,'#efbc43']])b(lamp,y,3.15,.285,.077,.014,c);
  for(let i=0;i<5;i++)for(let j=0;j<3;j++){
    b(1.83+.402*i,.018,1.79+.404*j,.395,.046,.397,'#c9ae86');
  }
}
