// Crew, 196 Above Bar. West elevation in the later trading-period photograph.
export default function build({w, box, text, panel, rod}) {
  const cream='#efe5c8', white='#ebe9df', ink='#282428', trim='#a03e3c';
  const axis=w*.587, render='stone:#e2dbc6', slate='#404248';
  const serif={weight:400,font:'Georgia, serif'};
  const band=(y,z,h,d,c)=>box(w/2,y,z,w,h,d,c);

  // Preserve the survey roof and stack. Return the black slate apron up to
  // the retained roof edge behind it. The exposed slates taper towards the ridge.
  band(6.22,-.18,5.28,.36,render);
  const edge=t=>[7.81+t*1.065,.461-t*.49];
  for(let i=0;i<10;i++){
    const [y,z]=edge(i/10),[ty,tz]=edge((i+1)/10);
    panel([[0,y,z],[w,y,z],[w,ty,tz],[0,ty,tz]],i%2?slate:'#44464a');
    box(w/2,y,z,w,.018,.031,'#343539');
  }
  for(const x of [0,w]) panel([[x,7.81,0],[x,7.81,.46],[x,8.875,-.029]],render);
  band(7.74,.157,.17,.48,'#343333');
  rod(.02,7.783,.46,w-.02,7.783,.46,.068,'#262628');
  // Two small terracotta pots sit on the inherited chimney at the north end.
  for(const x of [.61,.89]){
    rod(x,9.98,-.79,x,10.34,-.79,.097,'brick:#985c40');
    for(const y of [10.22,10.29,10.35])rod(x,y,-.79,x,y+.03,-.79,.122,'#895234');
  }

  // Each opening has a single transom above twin casements. The upper
  // casements are divided in height and the lower pair has a pale blind.
  function opening(bottom,top,upper){
    const mid=(bottom+top)/2, height=top-bottom, cross=top-.48, width=1.35;
    box(axis,mid,.018,width+.17,height+.16,.04,'#625d54');
    box(axis,mid,.053,width,height,.034,'darkGlass');
    for(const side of [-1,1]){
      box(axis+side*width/2,mid,.087,.07,height,.095,white);
      box(axis,mid+side*height/2,.087,width+.07,.073,.095,white);
    }
    box(axis,cross,.09,width,.084,.11,white);
    box(axis,(cross+bottom)/2,.09,.068,cross-bottom,.105,white);
    if(upper){
      box(axis,bottom+.76,.086,width,.044,.09,white);
      for(const side of [-1,1])box(axis+.34*side,bottom+.39,.075,.59,.69,.013,'#b49a71');
    }
    box(axis,bottom-.097,.092,width+.21,.11,.31,'#696358');
    box(axis,top+.087,.086,width+.25,.09,.19,cream);
  }
  opening(3.84,4.99,false);
  opening(5.56,7.43,true);

  // Right-hand recessed entrance beside a two-panel stall riser with a
  // canted end. The display runs nearly the width of the main shop window.
  band(1.43,-.45,3.22,.1,'#211e20');
  band(.006,.03,.12,.89,'stone:#998572');
  box(w-.67,1.32,-.339,1.08,2.5,.104,'#604938');
  box(w-.67,1.49,-.282,.915,1.96,.027,'darkGlass');
  box(w-.67,2.711,-.28,1.02,.24,.035,'glass');
  box(w-.67,.082,-.072,1.06,.088,.61,'#423837');
  rod(w-.99,.87,-.21,w-.99,1.27,-.21,.017,'metal');
  for(const x of [.148,w-.136]){
    box(x,1.498,-.046,.268,3.16,.73,cream);
    box(x,1.53,.338,.156,2.82,.045,'#f4efdc');
    box(x,.11,.345,.24,.22,.061,'#b5a88c');
  }
  const start=.29,end=w-1.52,length=end-start,mid=(start+end)/2;
  box(mid,1.43,-.137,length,2.91,.52,'#372825');
  box(mid,1.796,.181,length,2.092,.1,'darkGlass');
  box(mid,.375,.17,length,.79,.209,cream);
  box(mid,.794,.191,length,.073,.25,'#45322a');
  box(mid,2.532,.266,length,.051,.077,'#584334');
  for(const x of [start,end])box(x,1.837,.254,.073,2.136,.073,'wood');
  for(const x of [mid-length/4,mid+length/4]){
    box(x,.389,.28,length/2-.13,.592,.024,trim);
    box(x,.389,.295,length/2-.185,.54,.022,cream);
  }
  const turn=(a,b,c)=>panel([[end,a,.288],[end+.345,a,.023],
    [end+.345,b,.023],[end,b,.288]],c);
  turn(.032,.77,cream);
  turn(.77,.82,'wood');
  turn(.82,2.88,'darkGlass');
  box(end+.33,1.459,-.199,.065,2.92,.453,'wood');
  // Notice and smaller lime strip visible in the window. Copy is unresolved.
  box(mid+.51,1.535,.245,.607,.653,.018,white);
  for(let i=0;i<9;i++)box(mid+.51,1.75-i*.054,.257,i%3?.386:.472,.012,.008,'#737578');
  box(mid-.45,1.108,.248,1.095,.146,.015,'#b9ce58');

  // The cream fascia meets Blue Island at the same level. Both poles
  // rise out over the pavement. The older hanging oval has been removed.
  band(3.325,.06,1.03,.705,cream);
  band(3.85,.178,.065,.528,'#989381');
  band(2.821,.167,.06,.542,'#9f947e');
  text('CREW',w/2,3.548,.424,1.76,.355,ink,serif);
  text('B a r b e r S h o p s',w/2,3.133,.424,w-.62,.282,ink,serif);
  const pole=(x,y,z,dy,dz,r,n)=>{
    for(let i=0;i<n;i++){
      const a=i/n,b=(i+1)/n;
      rod(x,y+a*dy,z+a*dz,x,y+b*dy,z+b*dz,r,i%2?trim:white);
    }
    for(const a of [0,1])rod(x,y+a*dy-.035,z+a*dz,x,y+a*dy+.035,z+a*dz,r*1.2,'metal');
  };
  for(const x of [.32,w-.324])pole(x,3.58,.39,.66,.92,.035,12);
  pole(w-.29,2.044,.428,.63,0,.082,8);
  for(const x of [.94,w-.98]){
    rod(x,3.738,.412,x,3.917,.714,.015,ink);
    box(x,3.918,.718,.265,.077,.115,'metal');
  }
  rod(1.76,5.095,.004,1.76,5.095,1.06,.017,'metal');
  rod(1.76,4.83,.014,1.76,5.095,.86,.012,'metal');
  rod(1.76,5.095,.05,.37,3.848,.085,.009,'#574e42');
}
