// 200 Above Bar Street, daytime shutter down as on The Tab's 2017 photograph.
// Facing east, Beatnik is to the left. The single sash over the other party
// wall belongs to the combined elevation and is built by blue.js.
export default function build(f) {
  const w = f.w, mid = w / 2;
  const box = (...args) => f.box(...args);
  const bay = 3.08, paint = '#eee4cf', shadow = '#ae9e85';
  const navy = '#142368', oxblood = '#652326', white = '#fff9e8';

  // Raise only the front room over the surviving low, flat back extension.
  box(mid, 1.89, -.06, w, 4.02, .16, oxblood);
  box(mid, 5.47, -.04, w, 3.44, .20, 'brick:#998362');
  box(mid, 6.92, -.92, w - .02, 2.96, 1.59, '#a99679');
  for (const [y,z,h,d,colour] of [
    [7.15,.10,.16,.10,paint], [7.37,.14,.28,.20,paint],
    [7.565,.16,.11,.32,paint], [7.64,.16,.04,.34,'#615c57'],
    [8.03,-.07,.74,.26,'#d8cdb6'], [8.40,-.05,.08,.32,'#aeaa9e']
  ]) box(mid, y, z, w, h, d, colour);
  for (let y = 7.75; y < 8.37; y += .092)
    box(mid, y, .061, w, .007, .004, '#b8ad99');
  for (let i = 0; i < 8; i++) {
    const y = 8.4 + .0725 * i, z = -.2 - .2 * i;
    f.panel([[0,y,z],[w,y,z],[w,y+.0725,z-.2],[0,y+.0725,z-.2]], '#615550');
    box(mid, y, z, w, .026, .033, '#4b433e');
  }
  box(mid, 8.685, -1.78, w, .59, .1, '#85766a');
  for (const x of [.08, w-.08]) {
    f.panel([[x,8.39,-.2],[x,8.39,-1.8],[x,8.98,-1.8]], '#ad9c87');
    f.rod(x,8.4,-.2,x,8.98,-1.8,.092,'#beb5a3');
  }

  // Shallow canted oriel. Two front lights, narrow glazed cheeks, moulded
  // pilasters and a dark lead cap. The central stile is wider than the jambs.
  for (const s of [-1,1]) {
    const x = bay + s*.55;
    box(bay+s*1.64,5.49,.12,.55,3.15,.17,paint);
    box(bay+s*1.64,6.93,.19,.69,.15,.29,paint);
    box(bay+s*1.64,6.80,.18,.62,.08,.27,shadow);
    const a = bay+s*1.12, b = bay+s*1.4;
    f.panel([[a,4.08,.62],[b,4.08,.18],[b,6.87,.18],[a,6.87,.62]],'darkGlass');
    for (const y of [4.16,5.52,6.78]) f.rod(a,y,.63,b,y,.19,.036,paint);
    box(x,5.45,.51,1.13,2.76,.17,paint);
    for (const y of [4.88,6.15]) box(x,y,.612,.90,1.185,.049,'glass');
    for (const y of [4.25,5.51,6.78]) box(x,y,.656,.992,.064,.078,paint);
    for (const edge of [x-.473,x+.473]) box(edge,5.51,.64,.045,2.5,.068,paint);
    box(a,5.48,.646,.12,2.68,.12,paint);
  }
  box(bay,5.50,.64,.19,2.72,.17,paint);
  for (const [y,width,depth,h,col] of [
    [3.99,2.95,.74,.15,shadow],[4.1,3.03,.8,.105,paint],
    [6.85,2.96,.80,.14,paint],[6.98,3.07,.83,.14,paint],[7.08,3.18,.9,.075,'#5c574f']
  ]) box(bay,y,depth/2,width,h,depth,col);

  // Black and ivory tiled piers and the stepped red timber head.
  for (const x of [.16,w-.16]) {
    for (let i=0;i<10;i++) box(x,.16+i*.315,.14,.31,.314,.23,i%2?white:'#1e1b1c');
    box(x,.335,.225,.335,.044,.112,oxblood);
    box(x,3.775,.255,.32,.43,.43,oxblood);
    box(x,3.61,.262,.38,.055,.48,'#4a1c22');
    f.panel([[x-.21,3.99,.475],[x+.21,3.99,.475],[x,4.18,.475]],oxblood);
    for (const sign of [-1,1]) f.rod(x,4.18,.49,x+sign*.22,3.975,.49,.028,'#a3a29a');
  }
  box(mid,3.88,.225,w-.45,.25,.37,oxblood);
  box(mid,4.01,.235,w-.36,.055,.4,'#645355');
  box(mid,3.74,.29,w-.43,.052,.39,'#3b2224');
  // Ribbed steel roller with aluminium guides and a bottom rail.
  box(mid,1.33,.071,w-.56,2.7,.079,'#a5acb1');
  for (let i=0;i<37;i++) {
    const y = .065+i*.0695;
    box(mid,y,.12,w-.62,.044,.024,i%3?'#aab1b2':'#a1a9ad');
    box(mid,y-.025,.124,w-.62,.008,.013,'#60686f');
  }
  box(mid,.04,.141,w-.58,.067,.09,'#56585e');
  for (const x of [.339,w-.339]) box(x,1.36,.16,.074,2.72,.12,'metal');
  box(mid,2.775,.163,w-.58,.355,.25,'#879599');
  box(mid,3.326,.229,w-.59,.737,.282,navy);
  box(mid,3.706,.217,w-.575,.034,.336,'#ddd7c4');

  // Slanted condensed wordmark drawn on the sign plane, including the
  // small descending strokes of the R and I visible on the square-on view.
  const strokes = [
    [[0,0],[0,1],[.69,1],[.88,.81],[.88,.17],[.68,0],[0,0]],
    [[.82,1],[0,1],[0,0],[.82,0]], [[0,.51],[.58,.51]],
    [[0,0],[0,1],[.82,1],[.82,.54],[.25,.54],[.82,-.21]],
    [[.83,1],[.05,1],[.05,.55],[.82,.55],[.82,0],[0,0]],
    [[.18,1],[.18,-.19]],
    [[0,0],[0,1],[.53,.36],[1,1],[1,0]]
  ];
  for (const [index,points] of strokes.entries()) {
    const px = (x,y) => mid-1.07+.35*([0,1.19,1.19,2.3,3.47,4.57,5.11][index]+x)+.24*y;
    for (let i=1;i<points.length;i++) {
      const [x0,y0]=points[i-1], [x1,y1]=points[i];
      f.rod(px(x0,y0),3.153+.456*y0,.383,px(x1,y1),3.153+.456*y1,.383,.038,white);
    }
  }
  f.text('02380 333 800',.94,3.08,.388,1.09,.162,white);
  f.text('TAKE AWAY',w-.94,3.08,.388,1.02,.162,white);
  // Projecting lightbox, blue-backed notice case and sheets facing the walk.
  const sx=w-.16;
  box(sx,2.67,.625,.135,.61,.78,navy);
  for (const y of [2.37,2.97]) box(sx,y,.625,.148,.033,.80,'#d0cabc');
  for (const side of [-1,1]) {
    const x=sx+.071*side, yaw=side*Math.PI/2;
    f.text('DERSIM',x,2.825,.63,.63,.137,white,{yaw,italic:true});
    f.text('TAKE AWAY',x,2.65,.63,.55,.068,white,{yaw});
    f.text('02380 333 800',x,2.49,.63,.62,.091,white,{yaw});
  }
  box(sx,1.55,.293,.31,1.5,.075,navy);
  for(let i=0;i<3;i++) {
    box(sx,1.105+i*.45,.34,.26,.396,.022,'#e5e2d7');
    for(let j=0;j<7;j++) box(sx,1.21+i*.45-j*.035,.353,.20,.009,.006,'#93958a');
  }
}
