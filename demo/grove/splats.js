import * as T from 'three';

// A calibrated render supplies radiance. The matching mesh depth pass supplies
// metric positions and tangent planes. No sky samples or image-aligned cards.
const point=([x,y,z])=>new T.Vector3(x,z,-y);
const depthMaterial=new T.ShaderMaterial({
  side:T.DoubleSide,
  vertexShader:`
    varying vec3 site;
    varying float depth;
    void main(){
      vec4 p=vec4(position,1.);
      #ifdef USE_INSTANCING
        p=instanceMatrix*p;
      #endif
      site=(modelMatrix*p).xyz;
      vec4 eye=modelViewMatrix*p;
      depth=-eye.z;
      gl_Position=projectionMatrix*eye;
    }`,
  fragmentShader:`
    varying vec3 site;
    varying float depth;
    void main(){
      gl_FragColor=vec4(normalize(cross(dFdx(site),dFdy(site))),depth);
    }`
});

function sample(renderer,scene,pose,image,width,localOnly){
  const aspect=pose.size[0]/pose.size[1], height=Math.round(width/aspect);
  const focal=width/(2*Math.tan(T.MathUtils.degToRad(pose.fov/2)));
  const camera=new T.PerspectiveCamera(T.MathUtils.radToDeg(2*Math.atan(height/(2*focal))),width/height,.12,440);
  camera.position.copy(point(pose.eye));
  camera.lookAt(point(pose.target));
  const target=new T.WebGLRenderTarget(width,height,{type:T.FloatType});
  const pixels=new Float32Array(width*height*4);
  const bg=scene.background;
  try{
    scene.background=null;
    scene.overrideMaterial=depthMaterial;
    renderer.setRenderTarget(target);
    renderer.render(scene,camera);
    renderer.readRenderTargetPixels(target,0,0,width,height,pixels);
  }finally{
    renderer.setRenderTarget(null);
    scene.overrideMaterial=null;
    scene.background=bg;
    target.dispose();
  }

  const canvas=document.createElement('canvas');
  canvas.width=width; canvas.height=height;
  const ctx=canvas.getContext('2d');
  ctx.imageSmoothingQuality='high';
  ctx.drawImage(image,0,0,width,height);
  const rgb=ctx.getImageData(0,0,width,height).data;
  const east=new T.Vector3(1,0,0);
  const center=new T.Vector3(),view=new T.Vector3(),n=new T.Vector3(),u=new T.Vector3(),v=new T.Vector3();
  // Four RGBA texels per splat. Columns hold location/opacity, two principal
  // axes scaled by standard deviation, surface normal and display RGB.
  const buf=new Float32Array(width*height*16);
  let j=0;
  for(let y=1;y<height-1;y++)for(let x=1;x<width-1;x++){
    const i=4*(x+y*width),d=pixels[i+3];
    if(!(d>.6 && d<355))continue;
    const step=d/focal;
    center.set((x+.5-width*.5)*step,(y+.5-height*.5)*step,-d).applyMatrix4(camera.matrixWorld);
    if(localOnly && (center.x < -1227 || center.x > -1194 || center.z < -1424 || center.z > -1356 || center.y<14))continue;
    // A historic capture cannot supply colour for a rebuilt shop or its signs.
    if(window.installCentre && window.DATA.fronts.some(s=>
      Math.abs(center.x-s.e)<6 && Math.abs(center.z+s.n+s.v*s.w/2)<s.w/2+1))continue;
    // Reject samples straddling depth breaks so foreground colour does not
    // get baked into the surfaces behind trees, windows or roof edges.
    const jump=Math.max(Math.abs(pixels[i-1]-d),Math.abs(pixels[i+7]-d),
       Math.abs(pixels[i+3-width*4]-d),Math.abs(pixels[i+3+width*4]-d));
    if(jump>step*4.2)continue;
    n.fromArray(pixels,i);
    view.subVectors(camera.position,center).normalize();
    const facing=n.dot(view);
    if(!(facing>.21))continue;
    u.crossVectors(n,view);
    if(u.lengthSq()<1e-8)u.crossVectors(n,Math.abs(n.y)>.9?east:camera.up);
    u.normalize();
    v.crossVectors(n,u);
    const radius=.66*step;
    u.multiplyScalar(radius);
    v.multiplyScalar(radius/Math.max(.35,facing));
    const k=4*(x+(height-y-1)*width);
    center.toArray(buf,j);
    // Feather calibration edges and distant surfaces instead of cutting
    // abruptly to base materials in a wider viewport.
    const edge=Math.min(x,width-1-x,y,height-1-y);
    const fade=T.MathUtils.smoothstep(edge,0,width*.12)*(1-T.MathUtils.smoothstep(d,315,355));
    buf[j+3]=(localOnly ? .135 : .54)*fade*Math.min(1,(facing-.21)*3.6);
    u.toArray(buf,j+4); buf[j+7]=rgb[k]/255;
    v.toArray(buf,j+8); buf[j+11]=rgb[k+1]/255;
    n.toArray(buf,j+12); buf[j+15]=rgb[k+2]/255;
    j+=16;
  }
  return buf.slice(0,j);
}

