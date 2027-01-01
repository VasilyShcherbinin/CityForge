// East frontage of the Slug and Lettuce. Pete Horn's 2012 photograph
// establishes the colour, four separate first-floor bays and three blinds.
export default function build({w,box:b,rod:r,panel:p,text:t}){
  const warm='stone:#e6dfcd',cream='#e3d9b8',metal='metal:#b2ad98';
  const charcoal='#292421',brown='#5d3026',wine='#753349',pale='#ffe4a8';
  const script={font:'"Segoe Script", Georgia, cursive',italic:true,weight:600};
  const band=(y,z,h,d,c)=>b(w*.5,y,z,w,h,d,c);
  band(5.18,-.336,10.64,.12,warm);
  band(10.44,.05,.128,.58,'#c2b597');
  band(10.31,.03,.127,.48,'#4d4b46');
  // Recessed attic ribbon with narrow metal guard rail.
  band(9.15,-.148,2.34,.18,'#393c3a');
  band(7.845,.121,.26,.79,warm);
  for(let i=0;i<12;i++){
    const dx=(w-.58)/12,x=.29+(i+.5)*dx;
    b(x,9.40,-.038,dx-.045,1.36,.054,i%4===2?'glass:#5d6e75':'glass:#465559');
    b(x,8.336,-.051,dx-.055,.73,.073,'#444845');
    b(x-dx/2,9.09,.012,.04,2.18,.092,'#656863');
    r(x-dx/2,7.94,.396,x-dx/2,8.82,.396,.018,metal);
  }
  r(.22,8.815,.397,w-.22,8.815,.397,.026,metal);
  for(const x of [.185,w-.185])b(x,8.99,.047,.37,2.81,.62,warm);
  // Dark openings, pale tiled piers and metal Juliet balconies.
  band(5.997,-.088,3.48,.34,warm);
  const spans=[[.69,2.58],[3.93,2.4],[6.99,2.31],[9.93,2.59]];
  for(const [start,width] of spans){
    const mid=start+width/2;
    b(mid,5.857,.083,width+.103,2.92,.06,charcoal);
    for(let i=0;i<3;i++){
      const x=start+(i+.5)*width/3;
      b(x,5.86,.122,width/3-.052,2.8,.038,'darkGlass:#27312f');
      if(i<2)b(x+width/6,5.86,.14,.049,2.81,.059,'#422d2d');
    }
    for(const y of [4.433,5.653])r(start,y,.276,start+width,y,.276,.021,metal);
    for(let i=0;i<=16;i++){
      const x=start+width*i/16;
      r(x,4.4,.276,x,5.649,.276,.011,metal);
      if(i===16)continue;
      for(const h of [4.519,5.564]){
        const pt=a=>[x+width/32*(1+Math.cos(a)),h+.081*Math.sin(a),.276];
        for(let j=0;j<6;j++)r(...pt(j*Math.PI/3),...pt((j+1)*Math.PI/3),.007,metal);
      }
    }
  }
  b(6.33,5.103,.312,3.23,.982,.032,'#34242b');
  t('2-4-1',5.55,5.344,.336,1.36,.321,'#f2eee7');
  t('COCKTAILS',5.65,5.028,.336,1.595,.187,'#f2eee7');
  p([[6.85,5.47,.332],[7.79,5.47,.332],[7.32,4.997,.332]],'#ce384b');
  r(7.32,5.02,.336,7.32,4.74,.336,.016,cream);
  b(7.32,4.735,.337,.36,.027,.032,cream);
  // Early script fascia with a small hanging sign, replacing the later capitals.
  band(3.916,.093,1.037,.53,warm);
  b(6.605,3.926,.394,5.394,.917,.119,brown);
  t('the Slug and Lettuce',6.603,3.954,.467,4.841,.585,pale,script);
  r(.402,5.89,.078,.402,5.89,1.04,.034,charcoal);
  b(.402,5.372,.72,.102,.928,.605,brown);
  for(const side of [-1,1])t('Slug',.402+side*.055,5.4,.72,.48,.32,pale,{...script,yaw:side*Math.PI/2});
  band(1.622,-.289,3.65,.167,'#302523');
  const width=(w-1.036)/4;
  for(let i=0;i<4;i++){
    const x=.621+width*(i+.5);
    const door=i===0||i===3;
    const z=door?-.185:-.082;
    b(x,1.62,z,width-.19,3.32,.042,cream);
    for(const sign of [-1,1]){
      const u=x+sign*(width-.35)*.248;
      b(u,.535,z+.04,width*.43,.664,.036,'darkGlass');
      b(u,1.683,z+.04,width*.43,1.382,.036,'darkGlass');
      if(door)b(x+sign*.115,1.197,z+.089,.027,.461,.097,'metal');
    }
    b(x,2.853,z+.04,width-.391,.723,.036,'glass');
    b(x,.036,.087,width,.071,.79,'stone');
    b(x-width*.5,1.641,.027,i===0?.68:.51,3.527,.527,warm);
    if(i===3)continue;
    const a=x-width*.473,c=x+width*.473;
    for(let j=0;j<6;j++){
      const u=a+j*(c-a)/6,v=u+(c-a)/6;
      p([[u,3.341,.332],[v,3.341,.332],[v,2.423,1.823],[u,2.423,1.823]],j%2?wine:'#7a384e');
    }
    for(const side of [a,c])r(side,2.41,1.827,side,3.314,.234,.026,metal);
    b(x,2.321,1.841,c-a,.219,.045,'#5c2236');
    t('the Slug and Lettuce',x,2.325,1.868,1.685,.133,'#f8eee4',script);
  }
  b(w-.144,1.633,.05,.288,3.53,.61,warm);
  for(const x of [.329,3.556]){
    b(x,1.637,.353,.496,1.219,.116,charcoal);
    b(x,1.637,.422,.427,1.092,.036,'#d4cabc');
    for(let i=0;i<12;i++)b(x,1.275+i*.067,.443,.301-(i%3)*.044,.014,.01,brown);
  }
  // Terrace furniture, fabric screens and two hinged menu boards.
  for(const x of [5.27,7.54,9.81]){
    b(x,.745,1.223,.872,.068,.609,'wood:#885d41');
    r(x,-.066,1.223,x,.736,1.223,.05,'metal');
    for(const sign of [-1,1]){
      const u=x+.757*sign;
      b(u,.473,1.221,.437,.05,.444,'#604b3e');
      for(const s of [-1,1]){
        r(u-.182*sign,-.095,1.221+.181*s,u+.178*sign,.85,1.221+.181*s,.017,metal);
        r(u+.182*sign,-.095,1.221+.181*s,u-.178*sign,.463,1.221+.181*s,.017,metal);
      }
      b(u+.177*sign,.752,1.221,.04,.156,.433,'wood');
    }
  }
  for(let i=0;i<5;i++){
    const x=4.28+i*1.656;
    r(x,-.081,2.132,x,1.052,2.132,.032,metal);
    if(i===4)break;
    b(x+.828,.553,2.127,1.59,.796,.033,wine);
    t('the Slug and Lettuce',x+.828,.577,2.151,1.295,.128,cream,script);
  }
  for(const x of [.881,3.84]){
    for(const s of [-1,1])for(const dx of [-.312,.312])
      r(x+dx,-.097,1.524+s*.37,x+dx,1.132,1.524,.029,brown);
    p([[x-.312,.039,1.861],[x+.312,.039,1.861],[x+.312,1.113,1.528],[x-.312,1.113,1.528]],brown);
    p([[x-.278,.128,1.856],[x+.278,.128,1.856],[x+.278,.92,1.621],[x-.278,.92,1.621]],'#f5e6d2');
  }
}
