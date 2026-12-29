import fs from 'node:fs';
import path from 'node:path';
import {execFileSync} from 'node:child_process';
import {build} from 'esbuild';
import {fileURLToPath} from 'node:url';
const root=path.resolve(process.argv[2]);
const read=f=>fs.readFileSync(f,'utf8');
const data={};
for(const id of ['guildhall','st_marys','reference_building']){
 const dir=path.join(root,id);
 const report=JSON.parse(execFileSync('.venv/bin/cityforge',['inspect','--run',dir]));
 if(report.fixture!==id)throw Error('wrong scene');
 data[id]={report,glb:fs.readFileSync(path.join(dir,'scene/asset.glb')).toString('base64')};
}
data.lidar=JSON.parse(execFileSync('.venv/bin/python',['-c',`
from PIL import Image
import numpy as np, json
a,b=[np.array(Image.open('studies/southampton-evidence/'+key+'.tif')) for key in ('dsm','dtm')]
assert a.shape==b.shape==(70,90) and np.isfinite(a-b).all()
print(json.dumps(np.rint(100*(a-b)).astype(int).tolist()))
`]));
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const js=(await build({absWorkingDir:process.cwd(),entryPoints:['view.js'],bundle:true,write:false,minify:true,legalComments:'inline'})).outputFiles[0].text;
const html=read('page.html').replace('__DATA__',()=>JSON.stringify(data)).replace('__APP__',()=>js.replaceAll('</script','<\\/script'));
fs.writeFileSync('index.html',html+'\n<!-- '+read('../node_modules/three/LICENSE')+' -->\n');
