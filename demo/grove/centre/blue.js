// 198 Above Bar Street. See studies/city-centre/three/blue.md for the two elevations.
export default function build(f) {
  const w = f.w, white = '#edece5', ink = '#112b69', blue = '#13489a';
  const b = (...args) => f.box(...args);
  const band = (y, z, h, d, mat) => b(w/2, y, z, w, h, d, mat);
  const serif = {font:'Georgia, serif', weight:400};
  const italic = {...serif, italic:true};
  const script = {font:'"Brush Script MT", "Segoe Script", cursive', italic:true, weight:600};

  // The line of the cornice continues over Dersim, whose ground is 50 mm higher.
  // The isolated sash is still in buff brick. Only the right bay has white paint.
  b(.89, 5.45, -.04, 1.78, 3.34, .2, 'brick:#998362');
  b((w+1.78)/2, 5.45, -.04, w-1.78, 3.34, .2, white);
  band(7.2, .10, .16, .10, white);
  band(7.42, .14, .28, .20, white);
  band(7.615, .16, .11, .32, white);
  band(7.69, .16, .04, .34, '#797775');
  band(8.25, -.07, 1.08, .26, '#dfded6');
  band(8.815, -.05, .10, .32, '#b8b6aa');
  band(7.4, -.08, .68, .24, white);
  for (const x of [.11, 1.75, w-.16]) {
    b(x, 5.4, .12, .23, 3.3, .18, white);
    b(x, 7, .15, .33, .24, .24, white);
  }
  function sash(x, z, width, h) {
    const y = 5.53;
    b(x, y, z, width, h, .035, 'darkGlass');
    for (const s of [-1,1]) {
      b(x+s*width/2, y, z+.05, .085, h+.07, .11, white);
      b(x, y+s*h/2, z+.05, width, .08, .11, white);
    }
    b(x, y-.05, z+.06, width, .066, .10, white);
    b(x, y-h/2-.075, z+.065, width+.24, .12, .28, white);
  }
  sash(.92, .095, .82, 2.25);
  b(.92, 6.9, .1, 1.02, .29, .13, '#896f51');
  b(.92, 6.91, .18, .14, .37, .14, white);
  b(3.56, 5.47, .26, 2.45, 2.98, .43, white);
  for (const x of [3.01, 4.11]) sash(x, .50, .845, 2.37);
  for (const x of [2.42, 3.56, 4.70]) {
    b(x, 5.5, .54, .15, 2.69, .19, white);
    b(x, 6.8, .57, .25, .11, .21, white);
  }
  for (const y of [4.08, 6.95]) b(3.56, y, .36, 2.7, .18, .72, white);
  b(3.56, 7.075, .36, 2.78, .07, .79, '#76716b');
  f.rod(w-.08, 3.65, .26, w-.08, 7.55, .26, .046, '#494947');

  // Left menu light, narrow glazed door, right display framed by fluted columns.
  band(1.32, -.045, 2.82, .08, '#172531');
  band(.035, .1, .23, .37, ink);
  for (const [x,width] of [[.10,.20],[.96,.072],[2.04,.11],[w-.235,.47]])
    b(x, 1.32, .115, width, 2.82, .23, blue);
  b(.555, 1.375, .07, .72, 2.47, .06, 'glass');
  b(.555, 1.99, .155, .58, .25, .06, '#20182e');
  f.text('OPEN', .555, 1.99, .19, .48, .155, '#ff77be');
  b(.555, 1.40, .165, .62, .80, .08, blue);
  b(.555, 1.40, .21, .54, .71, .018, white);
  for (let i=0;i<15;i++)
    b(.555, 1.685-i*.041, .223, i%4===0?.42:.32, .011, .005, i%4===0?ink:'#92999c');
  b(1.49, 1.25, .055, .986, 2.2, .09, blue);
  b(1.49, 1.25, .115, .83, 1.92, .04, 'darkGlass');
  b(1.49, 2.485, .092, .99, .31, .12, blue);
  b(1.49, .217, .118, .31, .052, .035, '#252525');
  b(1.81, 1.12, .19, .09, .23, .11, blue);
  b(1.49, 1.56, .147, .30, .13, .018, white);
  f.text('CLOSED', 1.49, 1.56, .161, .26, .078, '#a22d25');
  b(1.49, .072, .28, 1.02, .14, .35, 'stone');

  const centre = (2.09+w-.47)/2, display = w-2.56;
  b(centre, 1.57, .056, display, 2.19, .058, 'darkGlass');
  b(centre, .472, .138, display, .61, .09, '#bee1eb');
  for (let i=0;i<18;i++) b(centre, 1.01+i*.089, .099, display, .009, .009, '#50595b');
  const foam = '#d4f5f0';
  for (const x of [2.32,w-.70]) {
    b(x, 1.69, .175, .216, 1.69, .15, foam);
    for (let i=-2;i<=2;i++) f.rod(x+.042*i, .91, .255, x+.042*i, 2.39, .255, .018, foam);
    for (const y of [.825, 2.47]) {
      b(x, y, .193, .36, .095, .18, foam);
      b(x, y+.073, .19, .299, .054, .16, foam);
    }
    for (const dx of [-.14,.14])
      f.rod(x+dx, 2.403, .135, x+dx, 2.403, .307, .069, foam);
  }
  for (const x of [centre-.33,centre+.33]) f.rod(x,1.94,.158,x,2.63,.158,.007,'metal');
  b(centre, 1.70, .173, .75, .536, .05, white);
  b(centre, 1.70, .205, .69, .476, .02, '#70c8de');
  f.text('Meze Night', centre, 1.79, .22, .59, .108, ink, italic);
  b(centre, 1.589, .222, .64, .175, .012, '#317799');
  f.text('Blue', centre-.78, .47, .19, 1.27, .44, '#248fbc', script);
  f.text('I S L A N D', centre+.53, .535, .19, 1.54, .22, '#50788d', serif);

  // Overlapping script and tracked capitals are the key visual feature of the fascia.
  band(2.735, .135, .26, .30, '#102854');
  band(3.321, .171, .914, .39, '#183c88');
  band(3.802, .183, .047, .43, '#514b4a');
  f.text('023 8063 5045', 1.24, 2.73, .30, .99, .133, white, italic);
  f.text('Traditional Greek & English Menu', 3.36, 2.735, .30, 2.93, .16, white, italic);
  f.text('Blue', 1.325, 3.319, .39, 2.26, .708, '#36bdf8', script);
  f.text('I S L A N D', 3.492, 3.51, .38, 3.03, .36, white, serif);
  f.text('Cafe - Greek Taverna', 4.016, 3.13, .38, 1.952, .217, white, italic);
  b(w-.436, 3.313, .686, .137, .62, .69, ink);
  for (const y of [3.015,3.619]) b(w-.436, y, .686, .161, .035, .72, white);
  for (const side of [-1,1]) {
    const x = w-.436+side*.076, yaw = side*Math.PI/2;
    f.text('Blue', x, 3.44, .686, .43, .171, '#63ceff', {...script,yaw});
    f.text('I S L A N D', x, 3.26, .686, .54, .088, white, {...serif,yaw});
    f.text('Greek Taverna', x, 3.143, .686, .46, .067, white, {...italic,yaw});
  }
}
