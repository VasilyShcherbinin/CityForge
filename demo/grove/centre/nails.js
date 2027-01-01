// C235. The adjoining club door belongs on this street face, beside Tudor Buildings.
export default function build({w,box:b,rod:r,panel:p,text:t}){
  const white='#eeeae0', ivory='#e5dece', grey='#827b70', dark='#221f25';
  const sign='#ced5df',pink='#b42a53', slate='#635f57';
  const split=w-2.23, centre=split/2, door=(w+split)/2;
  const script={font:'"Edwardian Script ITC", "Brush Script MT", Georgia, cursive',italic:true,weight:400};
  b(w/2,1.69,-.38,w,3.78,.14,dark);
  b(w/2,6.23,-.121,w,5.86,.24,'brick:#92503a');
  // Short weathered roof edge over the two unequal rows of casements.
  b(w/2,8.96,.029,w,.098,.17,slate);
  b(w/2,9.27,-.41,w,.75,.67,slate);
  for(let i=0;i<8;i++){
    const y=8.993+i*.085,z=.098-i*.103;
    p([[0,y,z],[w,y,z],[w,y+.089,z-.108],[0,y+.089,z-.108]],i%2?'#705f50':'#645545');
    r(0,y,z,w,y,z,.012,'#50473e');
  }
  for(const x of [1.06,3.20,5.34,7.48]){
    for(const upper of [false,true]){
      const bottom=upper?6.59:3.94, h=upper?1.17:1.71, y=bottom+h/2;
      b(x,y,.012,1.32,h+.18,.078,grey);
      b(x,y,.061,1.15,h,.028,upper?'glass:#47525b':'darkGlass');
      b(x,bottom+h-.178,.078,1.11,.29,.017,'glass:#777d7e');
      for(const s of [-1,1]){
        b(x+s*.57,y,.101,.069,h+.05,.095,white);
        b(x,y+s*h/2,.103,1.21,.06,.1,white);
      }
      for(const level of [bottom+h-.342,...(upper?[]:[bottom+.305])])
        b(x,level,.118,1.14,.05,.063,white);
      b(x,bottom+(h-.342+(upper?0:.305))/2,.111,.053,h-.342-(upper?0:.305),.062,white);
      b(x,bottom-.066,.103,1.34,.074,.218,'#bdb7a9');
    }
  }
  // Small red alarm and exposed conduit beside the right bay.
  r(6.42,3.45,.071,6.42,4.48,.071,.017,grey);
  b(6.42,4.55,.09,.215,.326,.154,'#a43237');
  b(6.42,4.47,.17,.193,.065,.022,white);
  b(w/2,3.414,.087,w,.126,.315,ivory);
  b(w/2,3.492,.13,w,.044,.347,grey);

  // The Nail Shop. Shallow angled display corners frame the paired arched doors.
  b(centre,1.37,-.203,1.94,2.73,.113,ivory);
  for(const s of [-1,1]){
    const dx=centre+s*.434;
    b(dx,1.278,-.124,.844,2.08,.058,white);
    b(dx,.659,-.086,.683,.703,.034,'darkGlass');
    b(dx,1.507,-.086,.683,.768,.034,'darkGlass');
    for(let j=0;j<12;j++){
      const arc=i=>[dx+.3415*Math.cos(i*Math.PI/12),1.886+.322*Math.sin(i*Math.PI/12),-.069];
      p([[dx,1.886,-.069],arc(j),arc(j+1)],'darkGlass');
    }
    b(dx,2.469,-.118,.733,.205,.04,'glass');
    r(centre+s*.102,1.05,-.048,centre+s*.102,1.435,-.048,.026,'metal:#a48e62');
    const x=centre+s*2.117;
    b(x,1.362,.019,2.08,2.56,.151,white);
    b(x,1.28,.11,2,2.04,.04,'darkGlass');
    for(let j=-3;j<=3;j++)b(x+j*.319,1.28,.161,.065,2.06,.095,white);
    for(const h of [.204,1.097,2.302])b(x,h,.164,2.06,.082,.112,white);
    b(x,1.144,.225,2.07,.039,.112,'#703d47');
    b(x,.127,.143,2.1,.166,.198,dark);
    b(x,2.441,.122,1.915,.153,.061,'glass');
    for(let j=-1;j<=1;j++)b(x+.566*j,2.45,.177,.053,.229,.055,white);
    p([[x-s*.97,.174,.19],[x-s*.97,2.57,.19],[centre+s*.87,2.57,-.092],[centre+s*.87,.174,-.092]],ivory);
  }
  b(centre,.052,.013,1.984,.202,.555,'stone');
  t('OPEN',centre+1.42,1.88,.223,.397,.149,'#e84d5b');
  b(centre,2.975,.133,split,.861,.216,sign);
  for(const [word,x,width,ink] of [['The',.878,1.11,pink],['Nail',2.675,2.24,dark],['Shop',4.483,1.413,pink]])
    t(word,x,3.023,.25,width,word==='Nail'?.589:.422,ink,script);
  t('Professional Nail Care',2.817,2.664,.25,2.4,.115,pink,{font:'Georgia',italic:true});
  t('Tel: 023 8033 3039',5.641,2.647,.25,1.19,.098,pink);
  for(let i=0;i<4;i++){
    const x=5.57+.081*i;
    r(x,2.967,.259,x+.278,3.216-i*.029,.259,.047,'#edbcad');
    r(x+.235,3.177-i*.029,.26,x+.278,3.216-i*.029,.26,.045,white);
  }

  // Single recessed 186 entrance with square grille, mail slots and bosses.
  b(door,.021,-.01,w-split,.136,.761,'stone');
  for(const s of [-1,1]){
    const x=door+s*.396;
    b(door+s*.956,1.441,-.03,.313,2.979,.579,'stone:#d2cabc');
    b(x,1.093,-.165,.775,2.063,.118,white);
    for(const [y,h] of [[.479,.543],[1.158,.465],[1.744,.455]]){
      b(x,y,-.091,.56,h,.048,'#c6c3bd');
      b(x,y,-.064,.496,h-.066,.045,white);
    }
    b(x,.837,-.053,.324,.069,.068,dark);
    r(door+s*.105,1.098,-.091,door+s*.105,1.098,.013,.064,'metal');
  }
  t('186',door-.396,1.746,-.032,.206,.117,'#413843');
  b(door,2.399,-.159,1.625,.544,.084,'darkGlass');
  for(let j=-5;j<=5;j++)b(door+.155*j,2.406,-.091,.016,.548,.044,ivory);
  for(const y of [2.155,2.319,2.483,2.647])b(door,y,-.09,1.615,.017,.047,ivory);
  b(door,2.985,.074,w-split,.714,.381,dark);
  t('Wiggle',door,2.979,.271,1.501,.477,'#eac976',script);

  // Pavement column, small equipment box and the back of its notice plate.
  const x=6.663,z=2.963,steel='metal:#928f86';
  r(x,-.18,z,x,1.63,z,.099,steel);
  r(x,1.63,z,x,8.26,z,.066,steel);
  for(const y of [1.57,2.765,3.42,4.37,6.104])r(x,y,z,x,y+.066,z,.091,'metal');
  b(x,8.29,z+.182,.656,.086,.663,'#51565b');
  b(x,8.24,z+.217,.585,.042,.55,'#e9e7d9');
  b(x-.098,2.956,z,.047,.561,.332,'#c19844');
  b(x,2.034,z+.089,.089,.309,.024,ivory);
  b(x-.047,5.88,z+.083,.238,.379,.196,'#b4b6b2');
}
