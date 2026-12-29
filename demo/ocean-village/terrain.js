import * as T from 'three';

// The same NW–SE split as the exported ground triangles. Only sample on land.
export function elevation(grid,x,y){
  if(!grid)return 2.6;
  const {cm,west,north,step}=grid;
  const u=T.MathUtils.clamp((x-west)/step,0,cm[0].length-1);
  const v=T.MathUtils.clamp((north-y)/step,0,cm.length-1);
  const i=Math.min(Math.floor(u),cm[0].length-2),j=Math.min(Math.floor(v),cm.length-2);
  const a=u-i,b=v-j;
  return ((1-Math.max(a,b))*cm[j][i]+Math.min(a,b)*cm[j+1][i+1]
    +Math.max(a-b,0)*cm[j][i+1]+Math.max(b-a,0)*cm[j+1][i])/100;
}

export function relief(district,renderer,requestDraw){
  const button=document.getElementById('relief'),legend=document.getElementById('altitude');
  const land=district.getObjectByName('Land');
  if(!land)return ()=>{};
  const material=land.material;
  const colors=['#528f86','#a5c494','#e1db9e','#d99564','#935357'];
  const ramp=new T.ShaderMaterial({
    uniforms:{stops:{value:colors.map(c=>new T.Color(c))}},
    vertexShader:`varying vec3 p;
      void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`varying vec3 p;
      uniform vec3 stops[5];
      void main(){
        float a=clamp(p.y*.125,0.,3.999);
        int k=int(a);
        vec3 base=mix(stops[k],stops[k+1],fract(a));
        vec3 n=normalize(cross(dFdx(p),dFdy(p)));
        float shade=clamp(dot(n,normalize(vec3(-.8,.7,-.4)))+.42,.58,1.2);
        float stepHeight=p.y/5.;
        float dist=abs(fract(stepHeight+.5)-.5);
        float line=1.-smoothstep(0.,max(.003,fwidth(stepHeight)),dist);
        gl_FragColor=vec4(base*shade*(1.-.44*line),1.);
        #include <colorspace_fragment>
      }`
  });
  const roads=new T.MeshBasicMaterial({color:0x364949,transparent:true,opacity:.32});
  const road=district.getObjectByName('Roads'),asphalt=road.material;
  const hidden=[];
  district.traverse(m=>{
    if(m.isMesh&&!['Land','Roads','Water','Quays','Itchen_Bridge','Itchen_Piers'].includes(m.name))hidden.push(m);
  });
  let enabled=false;
  const set=on=>{
    if(on===enabled)return;
    enabled=on;
    button.setAttribute('aria-pressed',String(on));
    legend.hidden=!on;
    if(on)document.getElementById('reading').textContent='Select land to read its height';
    land.material=on?ramp:material;
    road.material=on?roads:asphalt;
    for(const m of hidden){
      if(on)m.userData.wasVisible=m.visible;
      m.visible=on?false:m.userData.wasVisible;
    }
    document.getElementById('boats').disabled=on;
    renderer.shadowMap.needsUpdate=true;
    requestDraw();
  };
  button.hidden=false;
  button.onclick=()=>set(!enabled);
  return set;
}