const vertexShader=`
  uniform sampler2D field;
  uniform vec2 resolution;
  attribute float order;
  varying vec2 offset;
  varying vec4 tint;
  void main(){
    int id=int(order);
    ivec2 ij=ivec2(4*(id%512),id/512);
    vec4 p=texelFetch(field,ij,0);
    vec4 a=texelFetch(field,ij+ivec2(1,0),0);
    vec4 b=texelFetch(field,ij+ivec2(2,0),0);
    vec4 n=texelFetch(field,ij+ivec2(3,0),0);
    vec3 eye=(viewMatrix*vec4(p.xyz,1.)).xyz;
    vec3 normalEye=mat3(viewMatrix)*n.xyz;
    float facing=dot(normalEye,-normalize(eye));
    if(eye.z>=-.12 || facing<.06){
      gl_Position=vec4(2.,2.,2.,1.);
      return;
    }
    // Project the 3D covariance R diag(scale^2) R^T through the perspective
    // Jacobian. Cholesky gives a screen-space ellipse without eigenvector flips.
    float sigma=length(a.xyz);
    mat3 basis=mat3(viewMatrix)*mat3(a.xyz,b.xyz,n.xyz*sigma*.10);
    vec2 focal=vec2(projectionMatrix[0][0],projectionMatrix[1][1])*resolution*.5;
    vec3 dx=(vec3(1.,0.,-eye.x/eye.z)*basis)*(focal.x/-eye.z);
    vec3 dy=(vec3(0.,1.,-eye.y/eye.z)*basis)*(focal.y/-eye.z);
    float xx=dot(dx,dx),yy=dot(dy,dy),xy=dot(dx,dy);
    float l00=sqrt(xx+.16),l10=xy/l00,l11=sqrt(max(.01,yy+.16-l10*l10));
    offset=position.xy*2.65;
    vec2 delta=mat2(l00,l10,0.,l11)*offset;
    // Interpolate depth over the tangent plane and allow sub-pixel error.
    vec3 ray=eye+vec3(delta*(-eye.z)/focal,0.);
    float along=dot(eye,normalEye)/min(-.00001,dot(ray,normalEye));
    vec3 hit=ray*clamp(along,.96,1.04);
    hit*=1.-min(.004,(.002+sigma*.27)/-hit.z);
    gl_Position=projectionMatrix*vec4(hit,1.);
    float aa=sqrt(max(0.,xx*yy-xy*xy))/(l00*l11);
    // Avoid magnifying sparse, low-resolution samples across fine features.
    aa*=1.-smoothstep(3.,10.,min(l00,l11));
    tint=vec4(a.w,b.w,n.w,p.w*aa*smoothstep(.06,.36,facing));
  }`;

const fragmentShader=`
  varying vec2 offset;
  varying vec4 tint;
  uniform float strength;
  void main(){
    float alpha=exp(-.5*dot(offset,offset))*tint.a*strength;
    if(alpha<.004)discard;
    gl_FragColor=vec4(tint.rgb,alpha);
  }`;

function cloud(parts){
  const count=parts.reduce((n,a)=>n+a.length/16,0);
  if(!count)throw Error('No visible Gaussian samples');
  const height=Math.ceil(count/512);
  const data=new Float32Array(height*2048*4);
  let cursor=0;
  for(const part of parts){data.set(part,cursor);cursor+=part.length;}
  const texture=new T.DataTexture(data,2048,height,T.RGBAFormat,T.FloatType);
  texture.needsUpdate=true;
  const uniforms={field:{value:texture},resolution:{value:new T.Vector2()},strength:{value:1}};
  const material=new T.ShaderMaterial({uniforms,vertexShader,fragmentShader,
    transparent:true,depthWrite:false,toneMapped:false,forceSinglePass:true});
  const geometry=new T.InstancedBufferGeometry();
  geometry.setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));
  geometry.setIndex([0,1,2,0,2,3]);
  const order=new T.InstancedBufferAttribute(new Float32Array(count),1).setUsage(T.DynamicDrawUsage);
  geometry.setAttribute('order',order);
  geometry.instanceCount=count;
  const mesh=new T.Mesh(geometry,material);
  mesh.frustumCulled=false;
  mesh.renderOrder=3;
  // Back-to-front counting sort. Translation alone leaves the order unchanged.
  const bins=new Uint32Array(65536),keys=new Uint16Array(count);
  const last=new T.Vector3(),axis=new T.Vector3(),depth=new Float32Array(count);
  function update(renderer,camera,strength){
    renderer.getDrawingBufferSize(uniforms.resolution.value);
    uniforms.strength.value=strength;
    mesh.visible=strength>0;
    camera.getWorldDirection(axis);
    if(!mesh.visible || axis.distanceToSquared(last)<1e-8)return;
    last.copy(axis);
    let lo=Infinity,hi=-Infinity;
    for(let i=0,j=0;i<count;i++,j+=16){
      depth[i]=data[j]*axis.x+data[j+1]*axis.y+data[j+2]*axis.z;
      lo=Math.min(lo,depth[i]);hi=Math.max(hi,depth[i]);
    }
    bins.fill(0);
    const scale=65535/Math.max(.001,hi-lo);
    for(let i=0;i<count;i++){keys[i]=(hi-depth[i])*scale;bins[keys[i]]++;}
    for(let i=0,sum=0;i<bins.length;i++){const n=bins[i];bins[i]=sum;sum+=n;}
    for(let i=0;i<count;i++)order.array[bins[keys[i]]++]=i;
    order.needsUpdate=true;
  }
  return {mesh,count,update,ply:()=>ply(data,count),dispose(){
    mesh.removeFromParent();texture.dispose();geometry.dispose();material.dispose();
  }};
}

