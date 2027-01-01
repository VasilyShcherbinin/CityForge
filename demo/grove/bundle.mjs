import {layout,viewpoints} from './centre/sites.mjs';
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import {build} from 'esbuild';

process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const centre=process.argv.includes('--centre');
const revised=centre&&!process.argv.includes('--before');
const tower=centre||process.argv.includes('--tower');
const out='../../runs/three/'+(tower?'SurveyTower02/':'');
const destination=centre?'../../runs/three/Centre01/':out;
fs.mkdirSync(destination,{recursive:true});
const bytes=name=>fs.readFileSync(out+name).toString('base64');
const scene=JSON.parse(fs.readFileSync(out+'scene.json','utf8'));
scene.scans={};
for(const role of ['brick','ashlar','paving','bark']){
  scene.scans[role]=['data:image/jpeg;base64,'+bytes(role+'.jpg'),
                     'data:image/png;base64,'+bytes(role+'.png')];
}
scene.scans.road=['Color','Normal','Mask'].map(key=>'data:image/png;base64,'+bytes(key+'.png'));
scene.land='data:image/png;base64,'+bytes('land.png');
if(tower){
  for(const pose of scene.poses){
    if(pose.source)pose.capture='data:image/jpeg;base64,'+bytes(pose.name+'.jpg');
  }
}

if(centre){
  const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
  const audit=read(destination+'baseline.json');
  if(audit.level!==scene.level)throw Error('Mismatched City Centre selection');
  scene.fronts=layout(audit,read('../../runs/centre/poses.json'));
  scene.poses.unshift(...viewpoints(scene.fronts));
}

// Only bundle the selected building modules for the revised City Centre study.
let entry="import './view.js';";
if(revised){
  const active=scene.fronts;
  // One procedural tree conflicts with the photographed lamp and restriction plate.
  if(active.some(s=>s.key==='scholars')){
    const trees=scene.layout.TreeG2;
    scene.layout.TreeG2=trees.filter(([x,y])=>Math.hypot(x+1000.33311,y-1445.13275)>.01);
    if(trees.length-scene.layout.TreeG2.length!==1)throw Error('Unexpected placement at Scholars Arms');
  }
  entry="import {install} from './centre/replace.js';\n"+
    active.map(({key})=>key==="inset"?"import {inset} from './centre/mango.js';":"import "+key+" from './centre/"+key+".js';").join('\n')+
    "\nwindow.installCentre=(scene,maps,sites)=>install(scene,maps,sites,{"+
    active.map(f=>f.key).join(',')+"});\n"+entry;
}
const js=(await build({absWorkingDir:process.cwd(),stdin:{contents:entry,resolveDir:process.cwd()},
  bundle:true,write:false,minify:true,legalComments:'inline'})).outputFiles[0].text;
// Keep the citywide buffer out of the large JSON and HTML string copies.
let [head,tail]=fs.readFileSync(tower?'tower.html':'page.html','utf8').split('__SCENE__');
const dest=fs.createWriteStream(destination+'index.html');
if(centre)head=head.replaceAll('SurveyTower02','Centre01').replace('SURVEYTOWER02','CENTRE01')
  .replace('<div class="tools">','<div class="tools"><a id="compare" href="compare.html">Compare</a>');
dest.write(head+JSON.stringify(scene).replaceAll('<','\\u003c')+';window.DATA.geometry="');
for await(const block of fs.createReadStream(out+'scene.bin.gz',{encoding:'base64'})){
  if(!dest.write(block))await new Promise(done=>dest.once('drain',done));
}
dest.end('"'+tail.replace('__APP__',()=>js.replaceAll('</script','<\\/script'))+
  '\n<!-- '+fs.readFileSync('../node_modules/three/LICENSE','utf8')+' -->\n');
await new Promise((resolve,reject)=>dest.on('finish',resolve).on('error',reject));
console.log('Open '+destination.slice(6)+'index.html');
