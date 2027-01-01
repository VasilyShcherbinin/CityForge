// Mango, Tudor Buildings. See the west elevation study for dates and sources.
const oak='#242024',black='#19191e',white='#efebdf',lead='#858789';
const serif={font:'Georgia, serif',weight:400};
function shell({w,box,rod},height){
  box(w/2,1.98,-.39,w,4.12,.16,black);
  box(w/2,(height+3.82)/2,-.09,w,height-3.82,.2,white);
  for(const [y,h,z,d] of [[3.39,.52,.07,.25],[3.68,.1,.13,.31],[3.84,.13,.18,.42],
    [3.96,.05,.18,.45],[5.92,.13,.07,.23],[6.62,.12,.04,.17],[8.46,.18,.05,.15]])
    box(w/2,y,z,w,h,d,oak);
  for(let x=.055;x<w;x+=.125)box(x,3.74,.315,.049,.114,.113,black);
  for(const x of [.07,w-.07]){
    box(x,6.20,.053,.136,4.52,.16,oak);
    box(x,1.93,.068,.134,3.87,.23,oak);
    for(const dx of [-.039,0,.039])box(x+dx,1.9,.187,.016,3.38,.027,black);
  }
  rod(.08,8.51,.21,w,8.51,.21,.056,black);
}
function lights({box,rod,panel},nodes,bottom,top,fanlight){
  for(const [x,z] of nodes)box(x,(bottom+top)/2,z,.071,top-bottom+.12,.098,oak);
  for(let i=1;i<nodes.length;i++){
    const [x,z]=nodes[i-1], [u,v]=nodes[i];
    const pt=(k,y,d=0)=>[x+k*(u-x),y,z+k*(v-z)+d];
    panel([pt(0,bottom),pt(1,bottom),pt(1,top),pt(0,top)],'darkGlass');
    for(const y of [bottom,top,...(fanlight?[top-.51]:[])])
      rod(...pt(0,y,.04),...pt(1,y,.04),.039,oak);
    for(const k of [.31,.69])rod(...pt(k,bottom,.012),...pt(k,top,.012),.007,lead);
    for(const h of [.31,.74,1.19]){
      if(bottom+h+.1>=top)continue;
      for(const [a,b] of [[0,.31],[.31,.69],[.69,1]]){
        const y=bottom+h;
        for(const s of [-1,1]){
          rod(...pt(a,y,.014),...pt((a+b)/2,y+s*.087,.014),.006,lead);
          rod(...pt((a+b)/2,y+s*.087,.014),...pt(b,y,.014),.006,lead);
        }
      }
    }
  }
}
export function inset(f){
  const {w,box:b,text:t,rod:r,panel:p}=f;
  shell(f,10.34);
  tiles(f,w);
  for(const x of [w*.35,w*.7])b(x,6.23,.04,.089,4.41,.12,oak);
  r(.12,6.75,.132,w-.15,8.33,.132,.064,oak);
  b(w/2,1.45,-.26,w-.24,2.76,.04,'darkGlass');
  b(w/2,.04,0,w-.15,.12,.63,'stone');
  for(const x of [.16,w-.16])b(x,1.43,-.102,.096,2.79,.47,oak);
  b(w/2,1.41,-.194,.053,2.57,.11,black);
  b(w/2,3.07,.16,w-.2,.62,.18,white);
  t('Above Bar',w/2,3.22,.255,w*.54,.145,'#273c59',serif);
  t('COLLEGE',w/2,3.075,.255,w*.39,.073,'#294471');
  t('Main Reception',w/2,2.924,.255,w*.74,.125,black,serif);
  b(w*.65,1.51,-.21,.46,.62,.08,white);
}

// Front tile courses above the central lights. The retained mass extends to
// the frontage line, so the visible rake is shallower than the real roof.
function tiles({rod:r,panel:p},width){
  const at=(x,t)=>[x,8.49+t*1.91,.475-.397*t];
  for(let i=0;i<20;i++){
    const t=i/20, end=(i+1)/20;
    p([at(0,t),at(width,t),at(width,end),at(0,end)],i%2?'#605147':'#594838');
    r(...at(0,t),...at(width,t),.014,'#41342c');
  }
  for(const x of [0,width])p([at(x,0),at(x,1),[x,10.4,-.09],[x,8.49,-.09]],'#4c3c30');
}

