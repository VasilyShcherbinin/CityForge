// 202 Above Bar, west elevation. Fit to the unfolded front between the
// chamfer and the striped party pier. All dimensions are in metres.
export default function build(f) {
  const w = f.w, mid = w / 2;
  const cream = '#e7e4d9', burgundy = '#902531', black = '#222127', ochre = '#bc5836';
  const b = (...args) => f.box(...args);
  const label = (...args) => f.text(...args);
  const quad = (x1,x2,y1,y2,z1,z2,c) =>
    f.panel([[x1,y1,z1],[x2,y1,z1],[x2,y2,z2],[x1,y2,z2]],c);

  // A brick parapet with a small coping, three keyed heads per floor
  // and a deeper moulded surround to the centre sash only.
  b(mid,6.79,-.087,w,5.86,.22,'brick:#82513e');

  for (const [y,h,z,d,c] of [[3.93,.17,.095,.32,'#998d7c'],[3.79,.12,.06,.28,'#645a51'],
                              [3.68,.10,.08,.33,'#4a4039']]) b(mid,y,z,w,h,d,c);
  for(const upper of [false,true]) {
    const sill=upper?7.00:4.10, h=upper?1.48:1.78, y=sill+h/2;
    for(const i of [-1,0,1]) {
      const x=mid+i*1.73, trimmed=!upper && i===0;
      if(trimmed) {
        b(x,y,.067,1.34,h+.14,.14,'#d0c9b9');
        b(x,sill+h+.18,.084,1.34,.27,.21,cream);
        b(x,sill+h+.32,.157,1.6,.083,.38,'#686663');
        b(x,sill+h+.42,.1,1.29,.13,.16,cream);
      } else {
        const head=sill+h+.045;
        for(let j=0;j<12;j++) {
          const dx=j-6;
          f.panel([[x+dx*.081,head,.056],[x+(dx+.97)*.081,head,.056],
            [x+(dx+.97)*.098,head+.29,.056],[x+dx*.098,head+.29,.056]],
            [ochre,'#a8492e','#c76640','#b04b2f'][j%4]);
        }
        b(x,head+.167,.092,.125,.365,.12,cream);
      }
      b(x,sill-.055,.11,1.25,.12,.29,'#c8c2b8');
      const depth=trimmed?.15:.045;
      b(x,y,depth,.995,h+.058,.035,'#52483e');
      b(x,y,depth+.02,.92,h,.023,'glass');
      for(let j=-2;j<=2;j++) b(x+.218*j,y,depth+.058,Math.abs(j)===2?.082:.02,h,.061,cream);
      // The upper floor has a shorter, two-row top light.
      const rows=upper?5:6;
      for(let j=0;j<=rows;j++)
        b(x,sill+h*j/rows,depth+.068,.94,j===0||j===rows||j===3?.068:.021,.049,cream);
    }
    for(const x of [mid-.87,mid+.87]) {
      b(x,sill+h*.76,.04,.207,.148,.04,ochre);
      for(let i=-2;i<=2;i++) b(x+.035*i,sill+h*.76,.063,.014,.10,.01,'#64301f');
    }
  }
  // The faded name board in the Visit Southampton photo is laterally
  // centred above the projecting window head.
  b(mid,6.655,.095,1.55,.48,.09,'#d6d4ca');
  label('Above Bar',mid,6.695,.147,1.17,.176,'#a4a3a0');

  // Two distinct entrances, the right one to the upper rooms.
  b(mid,1.49,-.124,w,3,.09,'#1f1c1e');
  for(const [x,span] of [[2.2,1.3],[5.7,1.75]]) {
    b(x,.028,.061,span,.065,.39,'#6c625c');
    b(x,1.16,-.05,span*.74,2.25,.042,'darkGlass');
    b(x+.31,1.13,.007,.033,.4,.045,'metal');
    for(const s of [-1,1]) b(x+s*span*.48,1.14,.02,.055,2.28,.15,'#595051');
  }
  b(6.67,1.14,.027,.24,2.3,.18,cream);
  for(let j=0;j<8;j++) b(6.57+.027*j,1.14,.135,.012,2.24,.04,'#c6bfb3');
  b(w-.115,1.47,.06,.23,2.94,.25,burgundy);
  label('202',w-.115,1.7,.19,.178,.088,cream);
  b(5.715,2.602,.052,1.85,.635,.14,'#dbd2bd');
  label('GNOSIS',5.71,2.59,.128,1.34,.214,'#b7784b');
  const stock=['#41527a','#28222d','#9e3d4a','#28656c','#be8c43','#b5adab','#453959','#772735'];
  for(const [x,span] of [[.72,1.40],[3.715,1.40]]) {
    b(x,1.678,.023,span,2.486,.047,'darkGlass');
    for(let i=0;i<11;i++) {
      const len=.42+.17*Math.sin(i*1.9);
      b(x-.54+i*.107,1.31-len*.5,.078,.09,len,.09,stock[(i*3)%8]);
    }
    b(x,1.33,.082,1.19,.022,.072,'metal');
    b(x,2.595,.147,span,.58,.024,'glass');
    for(const s of [-1,1]) {
      b(x+s*span*.5,1.726,.159,.089,2.39,.11,cream);
      const a=x+s*span*.5, p=a-s*.03;
      f.panel([[a,.025,.176],[a,.537,.176],[x,.28,.176]],cream);
      f.panel([[p,.074,.18],[p,.489,.18],[x,.28,.18]],black);
      const recess=a+((x<1&&s===1)||(x>1&&s===-1)?s*.31:0);
      if(a!==recess) {
        f.panel([[a,.05,.15],[recess,.05,-.065],[recess,2.28,-.065],[a,2.28,.15]],'darkGlass');
        b(recess,1.15,-.03,.065,2.30,.08,cream);
      }
    }
    b(x,2.261,.169,span,.058,.086,cream);
    b(x,.265,.082,span,.53,.17,black);
    b(x,.545,.153,span+.08,.044,.11,cream);
    b(x,.273,.18,.128,.12,.029,'#aba198');
  }
  b(2.216,2.62,.025,1.57,.63,.13,'darkGlass');
  b(2.216,2.27,.085,1.57,.063,.13,cream);
  for(const x of [4.51,4.72]) b(x,1.46,.115,.107,2.92,.165,cream);

  // Chamfer returns towards the park, following the first segment of
  // the OSM side wall. Slight offset carries the trim over the reveal.
  for(const [lo,hi,c] of [[0,.52,cream],[.52,.59,black],[.59,2.24,'darkGlass'],
    [2.24,2.29,cream],[2.29,2.84,'glass'],[2.84,2.94,black],[2.94,3.63,burgundy],
    [3.63,3.85,'#5a4b41'],[3.85,4.015,'#93887b']]) {
    f.panel([[-.035,lo,.19],[-1.045,lo,-1.62],[-1.045,hi,-1.62],[-.035,hi,.19]],c);
  }
  // The park-side chamfer is solid brick above the cornice. The pale
  // rectangular plaque is too oblique to transcribe in the front reference.
  f.panel([[-.035,4.015,.19],[-1.045,4.015,-1.62],[-1.045,10.145,-1.62],[-.035,10.145,.19]],'brick:#814633');
  f.panel([[-.19,7.24,-.07],[-.91,7.24,-1.36],[-.91,7.55,-1.36],[-.19,7.55,-.07]],'#cdc9bf');
  b(mid,9.91,-.08,w,.48,.22,'brick:#82513e');
  b(mid,10.15,.025,w+.04,.088,.25,'#57504b');
  f.rod(-1.045,0,-1.62,-1.045,3.64,-1.62,.077,burgundy);
  const side={yaw:-Math.atan2(1.81,1.01),font:'Georgia',italic:true};
  label('Vintage',-.472,3.442,-.533,1.04,.215,cream,side);
  label('Shop',-.465,3.159,-.52,.8,.225,cream,side);
  label('VINYL',-.566,.261,-.701,1.73,.447,black,{yaw:side.yaw});

  b(mid,3.291,.08,w,.699,.209,burgundy);
  const serif={font:'Georgia',weight:'bold'};
  for(const [word,x,sign] of [['BEATNIK',2.46,1],['EMPORIUM',5.159,-1]]) {
    const step=2.36/word.length;
    for(let i=0;i<word.length;i++) {
      const p=(i+.5)/word.length-.5;
      const y=3.30+sign*(.118-.525*p*p);
      label(word[i],x+step*(i+.5-word.length/2),y,.206,step,.302,'#f7e3bc',serif);
    }
  }
  label('02380 633428',5.19,3.469,.21,1.12,.105,'#f3d4a0',serif);
  b(.68,3.296,.194,.656,.557,.029,'#477a98');
  label('✦',.68,3.296,.214,.41,.404,black);
  b(.057,2.505,.252,.285,.282,.035,black);
  ['SLOWLY','PLEASE','PEOPLE','EXITING'].forEach((s,i)=>label(s,.057,2.589-i*.06,.276,.237,.054,cream));

  // Two retractable striped canvas sections, each with its own roller,
  // articulated supports and a scalloped edge.
  for(const [left,right] of [[.01,3.055],[3.085,w-.11]]) {
    for(const x of [left+.07,right-.07])
      f.rod(x,2.36,.159,x,2.574,1.176,.019,'metal');
    f.rod(left,2.592,1.17,right,2.592,1.17,.036,cream);
    const n=Math.round((right-left)/.301), pitch=(right-left)/n;
    for(let i=0;i<n;i++) {
      const a=left+i*pitch;
      for(let j=0;j<4;j++) {
        const x=a+j*pitch/4, end=x+pitch/4;
        const cloth=['#b97170','#be595e','#dfc8b3','#f0e3cf'][j];
        quad(x,end,2.61,2.951,1.169,.14,cloth);
        const edge=k=>2.42-.046*Math.sin(k*Math.PI/4);
        f.panel([[x,2.578,1.172],[end,2.578,1.172],[end,edge(j+1),1.196],
          [x,edge(j),1.196]],cloth);
      }
    }
  }

  // Movable clothes rail kept within the right-hand display width.
  for(const x of [3.14,4.32]) {
    b(x,.097,.737,.04,.052,.607,black);
    for(const z of [.482,.99]) b(x,.048,z,.057,.084,.058,black);
    b(x,.658,.737,.033,1.14,.034,black);
  }
  f.rod(3.12,1.23,.737,4.34,1.23,.737,.022,'metal');
  for(let i=0;i<19;i++) {
    const x=3.18+.061*i, y=.18+.14*Math.cos(1.28*i), z=.776+.047*Math.sin(i);
    f.rod(x,1.227,.737,x,1.12,z,.008,'metal');
    b(x,(1.165+y)/2,z,.051,1.165-y,.38+.054*Math.sin(i),stock[(i*5)%8]);
  }
}
