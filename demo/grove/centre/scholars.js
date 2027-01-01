// 166 Above Bar Street. JThomas 2022 street view with joinery from CAMRA 2017.
export default function build({w, box:b, rod:r, text:t, panel:p}) {
  const black='#1c2026', ink='#12151a', brass='metal:#bd9957', white='#ecebdc';
  const concrete='stone:#b9b8ae', steel='metal:#999c95', oak='wood:#996337';
  const band=(y,z,h,d,c)=>b(w/2,y,z,w,h,d,c);
  const line=(a,d,radius,c)=>r(...a,...d,radius,c);
  // Six two-light bays, with a solid service pier on the north side.
  const left=1.97, pitch=(w-left-.39)/6;
  band(9.27,-.135,8.35,.26,'#575e59');
  b(left/2,9.26,.096,left,8.37,.33,concrete);
  band(13.07,.097,.76,.34,concrete);
  band(13.44,.126,.06,.39,'#807f78');
  for(let i=0;i<=6;i++){
    const x=left+i*pitch;
    b(x,9.16,.21,i===6?.59:.254,8.54,.39,concrete);
    if(i===6)break;
    for(let j=0;j<3;j++){
      const y=5.15+j*2.85, xc=x+pitch/2;
      if(j>0){
        b(xc,y-.535,.091,pitch-.2,1.15,.143,'stone:#779281');
        b(xc,y-1.097,.164,pitch-.17,.055,.12,'#506559');
      }
      for(const side of [-1,1]){
        const xx=xc+side*(pitch-.26)*.25;
        b(xx,y+.876,.061,(pitch-.26)/2,1.72,.08,
          (i+j+(side===1?1:0))%5===0?'glass:#617077':'glass:#4c5b67');
        b(xx,y+1.615,.125,(pitch-.28)/2,.166,.04,'darkGlass');
        b(xx,y+.15,.13,(pitch-.28)/2,.246,.03,'glass:#3d4e58');
        b(xx,y+.949,.144,.021,1.24,.032,'#828988');
        b(xx,y+1.613,.144,.027,.18,.047,steel);
      }
      for(const z of [0,.281,1.505,1.744])
        b(xc,y+z,.163,pitch-.21,.055,.079,steel);
      for(const off of [-1,0,1])
        b(xc+off*(pitch-.339)*.5,y+.876,.174,.062,1.737,.075,steel);
    }
  }
  for(const y of [6.4,9.27]){
    b(.86,y,.28,.43,.54,.05,'#484949');
    for(let i=0;i<8;i++) b(.86,y-.218+i*.062,.316,.42,.019,.026,'#808078');
  }
  // The shop fascia is below the projecting, weathered concrete apron.
  band(4.72,.258,1.196,.575,'stone:#cbc9c0');
  band(4.167,.515,.045,.142,'#676663');
  band(1.427,-.061,3.445,.277,ink);
  band(3.608,.315,1.052,.547,black);
  for(const y of [3.081,4.133])band(y,.577,.055,.114,ink);
  for(const y of [3.244,3.958])b(w/2,y,.592,w-.86,.016,.022,'#55575a');
  t('SCHOLARS ARMS',w/2,3.594,.613,7.41,.636,white,{weight:500,font:'Arial'});
  b(w/2,4.216,.677,7.928,.067,.177,black);
  for(const x of [6.82,9.23,11.55,13.84])b(x,4.215,.584,.066,.079,.247,black);

  // Dark fielded stall risers, transoms and narrow framing under twin awnings.
  const centre=w/2;
  for(const side of [-1,1]){
    const x=centre+side*6.013;
    for(let i=-3;i<=3;i++){
      const xx=x+i*1.188;
      b(xx,1.555,.139,1.123,2.02,.096,'darkGlass:#223138');
      b(xx,2.26,.204,1.129,.056,.078,black);
      b(xx,2.717,.164,1.127,.293,.151,ink);
      b(xx,.159,.159,1.148,.707,.169,black);
      for(const dy of [0,.387])b(xx,.055+dy,.254,.951,.017,.024,brass);
      for(const s of [-1,1]){
        b(xx+s*.469,.246,.254,.016,.399,.021,brass);
        b(xx+s*.587,1.334,.232,.077,3.061,.136,ink);
      }
    }
    for(const dx of [-4.246,0,4.246]){
      b(x+dx,1.391,.225,.194,3.254,.263,black);
      b(x+dx,.158,.255,.241,.603,.287,ink);
    }
    b(x,2.98,.195,8.296,.319,.456,ink);
    const a=x-side*1.543;
    p([[a-2.57,2.954,.41],[a+2.57,2.954,.41],[a+2.57,2.461,1.644],[a-2.57,2.461,1.644]],'#242831');
    b(a,2.414,1.64,5.151,.139,.08,'#171a21');
    for(const s of [-1,1])r(a+s*2.511,2.358,.262,a+s*2.511,2.47,1.634,.023,ink);
    const dx=centre+side*.458;
    b(dx,1.071,.129,.901,2.204,.195,oak);
    b(dx,1.487,.231,.726,1.177,.057,'darkGlass');
    b(dx,.49,.239,.646,.582,.053,'#80552f');
    r(dx-side*.319,.886,.29,dx-side*.319,1.324,.29,.023,brass);
    const menu=centre+side*1.353;
    b(menu,1.54,.192,.449,.765,.137,brass);
    b(menu,1.54,.27,.397,.692,.022,white);
    for(let i=0;i<9;i++)b(menu,1.276+i*.061,.286,.322,.012,.009,'#605b59');
  }
  b(centre,2.63,.183,3.318,.846,.243,black);
  b(centre,2.439,.303,1.92,.364,.046,brass);
  b(centre,2.439,.332,1.866,.325,.04,ink);
  t('LIVE SPORT',w-2.43,1.312,.224,.92,.274,white);
  for(const x of [.23,8.99,11.776,w-.24]){
    r(x,2.922,.261,x,2.922,.839,.025,black);
    b(x,2.739,.786,.225,.324,.217,'#ffd88b');
    b(x,2.932,.786,.339,.079,.32,ink);
    b(x,2.559,.786,.24,.048,.25,ink);
    for(const s of [-1,1])r(x+s*.112,2.551,.893,x+s*.147,2.911,.912,.018,black);
    r(x,2.943,.786,x,3.041,.786,.032,brass);
  }
  // Perpendicular brewery board. Represent the book with two gilt leaves.
  const blade=w-.942;
  b(blade,5.58,1.245,.069,.074,1.472,ink);
  for(const z of [.865,1.756])r(blade,5.559,z,blade,5.01,z,.018,ink);
  b(blade,4.534,1.302,.087,1.167,1.014,ink);
  b(blade,5.706,1.296,.082,.215,1.066,'#204037');
  for(const side of [-1,1]){
    const opts={yaw:side*Math.PI/2};
    t('GREENE KING',blade+side*.054,5.716,1.304,.922,.108,white,opts);
    t('SCHOLARS ARMS',blade+side*.054,4.095,1.304,.932,.104,white,opts);
    for(const s of [-1,1]){
      const x=blade+side*.054,z=1.31+s*.365;
      p([[x,4.38,1.31],[x,4.528,z],[x,4.93,z],[x,4.791,1.31]],'#d6a664');
    }
  }

  // Pavement tables and folding chairs to either side of the entrance.
  for(const x of [1.47,3.46,5.47,7.34,12.66,15.28]){
    const base=.053-.012*x,z=1.607;
    b(x,base+.762,z,.746,.049,.678,oak);
    r(x,base-.066,z,x,base+.746,z,.054,ink);
    for(const s of [-1,1]){
      r(x,base+.21,z,x+s*.399,base-.037,z,.022,black);
      const xx=x+s*.604;
      for(const d of [-1,1]){
        const zz=z+d*.193;
        r(xx-s*.197,base-.088,zz,xx+s*.262,base+.86,zz,.016,ink);
        r(xx+s*.24,base-.088,zz,xx-s*.18,base+.448,zz,.015,ink);
      }
      for(const h of [.66,.792])b(xx+s*.215,base+h,z,.036,.102,.402,oak);
      b(xx,base+.452,z,.429,.033,.415,oak);
    }
  }
  // Grey lamp column and observed yellow / white restriction plate.
  const x=13.384,z=4.775;
  line([x,-.294,z],[x,7.002,z],.113,steel);
  line([x,6.95,z],[x,9.616,z],.079,steel);
  b(x,9.624,z+.305,.444,.084,.745,'#52565a');
  b(x,9.581,z+.411,.391,.041,.475,white);
  b(x,3.381,z+.125,.656,.621,.041,white);
  b(x,3.53,z+.153,.624,.281,.02,'#deb335');
  b(x-.219,3.543,z+.175,.151,.155,.025,'#334080');
  for(let i=0;i<3;i++)b(x,3.128+i*.071,z+.149,.49,.017,.02,black);
}
