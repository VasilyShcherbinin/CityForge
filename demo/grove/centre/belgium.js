// 184 Above Bar Street, left gable of Tudor Buildings. The upper bays, beam
// courses and doorway split are measured as fractions of the 2023 frontage.
export default function build({w, box:b, panel:p, rod:r, text:t}) {
  const mid=w/2, oak='#2c2424', trim='#201e23', chalk='#eee8d9';
  const joinery='#353638', brass='metal:#dcc189', lead='#9b9e99';
  const strip=(y,h,z,d,c)=>b(mid,y,z,w,h,d,c);
  const beam=(x,y,endX,endY,z,width,c)=>{
    const length=Math.hypot(endX-x,endY-y);
    const dx=(y-endY)*width/(2*length), dy=(endX-x)*width/(2*length);
    p([[x+dx,y+dy,z],[x-dx,y-dy,z],[endX-dx,endY-dy,z],[endX+dx,endY+dy,z]],c);
  };

  // White panels behind two canted windows and a studded gable.
  strip(6.22,4.70,-.095,.20,chalk);
  for(const x of [.10,.57,1.09,1.6,2.12,2.63,3.14,w-.10])
    b(x,6.20,.045,.109,4.69,.119,oak);
  for(const y of [4.89,5.66,6.53,7.53,8.43])strip(y,.122,.055,.14,oak);
  const apex=11.06;
  p([[0,8.52,.02],[w,8.52,.02],[mid,apex,.02]],chalk);
  for(let i=-5;i<=5;i++){
    const h=(apex-8.52)*(1-Math.abs(i*.3)/mid);
    b(mid+i*.3,8.52+h/2,.064,.066,h,.085,oak);
  }
  for(const side of [0,w]){
    beam(side,8.40,mid,apex+.075,.20,.195,trim);
    p([[side,8.40,.145],[mid,apex+.075,.145],[mid,apex+.075,-2.36],[side,8.40,-2.36]],'#554641');
    for(let i=1;i<21;i++){
      const k=i/21;
      r(side+(mid-side)*k,8.4+2.735*k,.15,side+(mid-side)*k,8.4+2.735*k,-2.36,.013,'#443936');
    }
    r(side,8.4,.186,side,8.4,.247,.147,oak);
  }
  p([[0,8.4,-2.36],[mid,apex,-2.36],[w,8.4,-2.36]],'#524136');
  for(const y of [4.01,5.72,6.59,8.34]){
    b(mid,y,.205,2.59,.137,.48,oak);
    b(mid,y+.066,.22,2.67,.045,.51,trim);
  }
  for(const x of [mid-.78,mid-.26,mid+.26,mid+.78])
    b(x,6.17,.197,.505,.842,.382,chalk);
  for(let i=-2;i<=2;i++)b(mid+.52*i,6.18,.398,.108,.83,.091,oak);

  // Each oriel has three front lights, two angled returns and fanlights.
  const nodes=[[.57,.08],[mid-.78,.423],[mid-.26,.423],[mid+.26,.423],[mid+.78,.423],[w-.57,.08]];
  for(const [low,high] of [[4.08,5.65],[6.66,8.28]]){
    for(const [x,z] of nodes)b(x,(low+high)/2,z,.096,high-low,.113,oak);
    for(let i=0;i<5;i++){
      const [x,z]=nodes[i],[xx,zz]=nodes[i+1];
      const pt=(a,y,d=0)=>[x+(xx-x)*a,y,z+(zz-z)*a+d];
      p([pt(0,low),pt(1,low),pt(1,high),pt(0,high)],i%2?'glass':'darkGlass');
      r(...pt(0,high-.585,.03),...pt(1,high-.585,.03),.047,oak);
      for(const [base,top] of [[low+.025,high-.61],[high-.55,high-.023]]){
        for(const a of [.34,.66])r(...pt(a,base+.09,.018),...pt(a,top-.09,.018),.008,lead);
        for(const sign of [1,-1]){
          const y=sign===1?base:top;
          for(const a of [.18,.50,.82]){
            for(const k of [-.16,.16])r(...pt(a,y,.018),...pt(a+k,y+sign*.092,.018),.008,lead);
          }
        }
      }
    }
  }
  // Dentils, shaped stops and rose at the right-hand edge of the cornice.
  strip(3.345,1.17,.055,.215,joinery);
  for(const [y,h,z,d] of [[3.96,.10,.13,.45],[3.83,.15,.17,.25],[3.62,.05,.155,.19],[3.2,.045,.16,.08]])
    strip(y,h,z,d,trim);
  for(let i=0;i<25;i++)b(.27+.133*i,3.71,.23,.075,.124,.164,trim);
  for(const x of [.127,w-.127]){
    b(x,3.65,.182,.228,.79,.29,joinery);
    b(x,3.919,.265,.264,.37,.285,trim);
    b(x,4.135,.264,.297,.063,.32,joinery);
  }
  for(let i=0;i<6;i++){
    const x=w-.127+.057*Math.cos(i*Math.PI/3),y=3.86+.057*Math.sin(i*Math.PI/3);
    r(x,y,.41,x,y,.437,.042,'#ac413a');
  }
  r(w-.127,3.86,.412,w-.127,3.86,.459,.042,'#bb5149');

  // Four folding panels, inset entry at the right and two terra-cotta risers.
  strip(1.38,2.98,-.461,.09,trim);
  b(1.178,1.325,.015,2.356,2.68,.212,joinery);
  b(2.33,1.412,-.132,.099,2.52,.64,joinery);
  b(w-.109,1.35,-.109,.218,2.77,.692,joinery);
  for(let i=0;i<5;i++)b(w-.191+i*.039,1.54,.249,.012,1.81,.02,trim);
  for(let i=0;i<14;i++)b(.119+.155*i,.055,.152,.15,.27,.146,'#ae6951');
  b(2.934,.074,-.126,1.243,.228,.588,'#a2644e');
  b(2.934,.017,.282,1.243,.154,.274,'#b67655');
  const names=['Gin Bar','Brasserie','Belgian','Beer Cellar','Welcome','Welkom'];
  for(let i=0;i<6;i++){
    const door=i>=4,x=door?2.67+(i-4)*.56:.492+i*.526,z=door?-.279:.169;
    b(x,1.413,z-.058,door?.557:.521,2.434,.107,joinery);
    b(x,.515,z,.392,.324,.026,trim);
    b(x,.515,z+.018,.343,.272,.025,joinery);
    b(x,1.486,z,.391,1.423,.025,'darkGlass');
    b(x,1.018,z+.018,.389,.465,.012,'#929d9a');
    t(names[i],x,1.315,z+.029,.31,.063,chalk,{font:'Georgia'});
    b(x,2.442,z,.445,.256,.025,'darkGlass');
    for(const s of [-1,1]){
      r(x+s*.208,2.34,z+.023,x,2.54,z+.023,.007,lead);
      r(x+s*.208,2.54,z+.023,x,2.34,z+.023,.007,lead);
    }
    if(door){
      const a=x+(i===4?.225:-.225);
      b(a,1.224,z+.026,.068,.354,.047,brass);
      r(a,1.096,z+.078,a,1.365,z+.078,.019,brass);
    }
  }
  strip(2.74,.25,.073,.404,joinery);
  b(mid,2.947,.20,w-.399,.409,.091,'#414044');
  for(const y of [2.75,3.147])b(mid,y,.252,w-.378,.032,.039,trim);
  const type={font:'Impact, Arial Narrow, sans-serif',weight:500};
  t('BELGIUM',1.536,2.95,.254,.715,.252,chalk,type);
  t('&',1.966,2.95,.254,.129,.252,'#287db3',type);
  t('BLUES',2.294,2.95,.254,.529,.252,chalk,type);
  for(const [x,y,s,span] of [[.626,3.017,'Belgian Brasserie',.69],[.626,2.889,'& Craft Beer Cellar',.71],
    [3.154,3.017,'184',.15],[3.154,2.889,'Above Bar Street',.633]])
    t(s,x,y,.254,span,.098,chalk,{font:'Georgia'});
  r(.153,2.617,.278,w-.153,2.617,.278,.055,trim);
  b(.12,2.995,.256,.181,.197,.094,chalk);
  b(.12,2.876,.256,.146,.056,.094,'#324983');
  for(const x of [.582,1.932,3.282]){
    r(x,3.267,.155,x,3.364,.493,.012,brass);
    r(x,3.364,.493,x,3.144,.543,.013,brass);
    for(let j=0;j<5;j++)r(x,3.153-.022*j,.543,x,3.128-.022*j,.543,.041+.017*j,brass);
  }
  // Pavement A-board, clear of the tiled entrance.
  b(1.755,.534,.91,.58,.952,.045,'#252426');
  for(const x of [1.45,2.06]){
    b(x,.474,.91,.041,1.108,.044,trim);
    r(x,1,.91,x,-.055,.48,.022,trim);
  }
  for(const [y,s,h] of [[.895,'BELGIUM & BLUES',.091],[.734,'Gin Bar',.09],[.575,'BEER CELLAR',.112],[.36,'CRAFT BEERS',.057],[.227,'FOOD SERVED DAILY',.057]])
    t(s,1.755,y,.941,.475,h,chalk,type);
}
