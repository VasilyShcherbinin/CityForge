import * as T from 'three';
import {facade} from './facade.js';
import {street} from './street.js';

import {detail,replaceFront} from './cut.mjs';

export function install(scene,maps,sites,builders){
  sites=sites.filter(site=>builders[site.key]);
  let count=0;
  for(const mesh of scene.children){
    if(!mesh.isMesh||mesh.isInstancedMesh||!detail.test(mesh.name))continue;
    const g=mesh.geometry,sphere=g.boundingSphere;
    const near=sites.filter(s=>sphere.distanceToPoint(new T.Vector3(s.e,s.ground,-s.n))<s.w+s.height+3);
    if(near.length)count+=replaceFront(g,near,mesh.name);
  }
  console.log('Centre · replaced '+count+' detail triangles');
  const groups=sites.map(site=>facade(site,maps,scene.background,builders[site.key]));
  scene.add(...groups);
  street(scene,maps);

  // Sample the actual opposite side of the street. Nearby shop windows share
  // a reflection probe. Each probe is rendered just once, on first approach.
  const pending=new Set(groups);
  return (renderer,eye)=>{
    for(const group of pending){
      if(group.position.distanceTo(eye)>34)continue;
      const target=new T.WebGLCubeRenderTarget(256);
      const probe=new T.CubeCamera(.25,280,target);
      probe.position.copy(group.position);
      probe.position.x+=2.3*sites[groups.indexOf(group)].v;
      probe.position.y+=3.2;
      const shadows=renderer.shadowMap.needsUpdate;
      renderer.shadowMap.needsUpdate=false;
      probe.update(renderer,scene);
      renderer.shadowMap.needsUpdate=shadows;
      for(const nearby of pending){
        if(nearby.position.distanceTo(group.position)>19)continue;
        for(const {material:m} of nearby.children){
          if(!m.userData.reflect)continue;
          m.envMap=target.texture;
          m.envMapIntensity*=2.4;
          m.needsUpdate=true;
        }
        pending.delete(nearby);
      }
    }
  };
}
