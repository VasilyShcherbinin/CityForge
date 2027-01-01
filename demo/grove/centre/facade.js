import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {scanned} from '../materials.js';

// Local facade coordinates are in metres, x to the viewer's right, y up and z
// towards the street. Keep the small details in local space to avoid rounding.
export function facade(site,maps,sky,build){
  const {e,n,u,v,w,ground,key}=site;
  const group=new T.Group();
  group.name=key;
  group.position.set(e,ground,-n);
  group.rotation.y=Math.atan2(v,u);
  const batches=new Map(),materials=new Map();
  function material(key){
    if(materials.has(key))return materials.get(key);
    let mat;
    const [name,tint]=String(key).split(':');
    if(name==='brick'||name==='stone'){
      const role=name==='stone'?'ashlar':'brick';
      mat=scanned(role,maps[role]);
      mat.color.set(tint||(name==='stone'?'#c7bca5':'#995b42'));
    }else{
      const glass=name==='glass'||name==='darkGlass';
      const palette={metal:'#565b5b',wood:'#70432b',glass:'#334750',darkGlass:'#14242c'};
      const metal=name==='metal';
      mat=new T.MeshStandardMaterial({
        color:tint||palette[name]||key,side:T.DoubleSide,roughness:glass?.115:metal?.39:.76,
        metalness:glass?.24:metal?.52:0,envMap:glass||metal?sky:null,
        envMapIntensity:name==='glass'?.64:name==='darkGlass'?.29:.45
      });
      if(glass)mat.userData.reflect=true;
    }
    materials.set(key,mat);
    return mat;
  }
  function add(geometry,colour){
    const g=geometry.index?geometry.toNonIndexed():geometry;
    const mat=material(colour);
    const {position:p,normal}=g.attributes;
    if(mat.vertexColors){
      const period=mat.map===maps.brick[0]?3:2;
      const uv=[],white=[];
      for(let i=0;i<p.count;i++){
        const side=Math.abs(normal.getX(i))>.7,top=Math.abs(normal.getY(i))>.7;
        uv.push((side?p.getZ(i):p.getX(i))/period,(top?p.getZ(i):p.getY(i))/period);
        white.push(1,1,1);
      }
      g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
      g.setAttribute('color',new T.Float32BufferAttribute(white,3));
    }else g.deleteAttribute('uv');
    if(!batches.has(mat))batches.set(mat,[]);
    batches.get(mat).push(g);
  }
  function box(x,y,z,width,height,depth,mat){
    add(new T.BoxGeometry(width,height,depth).translate(x,y,z),mat);
  }
  function rod(x1,y1,z1,x2,y2,z2,radius,mat){
    const delta=new T.Vector3(x2-x1,y2-y1,z2-z1);
    const geo=new T.CylinderGeometry(radius,radius,delta.length(),10);
    geo.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),delta.normalize()));
    add(geo.translate((x1+x2)/2,(y1+y2)/2,(z1+z2)/2),mat);
  }
  function panel(points,mat){
    const geom=new T.BufferGeometry(),vertices=[];
    for(let i=2;i<points.length;i++)vertices.push(...points[0],...points[i-1],...points[i]);
    geom.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
    geom.computeVertexNormals();
    add(geom,mat);
  }
  function text(value,x,y,z,width,height,colour,options={}){
    const canvas=document.createElement('canvas');
    canvas.width=Math.min(2048,Math.max(192,Math.ceil(width*340)));
    canvas.height=Math.min(512,Math.max(80,Math.ceil(height*340)));
    const ctx=canvas.getContext('2d');
    ctx.font=(options.italic?'italic ':'')+(options.weight||700)+' 100px '+(options.font||'Arial, sans-serif');
    const m=ctx.measureText(value);
    const dx=m.actualBoundingBoxLeft+m.actualBoundingBoxRight;
    const dy=m.actualBoundingBoxAscent+m.actualBoundingBoxDescent;
    ctx.scale(canvas.width/(dx+4),canvas.height/(dy+4));
    ctx.fillStyle=colour;
    ctx.fillText(value,m.actualBoundingBoxLeft+2,m.actualBoundingBoxAscent+2);
    const map=new T.CanvasTexture(canvas);
    map.colorSpace=T.SRGBColorSpace;
    map.anisotropy=8;
    const mat=new T.MeshStandardMaterial({map,transparent:true,depthWrite:false,side:T.DoubleSide,
      roughness:.72,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});
    const mesh=new T.Mesh(new T.PlaneGeometry(width,height),mat);
    mesh.position.set(x,y,z);
    mesh.rotation.y=options.yaw||0;
    mesh.receiveShadow=true;
    group.add(mesh);
    return mesh;
  }
  build({w,box,rod,panel,text});
  for(const [mat,geos] of batches){
    const geometry=mergeGeometries(geos);
    geometry.computeBoundingSphere();
    if(!Number.isFinite(geometry.boundingSphere.radius))throw Error('Invalid geometry '+key);
    const mesh=new T.Mesh(geometry,mat);
    mesh.castShadow=mesh.receiveShadow=true;
    group.add(mesh);
  }
  return group;
}
