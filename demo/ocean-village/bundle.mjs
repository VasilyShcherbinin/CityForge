import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {gzipSync} from 'node:zlib';
import {build} from 'esbuild';
import {fileURLToPath} from 'node:url';

let root=path.resolve(process.argv[2]);
process.chdir(fileURLToPath(new URL('.',import.meta.url)));
const readReport=()=>JSON.parse(fs.readFileSync(path.join(root,'report.json'),'utf8'));
let report=readReport();
// Keep the expanded map when rebuilding from a new marina inspection run.
if(!report.extension&&!process.argv.includes('--marina-only')){
  const output=path.join(root,'waterfront');
  const python=process.env.PYTHON||path.resolve('../../.venv/bin/python');
  execFileSync(python,['-m','cityforge.ocean.itchen',root,'--out',output],{cwd:'../..',stdio:'inherit'});
  root=output;
  report=readReport();
}
const asset=fs.readFileSync(path.join(root,'model.glb'));
if(asset.toString('ascii',0,4)!=='glTF' || createHash('sha256').update(asset).digest('hex')!==report.glb_sha256)throw Error('Model and report do not match');
if(!Array.isArray(report.buildings)||!Number.isInteger(report.boats)||!Number.isInteger(report.piers))throw Error('Missing district counts');
const batch=JSON.parse(fs.readFileSync('../../studies/ocean-village/batch.json','utf8'));
const marina=report.marina_sha256??report.glb_sha256;
const records=report.buildings.concat(report.extension||[]);
const data={terrain:report.terrain,flat:report.flat_sha256,bounds:report.bounds,batch:batch.revision===marina?batch:null,records,hash:report.glb_sha256,marina,originalCount:report.buildings.length,buildings:records.length,boats:report.boats,piers:report.piers,model:gzipSync(asset).toString('base64')};
if(data.batch){
  data.photos={};
  for(const name of ['cinema','campus','towers','savannah','admirals','quay']){
    data.photos[name]=['before/',''].map(dir=>'data:image/jpeg;base64,'+fs.readFileSync(dir+name+'.jpg').toString('base64'));
  }
}
const folder='../../studies/ocean-village/photos/';
const snapshot=JSON.parse(fs.readFileSync(folder+'results.json','utf8'));
if(snapshot.glb_sha256===marina){
  const frames=JSON.parse(fs.readFileSync('benchmark/frames.json','utf8'));
  function verified(file,hash){
    const bytes=fs.readFileSync(file);
    if(createHash('sha256').update(bytes).digest('hex')!==hash)throw Error('Stale evidence '+file);
    return 'data:image/jpeg;base64,'+bytes.toString('base64');
  }
  if(frames.model!==marina||frames.cameras!==snapshot.cameras_sha256)throw Error('Stale survey renders');
  verified(folder+'cameras.json',frames.cameras);
  data.checks=snapshot.checks;
  const rebuild=JSON.parse(fs.readFileSync(folder+'rebuild.json','utf8'));
  const prior=JSON.parse(fs.readFileSync('generic/frames.json','utf8'));
  const angles=JSON.parse(fs.readFileSync('angles/frames.json','utf8'));
  if(prior.model!==rebuild.previous||prior.cameras!==frames.cameras||
     angles.model!==marina||rebuild.revision!==marina)throw Error('Stale comparison frames');
  verified(folder+'angles.json',angles.cameras);
  const loadFrames=(dir,model,cameras)=>{
    const index=JSON.parse(fs.readFileSync(dir+'/frames.json','utf8'));
    if(index.model!==model)throw Error('Stale model '+dir);
    verified(folder+cameras+'.json',index.cameras);
    return key=>verified(dir+'/'+key+'.jpg',index.frames[key]);
  };
  const older=loadFrames('prior',batch.previous,'cameras');
  const before=loadFrames('earlier',batch.previous,'streets');
  const after=loadFrames('streets',marina,'streets');
  data.tour=JSON.parse(fs.readFileSync(folder+'tour.json','utf8'));
  const poses=JSON.parse(fs.readFileSync(folder+'streets.json','utf8'));
  for(const [key,item] of Object.entries(data.tour)){
    if(!data.checks[item.id]||!item.url.startsWith('https://'))throw Error('Invalid tour entry '+key);
    item.before=before(key);
    item.render=after(key);
    item.pose=poses[key];
  }
  if(report.extension && report.prior_sha256){
    const oldCity=loadFrames('original',report.prior_sha256,'city');
    const previous='e6d86593d03eda427956f9290ee88840add58f3f2121159cc2f8f025f18fb8ea';
    const firstCity=loadFrames('city',previous,'city');
    const newCity=loadFrames('rechecked',data.flat??data.hash,'city');
    const firstExtra=loadFrames('precheck',previous,'facades');
    const newExtra=loadFrames('postcheck',data.flat??data.hash,'facades');
    const read=file=>JSON.parse(fs.readFileSync(folder+file,'utf8'));
    const photos=read('city/checks.json');
    const titles=new Map(read('commons.json').map(([id,title])=>[id,title]));
    data.leads=read('shortlist.json');
    for(const pages of Object.values(data.leads))for(const page of pages){
      page.title=titles.get(page.page);
      if(!page.title)throw Error('Unknown photo page '+page.page);
    }
    const matched=read('matched.json');
    const firstMatch=loadFrames('unmatched',previous,'matched');
    const lastMatch=loadFrames('matched',data.flat??data.hash,'matched');
    const extra={...read('facades.json'),...matched};
    data.deferred=read('deferred.json');
    const cameras=JSON.parse(fs.readFileSync(folder+'city.json','utf8'));
    const city=JSON.parse(fs.readFileSync(folder+'city-tour.json','utf8'));
    const rowsById=new Map(records.map(r=>[r.id,r]));
    for(const [key,{id,title}] of Object.entries(extra))city[key]={id,title};
    for(const row of records){
      if(!row.evidence)continue;
      data.checks[row.id]={...data.checks[row.id],evidence:row.evidence,
        route:row.model,updated:true,before:row.before?.median};
    }
    for(const [key,item] of Object.entries(city)){
      const spec=photos[item.id],pose=extra[key]||cameras[key];
      const evidence=spec&&read(spec.source)[item.id];
      const url=evidence?.url||item.url;
      if(!data.checks[item.id]||!pose||data.tour[key]||!url.startsWith('https://'))throw Error('Invalid city entry '+key);
      const reference=spec?.reference;
      if(spec){
        if(spec.key!==key||!evidence)throw Error('Invalid review '+key);
        const review=data.checks[item.id];
        review.reviewed=true;
        review.photoBaseline=spec.before;
        review.worse=Math.round(rowsById.get(item.id).fit.median*100)-Math.round(spec.before*100)>50;
        review.route='Photo-guided revision';
        if(reference)reference.image=verified(folder+reference.file,reference.sha256);
      }
      const before=matched[key]?firstMatch(key):extra[key]?firstExtra(key):spec?firstCity(key):oldCity(key);
      data.tour[key]={...item,url,city:true,before,render:matched[key]?lastMatch(key):extra[key]?newExtra(key):newCity(key),pose,
        reference,evidence,previous:spec?.before,original:!extra[key]&&spec?oldCity(key):null};
    }
    if(Object.values(data.tour).filter(v=>v.evidence).length!==Object.keys(photos).length)throw Error('Unlinked photo check');
  }
  for(const [id,{photo}] of Object.entries(data.checks)){
    if(!photo)continue;
    const item=rebuild.buildings[id];
    if(item?.angle){
      photo.change=item;
      photo.before=verified('generic/'+photo.camera+'.jpg',prior.frames[photo.camera]);
      photo.detail=verified('angles/'+item.angle+'.jpg',angles.frames[item.angle]);
    }else{
      photo.before=older(photo.camera);
    }
    photo.pose=JSON.parse(fs.readFileSync(folder+'cameras.json','utf8'))[photo.camera];
    photo.image=verified(folder+photo.file,photo.sha256);
    photo.render=verified('benchmark/'+photo.camera+'.jpg',frames.frames[photo.camera]);
  }
}
const js=(await build({absWorkingDir:process.cwd(),entryPoints:['view.js'],bundle:true,write:false,minify:true,legalComments:'inline'})).outputFiles[0].text;
const html=fs.readFileSync('page.html','utf8')
  .replace('__DATA__',()=>JSON.stringify(data).replaceAll('<','\\u003c'))
  .replace('__APP__',()=>js.replaceAll('</script','<\\/script'));
fs.writeFileSync('index.html',html+'\n<!-- '+fs.readFileSync('../node_modules/three/LICENSE','utf8')+' -->\n');
