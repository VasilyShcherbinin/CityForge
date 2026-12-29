import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {build} from 'esbuild';
import {fileURLToPath} from 'node:url';
const root=path.resolve(process.argv[2]);
process.chdir(fileURLToPath(new URL('.', import.meta.url)));
const data={};
function asset(dir,file,hash){
 const bytes=fs.readFileSync(path.join(dir,file));
 if(createHash('sha256').update(bytes).digest('hex')!==hash)throw Error('Stale '+file);
 return bytes.toString('base64');
}
for(const id of ['st_marys','bargate']){
 const dir=path.join(root,id), draft='../reconstruction/'+id;
 const report=JSON.parse(fs.readFileSync(dir+'/report.json'));
 const raw=JSON.parse(fs.readFileSync(draft+'/report.json'));
 if(report.site!==id || report.errors || raw.cells_sha256!==report.diagnostics.cells_sha256 ||
 Object.entries(report.controls.values).some(([k,v])=>v!==report.params[k]))throw Error('Expected unedited verified fit');
 data[id]={report,credit:raw.credit,model:asset(dir,'model.glb',report.glb_sha256),draft:asset(draft,'draft.glb',raw.glb_sha256)};
 fs.writeFileSync(id+'.json',JSON.stringify(report,null,2)+'\n');
}
const js=(await build({absWorkingDir:process.cwd(),entryPoints:['view.js'],bundle:true,write:false,minify:true,legalComments:'inline'})).outputFiles[0].text;
const html=fs.readFileSync('page.html','utf8').replace('__DATA__',()=>JSON.stringify(data).replaceAll('<','\\u003c')).replace('__APP__',()=>js.replaceAll('</script','<\\/script'));
fs.writeFileSync('index.html',html+'\n<!-- '+fs.readFileSync('../node_modules/three/LICENSE','utf8')+' -->\n');
