// 192 Above Bar, the turquoise Lebara fascia era. C238 only.
export default function build({w,box:b,rod:r,text:t,panel:p}){
  const m=w/2, cream='#ece9dd', teal='#00b7cf', black='#252a2d';
  const band=(y,z,h,d,c)=>b(m,y,z,w,h,d,c);
  band(6.35,-.133,6.36,.268,'brick:#994e34');
  band(9.48,.042,.086,.21,'#796753');
  for(const x of [w*.255,w*.745]){
    for(const upper of [false,true]){
      const y=upper?7.6:5.08,h=upper?1.28:1.74;
      b(x,y,-.002,1.312,h+.12,.063,'#433d37');
      b(x,y,.039,1.182,h,.032,'glass:#59616a');
      for(const side of [-1,1]){
        b(x+side*.588,y,.085,.061,h,.096,cream);
        b(x,y+side*h/2,.085,1.236,.07,.096,cream);
        for(let k=0;k<7;k++)b(x+side*(.48-k*.029),y,.065,.029,h-.09,.016,k%2?'#b5b2ad':'#cacac0');
      }
      const top=upper?y+h/2:y+h/2-.297;
      const low=upper?y-h/2:y-h/2+.298;
      for(const a of [top,low])b(x,a,.086,1.203,.068,.084,cream);
      b(x,(low+top)/2,.084,.066,top-low,.099,cream);
      b(x,y-h/2-.069,.088,1.35,.075,.227,'stone:#8c8577');
    }
  }
  band(1.64,-.315,3.52,.1,black);
  for(const x of [.194,w-.128])b(x,1.54,-.046,x<1?.388:.256,3.28,.3,cream);
  b(.665,1.256,-.036,.574,2.6,.24,cream);
  b(.669,1.261,.098,.467,1.155,.061,'metal:#919498');
  b(.669,1.137,.135,.42,.768,.027,black);
  b(.669,1.263,.152,.247,.189,.026,'#527998');
  b(.669,1.019,.152,.358,.07,.024,'#52994a');
  b(.669,1.744,.136,.444,.155,.025,'#32502e');
  t('Cash withdrawals',.669,1.77,.157,.387,.051,cream);
  t('Balance enquiries',.669,1.705,.157,.389,.05,cream);
  b(.264,1.421,.116,.162,.276,.044,'#8e3634');
  for(let j=0;j<4;j++)b(.264,1.337+j*.046,.141,.12,.02,.01,cream);
  // Recessed entrance beside the machine, display and small window cards.
  b(1.48,1.15,-.23,1.05,2.25,.047,'darkGlass');
  b(1.48,.028,-.048,1.09,.084,.51,'stone');
  b(2.999,1.31,.018,2.01,2.19,.062,'darkGlass');
  b(3,.129,.065,2.03,.31,.094,cream);
  for(const x of [.953,2.007,3.025,4.026])b(x,1.176,.072,.054,2.41,.081,'metal:#747773');
  for(const y of [.36,1.93,2.37])b(3,y,.088,2.025,.045,.036,cream);
  for(let j=0;j<3;j++){
    b(2.39+j*.51,.954,.065,.448,.61,.024,['#f0dbb0','#528895','#817eb0'][j]);
    for(let i=0;i<6;i++)b(2.39+j*.51,1.126-i*.056,.08,.352,.023,.012,cream);
  }
  band(3.352,.057,.738,.243,teal);
  band(3.352,.185,.65,.028,'#f9f8f4');
  r(.435,3.349,.202,.435,3.349,.224,.245,teal);
  t('Lebara',.435,3.345,.232,.413,.125,cream);
  t('Lebara',1.484,3.347,.208,1.405,.354,teal);
  b(3.236,3.349,.208,1.984,.649,.041,teal);
  t('Mikes News',3.235,3.345,.237,1.716,.241,'#f9faf5');
  for(const x of [.395,w-.255])
    p([[x,2.38,.146],[x,2.954,.146],[x,2.54,.867],[x,2.38,.867]],teal);
  p([[.395,2.954,.146],[w-.255,2.954,.146],[w-.255,2.54,.867],[.395,2.54,.867]],cream);
  b(m+.07,2.435,.867,w-.648,.188,.05,teal);
  // Two slender posts and the red-topped street plate by Café Parfait.
  for(const x of [-.41,.449])r(x,-.085,.464,x,1.144,.464,.021,'metal');
  b(.019,.935,.464,.882,.425,.048,cream);
  b(.019,1.071,.497,.88,.146,.026,'#b42431');
  t('THE QE2 MILE',-.061,1.07,.517,.626,.081,cream);
  t('ABOVE BAR STREET',.019,.864,.496,.793,.094,black,{weight:500});
}