export default function build(f){
  const {w,box:b,rod:r,panel:p,text:t}=f;
  shell(f,8.48);
  // Central flat lights and the small polygonal oriel above the painted name.
  for(const x of [2.27,2.76,3.13])b(x,6.22,.04,.1,4.56,.14,oak);
  lights(f,Array.from({length:5},(_,i)=>[.05+i*.505,.14]),4.04,5.82,true);
  lights(f,[[.06,.15],[.52,.44],[1.05,.55],[1.58,.44],[2.06,.15]],6.76,7.97,false);
  lights(f,Array.from({length:5},(_,i)=>[.05+i*.505,.09]),8.01,8.36,false);
  b(1.06,6.69,.29,2.14,.106,.62,oak);
  b(1.06,8,.27,2.17,.106,.66,oak);
  b(1.06,6.265,.103,2.16,.688,.16,'#38252b');
  for(const [line,y] of [['TUDOR',6.418],['BUILDINGS',6.124]])
    t(line,1.06,y,.198,line==='TUDOR'?1.17:1.9,.218,white,serif);
  for(const x of [.226,1.89]){
    b(x,6.45,.2,.22,.21,.034,'#24534a');
    b(x,6.45,.227,.082,.115,.025,'#963934');
  }
  r(2.16,8.36,.12,3,6.88,.12,.061,oak);
  // Right cross-gable and pitched apron. Retain the inherited roof behind.
  const m=5.124,peak=11.05;
  p([[3,8.36,.1],[w,8.36,.1],[m,peak,.1]],white);
  for(let i=-6;i<=6;i++){
    const h=2.61*(1-Math.abs(i)/7);
    b(m+i*.29,8.37+h/2,.14,.064,h,.1,oak);
  }
  for(const edge of [3,w]){
    p([[edge,8.4,.39],[m,peak,.39],[m,peak,-2.25],[edge,8.4,-2.25]],'#574338');
    r(edge,8.4,.39,m,peak,.39,.107,oak);
    for(let j=0;j<22;j++){
      const a=j/22;
      r(edge+(m-edge)*a,8.4+2.65*a,.39,edge+(m-edge)*a,8.4+2.65*a,-2.25,.012,'#302923');
    }
  }
  p([[3,8.4,-2.25],[w,8.4,-2.25],[m,peak,-2.25]],'#544841');
  tiles(f,3);
  const nodes=[[3.52,.11],[4.14,.502],[4.79,.502],[5.44,.502],[6.09,.502],[6.71,.11]];
  for(const [bottom,top] of [[4.04,5.81],[6.67,8.34]]){
    lights(f,nodes,bottom,top,true);
    for(const y of [bottom-.058,top+.063])b(m,y,.236,3.32,.111,.65,oak);
  }
  b(m,6.234,.2,3.08,.734,.45,white);
  for(const x of [3.58,4.14,4.79,5.44,6.09,6.66])b(x,6.234,.44,.095,.754,.1,oak);

  // Four frosted folding leaves, left display and recessed entrance between.
  b(1.436,1.416,-.243,2.81,2.74,.12,'darkGlass');
  b(.55,1.407,.063,1.06,2.6,.19,'glass');
  b(.53,1.12,.18,.49,.706,.029,'#857052');
  t('Mango',.53,1.204,.199,.441,.101,white,{font:'Segoe Script, cursive'});
  b(1.99,.018,-.006,1.88,.065,.59,'stone');
  for(const x of [1.078,2.801])b(x,1.431,-.059,.104,2.86,.48,black);
  b(2.42,1.294,-.139,.041,.401,.055,'metal');
  for(let j=0;j<4;j++){
    const x=2.91+(j+.5)*1.059;
    b(x,1.446,.074,1.04,2.55,.09,'darkGlass');
    b(x,.56,.129,.96,.698,.025,'#92918c');
    b(x-.53,1.44,.143,.101,2.69,.161,oak);
    r(x,1.65,.127,x,1.65,.146,.209,'#999995');
    t('M',x,1.65,.154,.332,.158,oak,{italic:true});
  }
  b(5.036,.17,.153,4.31,.222,.201,oak);
  b(5.036,.046,.162,4.31,.116,.298,'stone');
  const script={font:'"Segoe Script", cursive',italic:true,weight:700};
  for(const [a,c,caption] of [[.032,2.815,'180–182 ABOVE BAR STREET'],[2.94,w-.111,'023 8033 6540   mangothai.co.uk']]){
    const mid=(a+c)/2;
    b(mid,3.084,.214,c-a,.65,.119,'#f9f5ea');
    r(a,3.469,.329,c,3.469,.329,.047,oak);
    p([[a,2.77,.27],[c,2.77,.27],[c,2.293,1.53],[a,2.293,1.53]],'#83b843');
    b(mid,2.231,1.533,c-a,.169,.052,'#c7c6b7');
    t(caption,a<1?a+.825:c-.921,2.235,1.562,1.454,.062,oak,{weight:400});
    for(const x of [a+.04,c-.04])r(x,2.58,.162,x,2.28,1.493,.021,'metal');
  }
  t('Thai Tapas Bar & Restaurant',1.651,3.09,.279,2.03,.132,oak,{weight:400});
  t('Mango',4.912,3.083,.279,1.742,.436,oak,script);
  for(const [x,c,ink] of [[.352,black,white],[6.804,'#c4a141',white]]){
    r(x,3.083,.28,x,3.083,.298,.291,c);
    t('M',x,3.08,.306,.431,.22,ink,script);
  }
  for(const x of [.075,2.89,w-.1]){
    b(x,3.87,.268,.21,.386,.44,oak);
    r(x,3.833,.488,x,3.833,.53,.106,'#972b30');
  }
  r(2.9,3.61,.268,2.9,3.61,1.066,.029,black);
  r(2.83,3.306,.815,2.967,3.306,.815,.294,white);
  r(2.82,3.306,.815,2.973,3.306,.815,.26,black);
  t('M',2.801,3.31,.815,.42,.243,white,{...script,yaw:-Math.PI/2});

  // Pedestrian zone terminal sign on lamp column, tables and palm planter.
  const z=2.185, x=1.05;
  r(x,-.1,z,x,3.795,z,.046,'metal');
  r(x,-.1,z,x,.665,z,.087,black);
  b(x,3.785,z,.977,.08,.22,'#5c605e');
  b(x,3.744,z,.917,.032,.212,'#ebe8df');
  b(x,2.668,z,.056,1.023,.686,black);
  b(x-.033,2.668,z,.024,.984,.642,white);
  const yaw=-Math.PI/2;
  r(x-.049,2.887,z,x-.058,2.887,z,.192,'#d8d8d3');
  for(let j=0;j<5;j++)r(x-.063,2.692+j*.016,z-.193,x-.063,3.031+j*.016,z+.193,.007,black);
  for(const [word,y,width] of [['Pedestrian',2.577,.556],['Zone',2.44,.29],['ENDS',2.285,.443]])
    t(word,x-.06,y,z,width,.113,black,{yaw});
  for(const tx of [.494,3.68,5.814]){
    b(tx,.756,.911,.705,.058,.622,'#8d4927');
    r(tx,-.043,.911,tx,.754,.911,.031,'metal');
    for(const s of [-1,1])r(tx,.058,.911,tx+.272*s,.012,.911,.026,'metal');
    r(tx,.021,.655,tx,.021,1.163,.021,'metal');
  }
  b(w-.398,.254,.734,.544,.53,.522,'#282729');
  b(w-.398,.518,.734,.596,.066,.574,'#503630');
  for(let i=0;i<19;i++){
    const a=i*2.4,dx=Math.cos(a)*.458,dz=Math.sin(a)*.429;
    const y=1.378+.213*Math.sin(i*3.34);
    r(w-.398,.535,.734,w-.398+dx*.6,y-.207,.734+dz*.6,.014,'#5d642f');
    p([[w-.398+dx*.6,y-.215,.734+dz*.6],[w-.398+dx-dz*.152,y,.734+dz+dx*.152],
      [w-.398+dx*1.176,y+.09,.734+dz*1.176],[w-.398+dx+dz*.152,y,.734+dz-dx*.152]],
      i%2?'#4b6d38':'#6c8534');
  }
}