// Degree-zero 3DGS PLY in the viewer's east/up/south frame. Scale is log
// sigma, opacity is a logit, rotations are scalar-first unit quaternions.
function ply(data,count){
  const fields='x y z nx ny nz f_dc_0 f_dc_1 f_dc_2 opacity scale_0 scale_1 scale_2 rot_0 rot_1 rot_2 rot_3'.split(' ');
  const header=['ply','format binary_little_endian 1.0','element vertex '+count,
    ...fields.map(key=>'property float '+key),'end_header',''].join('\n');
  const rows=new Float32Array(count*fields.length);
  const u=new T.Vector3(),v=new T.Vector3(),n=new T.Vector3(),q=new T.Quaternion(),m=new T.Matrix4();
  for(let i=0,j=0;i<count;i++,j+=16){
    const k=i*fields.length;
    u.fromArray(data,j+4);v.fromArray(data,j+8);n.fromArray(data,j+12);
    rows.set(data.subarray(j,j+3),k); n.toArray(rows,k+3);
    for(let b=0;b<3;b++)rows[k+6+b]=(data[j+7+4*b]-.5)/.28209479177387814;
    const alpha=T.MathUtils.clamp(data[j+3],.001,.999);
    rows[k+9]=Math.log(alpha/(1-alpha));
    rows[k+10]=Math.log(u.length()); rows[k+11]=Math.log(v.length());
    rows[k+12]=Math.log(.1*u.length());
    q.setFromRotationMatrix(m.makeBasis(u.normalize(),v.normalize(),n)).normalize();
    rows[k+13]=q.w;rows[k+14]=q.x;rows[k+15]=q.y;rows[k+16]=q.z;
  }
  return new Blob([header,rows],{type:'application/octet-stream'});
}

export function splatLayer(renderer,scene,instances,queue,eye){
  const $=s=>document.querySelector(s);
  const status=$('#status'),save=$('#ply'),toggle=$('#splats'),strength=$('#strength');
  let current,selected,epoch=0;
  const sideViews=new Map();
  function state(key,label){
    status.dataset.state=key;
    status.textContent=label;
    save.disabled=key!=='ready';
    toggle.disabled=strength.disabled=key==='unavailable';
  }
  async function select(pose){
    const token=++epoch;
    if(selected===pose && current)return;
    current?.dispose();current=null;
    selected=pose;
    if(!pose.capture || !renderer.extensions.has('EXT_color_buffer_float')){
      state('unavailable',pose.capture?'Float rendering unavailable · materials only':'No matched capture · materials only');
      return;
    }
    state('loading','Fitting surface Gaussians…');
    try{
      const tower=pose.source==='SurveyTower02';
      const extra=tower?window.DATA.poses.filter(p=>['Dial','Level','North','South','Havelock'].includes(p.name)&&p!==pose):[];
      const sources=[pose,...extra.filter(p=>!sideViews.has(p.name))];
      const images=await Promise.all(sources.map(async p=>{
        const img=new Image();img.src=p.capture;await img.decode();return img;
      }));
      if(epoch!==token)return;
      let primary;
      try{
        for(const [i,source] of sources.entries()){
          instances(point(source.eye));
          const values=sample(renderer,scene,source,images[i],i?384:864,i!==0);
          if(i)sideViews.set(source.name,values);else primary=values;
        }
      }finally{
        instances(eye);
        renderer.shadowMap.needsUpdate=true;
      }
      current=cloud([primary,...extra.map(p=>sideViews.get(p.name))]);
      scene.add(current.mesh);
      state('ready',current.count.toLocaleString('en-GB')+' splats · '+(extra.length+1)+' matched '+(tower?'views':'view'));
      queue();
    }catch(error){
      console.error(error);
      state('error','Cannot fit splats · '+error.message);
    }
  }
  save.onclick=()=>{
    const link=document.createElement('a');
    link.href=URL.createObjectURL(current.ply());
    link.download='SurveyTower02-'+selected.name+'.ply';
    link.click();setTimeout(()=>URL.revokeObjectURL(link.href),5000);
  };
  toggle.onchange=strength.oninput=queue;
  return {select,update(camera){current?.update(renderer,camera,toggle.checked?Number(strength.value)/100:0);}};
}
