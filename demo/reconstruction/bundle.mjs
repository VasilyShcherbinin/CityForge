import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {build} from 'esbuild';
import {fileURLToPath} from 'node:url';

process.chdir(fileURLToPath(new URL('.', import.meta.url)));
const data={};
for(const id of ['st_marys','bargate']){
 const report=JSON.parse(fs.readFileSync(id+'/report.json'));
 const read=(file,digest)=>{
  const bytes=fs.readFileSync(id+'/'+file);
  if(createHash('sha256').update(bytes).digest('hex')!==digest)throw Error('Stale '+file);
  return bytes;
 };
 if(report.site!==id || report.errors)throw Error('Invalid draft');
 data[id]={report,glb:read('draft.glb',report.glb_sha256).toString('base64'),cells:JSON.parse(read('cells.json',report.cells_sha256))};
}
const js=(await build({absWorkingDir:process.cwd(),entryPoints:['view.js'],bundle:true,write:false,minify:true,legalComments:'inline'})).outputFiles[0].text;
const html=fs.readFileSync('page.html','utf8').replace('__DATA__',()=>JSON.stringify(data).replaceAll('<','\\u003c')).replace('__APP__',()=>js.replaceAll('</script','<\\/script'));
fs.writeFileSync('index.html',html+'\n<!-- '+fs.readFileSync('../node_modules/three/LICENSE','utf8')+' -->\n');
