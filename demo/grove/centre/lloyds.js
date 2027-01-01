// Lloyds, 92–94 Above Bar Street. Both mapped plots form a single branch.
export default function build({w,box:b,rod:r,panel:p,text:t}){
  const m=w/2, green='#00683d', lime='#83ba37', dark='#122424', white='#f2f1e9';
  const frame='metal:#cccfca', stone='stone:#ccc7b7', trim='#62655f';
  const band=(y,z,h,d,c)=>b(m,y,z,w,h,d,c);
  // Two tile-clad bays above the street. Close the exposed end towards
  // Parkhouse where the inherited volume drops below the photographed eaves.
  band(7.66,-.106,6.8,.192,'stone:#a69889');
  b(m/2,11,-1.69,m,.14,3.3,'#645e56');
  b(m/2,8.676,-3.29,m,4.77,.13,'stone:#b5ad9a');
  for(const x of [.063,m-.063])b(x,8.675,-1.65,.124,4.78,3.26,'stone:#bfb49f');
  const span=m-.49;
  for(const start of [.245,m+.245]){
    const mid=start+span/2;
    for(const [base,n,step] of [[4.34,3,.256],[7.03,5,.268],[10.34,3,.234]]){
      for(let j=0;j<n;j++)for(let i=0;i<21;i++){
        const tint=['#b7ae98','#beb49d','#c5bbaa','#c3bcaa','#aca698'][(j*17+i*i+i*j)%5];
        b(start+(i+.5)*span/21,base+(j+.5)*step,.013,span/21-.009,step-.008,.052,'stone:'+tint);
      }
    }
    for(const base of [5.07,8.38]){
      let left=start;
      for(let i=0;i<5;i++){
        const width=span*(i%2?2:1)/7, x=left+width/2;
        const mural=base<6;
        b(x,base+.98,.031,width,1.96,.058,mural?'glass:#839faf':'glass:#64747b');
        if(mural){
          // A stylised blue panorama runs behind the first-floor window bars.
          const horizon=(a)=>base+.95+.09*Math.sin(a*1.47);
          for(let j=0;j<4;j++){
            const a=left+j*width/4,d=a+width/4;
            p([[a,base,.068],[d,base,.068],[d,horizon(d),.068],[a,horizon(a),.068]],'#45768a');
            p([[a,base,.071],[d,base,.071],[d,horizon(d)-.34,.071],[a,horizon(a)-.34,.071]],'#214763');
          }
        }
        b(left,base+.98,.105,.045,2,.075,frame);
        b(x,base+(i%2?1.57:.41),.11,width,.047,.076,frame);
        left+=width;
      }
      b(left,base+.98,.107,.045,2,.075,frame);
      for(const y of [base,base+1.96])b(mid,y,.09,span,.061,.125,frame);
      b(mid,base-.044,.098,span+.04,.045,.24,trim);
    }
  }
  for(const x of [.142,m,w-.142]){
    const width=x===m?.457:.248;
    b(x,7.672,.063,width,6.775,.19,stone);
    for(let i=1;i<=3;i++)b(x-width/2+width*i/4,7.672,.162,.012,6.75,.01,'#adab9e');
    for(let y=4.49;y<11;y+=.73)b(x,y,.16,width,.016,.014,'#ada99d');
  }
  band(11.04,.077,.092,.269,'metal:#817970');
  band(4.324,.11,.088,.302,'#706e64');
  // Recessed vestibule. Two circular piers stand in front of the glazing.
  band(1.5,-.79,3.5,.1,dark);
  band(.02,-.255,.118,1.12,'stone:#8e877d');
  band(3.593,.037,1.403,.378,green);
  t('LLOYDS BANK',m,3.61,.232,6.52,.731,white,{font:'Arial',weight:500});
  for(const x of [.345,w-.345]){
    b(x,3.609,.263,.134,.88,.79,green);
    for(const s of [-1,1]){
      b(x+s*.068,3.61,.274,.016,.788,.734,white);
      t('♞',x+s*.083,3.608,.271,.475,.533,dark,{font:'Segoe UI Symbol',yaw:s*Math.PI/2});
    }
  }
  b(2.11,1.396,-.045,4.22,3.071,.291,green);
  for(const x of [.782,2.097,3.412]){
    b(x,1.414,.123,1.144,1.974,.119,lime);
    b(x,1.414,.186,1.028,1.85,.054,dark);
    b(x,1.372,.226,.881,.93,.092,'metal:#9a9a98');
    b(x-.076,1.495,.284,.52,.354,.033,'#29434e');
    b(x-.076,1.495,.307,.453,.303,.017,'#88b1bc');
    b(x+.305,1.477,.29,.165,.062,.044,dark);
    b(x,1.105,.291,.536,.068,.049,dark);
    b(x,1.214,.36,.851,.046,.25,frame);
    b(x-.087,1.241,.35,.272,.014,.174,trim);
    b(x,2.124,.231,.357,.303,.075,white);
    t('♞',x,2.122,.273,.185,.232,dark,{font:'Segoe UI Symbol'});
  }
  for(const x of [4.35,6.25]){
    r(x,-.076,-.051,x,2.914,-.051,.278,'stone:#c5c4b9');
    r(x,.017,-.051,x,.185,-.051,.286,trim);
  }
  for(const x of [4.985,5.792,7.218,8.322,9.421,10.496,11.558]){
    b(x,1.46,-.586,1.134,2.927,.034,'darkGlass');
    b(x-.55,1.46,-.51,.053,2.926,.127,frame);
    for(let i=-4;i<=4;i++)b(x+i*.105,1.125,-.546,.057,.049,.012,white);
  }
  for(const x of [8.662,8.968])r(x,.852,-.43,x,1.597,-.43,.018,frame);
  b(8.83,2.381,-.525,4.397,.058,.128,frame);
  for(const x of [7.04,7.492,7.941])b(x,1.493,-.469,.294,.381,.022,white);
  b(w-.195,1.476,-.248,.39,2.94,.747,green);
  b(10.962,1.427,-.388,1.35,1.98,.125,lime);
  b(10.962,1.427,-.312,1.228,1.86,.056,'#335c45');
  t('LLOYDS BANK',10.962,2.034,-.278,.937,.123,white);
  for(let i=0;i<4;i++)b(10.96,1.17+.154*i,-.276,.71+(i%3)*.12,.032,.018,'#e5e5d4');
  // Square-headed lamp aligned with the gap between the two right ATMs.
  const lx=3.94,z=3.39;
  r(lx,-.138,z,lx,1.33,z,.103,'metal:#888982');
  r(lx,1.33,z,lx,9.906,z,.064,'metal:#a9a99e');
  for(const y of [1.33,4.82,5.12,9.69])r(lx,y,z,lx,y+.053,z,.084,trim);
  b(lx,9.931,z+.074,.643,.077,.687,'metal:#5c5f5e');
  b(lx,9.887,z+.074,.536,.044,.596,'#e1dfce');
}
