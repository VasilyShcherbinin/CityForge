// Run from repository root with Chrome and Node 22 installed.
// npm.cmd install --prefix runs/v2 --ignore-scripts --no-audit --no-fund playwright-core@1.55.0
// node scripts/unreal/viewer_reference.mjs
// Extract Southampton-Viewer.zip into runs/v2 first. Only this release is supported.
import { createHash } from 'node:crypto';
import { readFile, writeFile, mkdir, unlink } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { chromium } from '../../runs/v2/node_modules/playwright-core/index.mjs';

const output = 'runs/v2/browser';
const viewport = {width: 1920, height: 1080};
// Positions and targets in Unreal metres, horizontal FOV in degrees.
const shots = [
  ['Marina', [248,177,173], [7,11,7]],
  ['Hotel', [-24,112,25], [-102,37,14]],
  ['Basin', [42,5,4], [-89,13,12]],
  ['Terminus', [-444,-299,4.2], [-420,-364,6.7], 62],
  ['SouthWestern', [-500,-160,4.7], [-459,-197,15], 74],
  ['Tudor', [-1072,-449,11], [-1090,-445,13]],
  ['Victoria', [760.68,-211.24,14.23], [749.29,-219.36,14.11]],
  ['PearTree', [1100,-940,31], [1134,-961,32]],
  ['Portcullis', [-536,-176,4.6], [-543,-144,7.7], 84],
  ['StMarys', [-243,-666,124], [-338,-826,20]],
  ['Centre', [-712,-387,524], [-1185,-892,10]],
  ['SolentSky', [-214,-300,4.4], [-198,-277,9], 57],
  ['Wyndham', [-1573,-1378,11], [-1533,-1410,16]],
  ['Stadium', [134,-993,231], [-38,-1150,8]],
  ['StadiumEast', [84,-1157,6], [45,-1157,12]],
];

const html = await readFile('runs/v2/CityForge/index.html', 'utf8');
if (createHash('sha256').update(html).digest('hex') !==
    '2fb29f13560e4c310a12f030ce23cf4ea1acddefa5bf35b611c9b83d6b261e2a') {
  throw new Error('Expected southampton-ue-v2 offline viewer');
}
// Expose the closure's camera and draw function in memory only. Review mode
// disables preset-specific terrain corrections and UI-dependent lens shifts.
const instrumented = html.replace('g.initial(),m(),', `g.initial(),m(),
  window.captureView = ([name,[x,y,z],[tx,ty,tz],hfov=90]) => {
    p='review';
    r.position.set(x,z,y);
    o.target.set(tx,tz,ty);
    r.lookAt(o.target);
    r.clearViewOffset();
    n.setSize(innerWidth,innerHeight);
    r.aspect=innerWidth/innerHeight;
    r.fov=360/Math.PI*Math.atan(Math.tan(hfov*Math.PI/360)/r.aspect);
    n.shadowMap.needsUpdate=true;
    m();
    return n.domElement.toDataURL('image/png');
  },`);

await mkdir(output, {recursive:true});
const browser = await chromium.launch({channel:'chrome', headless:true});
const temp = `${output}/viewer-${process.pid}.html`;
let created = false;
try {
  await writeFile(temp, instrumented, {flag:'wx'});
  created = true;
  const page = await browser.newPage({viewport});
  page.on('pageerror', console.error);
  page.on('console', msg => { if (msg.type()==='error') console.error(msg.text()); });
  await page.route(/^https?:/, route => route.abort());
  await page.goto(pathToFileURL(temp).href, {timeout:120000});
  await page.waitForFunction(() => !!window.captureView, null, {timeout:120000});
  for (const shot of shots) {
    const png = await page.evaluate(s => window.captureView(s), shot);
    const file = `${output}/View_${shot[0]}.png`;
    await writeFile(file, Buffer.from(png.split(',')[1], 'base64'));
    console.log(file);
  }
} finally {
  await browser.close();
  if (created) await unlink(temp);
}
