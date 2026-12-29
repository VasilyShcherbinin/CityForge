import {build} from 'esbuild';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
const here=path.dirname(fileURLToPath(import.meta.url));
const run=path.resolve(process.argv[2]);
const read=file=>JSON.parse(fs.readFileSync(file));
const sha=buf=>createHash('sha256').update(buf).digest('hex');
const release=read(path.join(run,'last_valid.json'));
const folder=path.join(run,'attempts',release.attempt_id);
const load=(file,digest)=>{
 const buf=fs.readFileSync(path.join(folder,file));
 if(sha(buf)!==digest)throw Error('Digest mismatch for '+file);
 return buf;
};
const report=JSON.parse(load('render/render.json',release.render_hash));
const record=JSON.parse(load('build/record.json',release.record_hash));
const manifest=JSON.parse(load('build/manifest.json',record.outputs.find(x=>x.id==='manifest').digest));
const glb=load('build/asset.glb',report.glb_hash);
const views=Object.fromEntries(report.views.map(v=>[v.id,load('render/'+v.path,v.digest).toString('base64')]));
const tree=new Map(manifest.nodes.map(n=>[n.id,n]));
const levels={};
for(const n of tree.values()){
 for(const id of n.mesh_ids){
   let owner=tree.get(n.parent_id);
   levels[id]=owner.kind==='roof'?3:Number(tree.get(owner.parent_id).parent_id.slice(1));
 }
}
const js=(await build({entryPoints:[path.join(here,'view.js')],bundle:true,write:false,minify:true,legalComments:'inline'})).outputFiles[0].text;
const data=JSON.stringify({views,glb:glb.toString('base64'),levels});
const license=fs.readFileSync(path.join(here,'node_modules/three/LICENSE'),'utf8');
const output=fs.readFileSync(path.join(here,'template.html'),'utf8')
.replace('__DATA__',()=>data).replace('__APP__',()=>js.replaceAll('</script','<\\/script'));
fs.writeFileSync(path.join(here,'index.html'),output+'\n<!-- '+license+' -->\n');
fs.writeFileSync(path.join(here,'asset.glb'),glb);
fs.writeFileSync(path.join(here,'manifest.json'),JSON.stringify({...manifest,glb_path:'asset.glb'},null,2));
