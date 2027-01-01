import * as T from 'three';
import {finish} from '../ocean-village/surfaces.js';
import {roles} from '../ocean-village/textures.mjs';

const calibration={
  // Mean linear albedo, normal strength, roughness slope and offset.
  brick:[[.415,.176,.087],.82,.84,.065],
  ashlar:[[.694,.456,.268],3.1,.57,.455],
  paving:[[.218,.177,.134],1.14,.79,.04],
  bark:[[.0993,.0683,.0486],.75,1,0],
};

export async function loadScans({scans:sources,land,bounds}){
  const loader=new T.TextureLoader(), maps={};
  await Promise.all(Object.entries(sources).map(async ([role,urls])=>{
    const pair=await Promise.all(urls.map(url=>loader.loadAsync(url)));
    pair[0].colorSpace=T.SRGBColorSpace;
    for(const map of pair){
      map.wrapS=map.wrapT=T.RepeatWrapping;
      map.anisotropy=4;
    }
    maps[role]=pair;
  }));
  maps.land=await loader.loadAsync(land);
  maps.bounds=new T.Vector4(...bounds);
  return maps;
}

export function scanned(role,[map,normalMap]){
  const [mean,strength,slope,bias]=calibration[role];
  const material=new T.MeshStandardMaterial({
    map,normalMap,flatShading:true,side:T.DoubleSide,vertexColors:true,
  });
  material.customProgramCacheKey=()=>'scan-'+role;
  material.onBeforeCompile=shader=>{
    const coloration={
      brick:`float joint=smoothstep(.44,.88,grain.b)*smoothstep(.18,.36,grain.g);
        diffuseColor.rgb=.77*mix(diffuseColor.rgb*mix(vec3(1.),variation,.69),grain,joint);`,
      ashlar:'diffuseColor.rgb*=mix(vec3(1.),variation,.85);',
      paving:'diffuseColor.rgb=variation*vec3(.205,.203,.198);',
      bark:'diffuseColor.rgb=grain;',
    };
    shader.fragmentShader=shader.fragmentShader
      .replace('#include <map_fragment>','')
      .replace('#include <color_fragment>',`#include <color_fragment>
        vec3 grain=texture2D(map,vMapUv).rgb;
        vec3 relative=grain/vec3(${mean});
        vec3 variation=mix(vec3(dot(relative,vec3(.28,.57,.15))),relative,.42);
        ${coloration[role]}`)
      .replace('#include <normal_fragment_maps>',`
        vec3 packedNR=texture2D(normalMap,vNormalMapUv).rgb;
        // The input is DirectX XY. Three's tangent frame uses +Y.
        vec2 xy=(packedNR.rg*2.-1.)*vec2(1.,-1.)*${strength.toFixed(3)};
        normal=normalize(tbn*vec3(xy,sqrt(max(0.,1.-dot(xy,xy)))));
        roughnessFactor=clamp(packedNR.b*${slope.toFixed(3)}+${bias.toFixed(3)},.045,1.);`);
  };
  return material;
}

function landscape(maps){
  const mat=scanned('paving',maps.paving);
  const install=mat.onBeforeCompile;
  mat.customProgramCacheKey=()=>'land';
  mat.onBeforeCompile=shader=>{
    install(shader);
    shader.uniforms.landMask={value:maps.land};
    shader.uniforms.bounds={value:maps.bounds};
    shader.vertexShader='varying vec2 siteEN;\n'+shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nsiteEN=vec2(position.x,-position.z);');
    shader.fragmentShader='uniform sampler2D landMask; uniform vec4 bounds; varying vec2 siteEN;\n'+
      shader.fragmentShader.replace('#include <emissivemap_fragment>',`
        vec3 cover=texture2D(landMask,(siteEN-bounds.xy)/(bounds.zw-bounds.xy)).rgb;
        float variationScale=.87+.24*grain.g;
        vec3 grass=vColor.rgb*vec3(.73,1.,.8)*variationScale;
        diffuseColor.rgb=mix(grass,diffuseColor.rgb*1.42,cover.r);
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.123,.117,.11)*variationScale,cover.g);
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.18,.14,.11)*variationScale,cover.b);
        normal=normalize(mix(nonPerturbedNormal,normal,cover.r));
        roughnessFactor=mix(.94,roughnessFactor,cover.r);
      `);
  };
  return mat;
}

function asphalt([map,normalMap,roughnessMap],paint){
  const mat=new T.MeshStandardMaterial({map,normalMap,roughnessMap,
    normalScale:new T.Vector2(.7,-.7),side:T.DoubleSide,flatShading:true,vertexColors:true});
  mat.customProgramCacheKey=()=>paint?'markings':'asphalt';
  mat.onBeforeCompile=shader=>{
    shader.fragmentShader=shader.fragmentShader
      .replace('#include <map_fragment>','')
      .replace('#include <roughnessmap_fragment>',`
        vec3 chips=texture2D(map,vMapUv).rgb;
        vec3 mask=texture2D(roughnessMap,vMapUv).rgb;
        vec3 wear=texture2D(map,vMapUv*(4.8/13.79)).rgb;
        vec3 binder=texture2D(roughnessMap,vMapUv*(4.8/13.79)).rgb;
        float split=clamp(mask.r*.57+binder.r*.93,0.,1.);
        vec3 road=max(vec3(.025),chips*1.11+.48*wear-.033)*vec3(.947,.995,1.041);
        road*=mask.b*(1.-.58*split);
        float roughnessFactor=mask.g*.31+${paint?'.39':'.55'};
        diffuseColor.rgb=${paint?'mix(diffuseColor.rgb*(.76+chips),road,split)':'road'};
      `);
  };
  return mat;
}

// Use the opening-local UVs and dimensions written by finish_windows.py.
// Slide a recessed blind or curtain behind each pane as the eye moves.
function windows(shader){
  const vary='varying vec2 pane; varying vec4 extent;\n';
  shader.vertexShader=vary+'attribute vec4 opening;\n'+shader.vertexShader.replace(
    '#include <begin_vertex>','#include <begin_vertex>\n pane=uv; extent=opening;');
  shader.fragmentShader=vary+shader.fragmentShader.replace('#include <normal_fragment_maps>',`
    diffuseColor.rgb*=.38;
    vec3 n=transformNormalByInverseViewMatrix(normal,viewMatrix);
    if(extent.x>.4 && extent.y>1.09 && abs(n.y)<.12){
      vec3 eye=transformNormalByInverseViewMatrix(normalize(vViewPosition),viewMatrix);
      float facing=max(.09,abs(dot(eye,n)));
      vec2 slope=-vec2(dot(eye,vec3(-n.z,0.,n.x)),eye.y)/facing;
      vec2 local=(pane-.5)*extent.xy;
      vec2 edge=.5*extent.xy-abs(local+.14*slope);
      vec2 cloth=local+.22*slope;
      float gap=min(edge.x,edge.y);
      float r=extent.z, tint=extent.w;
      vec3 fabric=mix(vec3(.13,.145,.147),vec3(.33,.288,.229),tint);
      vec3 room=vec3(.018,.023,.03);
      if(r<.53 && abs(cloth.x)>extent.x*(.44-.25*tint))
        room=fabric*(.56+.19*sin(53.*cloth.x));
      if(r>.62 && cloth.y>extent.y*(.43-.76*tint))
        room=fabric*(.46+.2*smoothstep(.02,.27,fract(cloth.y*24.)));
      room*=.38+.62*smoothstep(0.,.14,gap);
      diffuseColor.rgb+=room*smoothstep(.12,.42,facing);
    }`);
}

function leaves(shader,grove){
  const vary='varying vec2 leafUV; varying float treeSeed;\n';
  shader.vertexShader=vary+shader.vertexShader.replace('#include <begin_vertex>',`
    #include <begin_vertex>
    leafUV=uv;
    treeSeed=fract(dot(instanceMatrix[3].xz,vec2(.754877,.569841)));`);
  shader.fragmentShader=vary+shader.fragmentShader.replace('#include <color_fragment>',`
    #include <color_fragment>
    vec3 pigment=pow(diffuseColor.rgb,vec3(.45));
    float stage=${grove?'pigment.r+.32*(treeSeed-.5)':'.88*treeSeed+.1+(diffuseColor.r-.55*diffuseColor.g)*1.55'};
    vec3 tone=mix(vec3(.049,.106,.018),vec3(.176,.19,.027),smoothstep(.05,.41,stage));
    tone=mix(tone,vec3(.452,.254,.038),smoothstep(.38,.66,stage));
    tone=mix(tone,vec3(.265,.064,.019),smoothstep(.64,.94,stage));
    float rib=abs(leafUV.x-.5);
    float vein=abs(fract(leafUV.y*5.4+rib*4.5+pigment.b*.24)-.5);
    float highlights=.29*(1.-smoothstep(.005,.032,rib))+.13*(1.-smoothstep(.0,.062,vein));
    float light=${grove?'(.17+1.13*pigment.g)*(.82+.33*pigment.b)':'clamp((diffuseColor.g+.024)*5.9,.26,1.49)'};
    diffuseColor.rgb=tone*light*(1.05+highlights-.26*rib);
    totalEmissiveRadiance+=.22*diffuseColor.rgb;`);
}

// The tower's single paint batch contains both the clock metalwork and
// the verdigris roof. Classify by the authored linear palette per fragment.
function hardware(sky){
  const mat=new T.MeshStandardMaterial({flatShading:true,side:T.DoubleSide,vertexColors:true,
    envMap:sky,roughness:.42,metalness:.53,envMapIntensity:.54});
  mat.onBeforeCompile=s=>{
    s.vertexShader='varying vec3 localSite;\n'+s.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nlocalSite=position;');
    s.fragmentShader='varying vec3 localSite;\n'+s.fragmentShader.replace('#include <metalnessmap_fragment>',`
      #include <metalnessmap_fragment>
      if(diffuseColor.g>diffuseColor.r*1.22 && diffuseColor.g>.1){
        float bloom=sin(7.*localSite.x+3.*sin(5.*localSite.z))*cos(13.*localSite.y+localSite.z);
        diffuseColor.rgb*=.94+.12*bloom;
        roughnessFactor=.58+.12*bloom;
        metalnessFactor=.34;
      }else if(diffuseColor.r<.035){
        metalnessFactor=.24;
        diffuseColor.rgb*=.55;
      }`);
  };
  return mat;
}

function water(sky){
  const m=new T.MeshStandardMaterial({color:0x21646b,roughness:.18,metalness:.33,envMap:sky,envMapIntensity:1.05,flatShading:true,side:T.DoubleSide});
  m.onBeforeCompile=s=>{
    s.vertexShader='varying vec2 site;\n'+s.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nsite=position.xz;');
    s.fragmentShader='varying vec2 site;\n'+s.fragmentShader.replace('#include <normal_fragment_maps>',`
      float chop=sin(3.27*site.y+sin(1.46*site.x));
      float small=sin(dot(site,vec2(9.,14.))+1.5*chop);
      float fade=1.-smoothstep(.13,.58,length(fwidth(site)));
      vec3 wave=vec3(.035*chop+.019*small,1.,.045*sin(site.x+chop)+.024*small);
      normal=normalize(mat3(viewMatrix)*mix(vec3(0.,1.,0.),wave,fade));
    `);
  };
  return m;
}

export function surface(mesh,{role,group},maps,sky){
  if(role==='bronze')return hardware(sky);
  if(role==='water')return water(sky);
  if(role==='limestone'||role==='clock'){
    const mat=scanned('ashlar',maps.ashlar);
    if(role==='clock'){
      const install=mat.onBeforeCompile;
      mat.customProgramCacheKey=()=>'clock';
      mat.onBeforeCompile=s=>{
        install(s);
        s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>',`
          if(vColor.r>.8 || vColor.r<.09){
            normal=nonPerturbedNormal;
            diffuseColor.rgb=vColor.rgb;
            roughnessFactor=.25;
            if(vColor.r>.8)totalEmissiveRadiance+=vColor.rgb*.26;
          }`);
      };
    }
    return mat;
  }
  if(role==='jade')return new T.MeshStandardMaterial({color:new T.Color(.026,.118,.113),
    flatShading:true,roughness:.16,metalness:.24,envMap:sky,side:T.DoubleSide});
  if(role==='sail')return new T.MeshStandardMaterial({color:new T.Color(.8,.76,.625),
    emissive:new T.Color(.08,.074,.056),roughness:.84,flatShading:true,side:T.DoubleSide});
  if(role==='grass')return landscape(maps);
  if(['asphalt','roadpaint','line','yellow'].includes(role))return asphalt(maps.road,role!=='asphalt');
  const scan={ground:'paving',buff:'brick'}[role]??role;
  if(maps[scan] && (role!=='bark'||group.startsWith('TreeG')))return scanned(scan,maps[scan]);
  if(!group && role!=='glass' && role!=='plain' && Object.hasOwn(roles,role)){
    const mat=finish(mesh,sky,role);
    mat.side=T.DoubleSide;
    return mat;
  }
  const m=new T.MeshStandardMaterial({vertexColors:true,flatShading:true,side:T.DoubleSide,roughness:.78});
  if(role==='glass'||role==='window'||role==='pane'){
    Object.assign(m,{envMap:sky,roughness:.095,metalness:.26,envMapIntensity:1.5});
    if(role==='glass')m.onBeforeCompile=windows;
    if(role==='pane'){
      Object.assign(m,{transparent:true,depthWrite:false,opacity:.24,vertexColors:false});
      m.color.setRGB(.021,.035,.045);
      m.onBeforeCompile=s=>s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
        diffuseColor.a+=.74*pow(1.-abs(dot(normal,normalize(vViewPosition))),3.2);
        #include <opaque_fragment>`);
    }
  }else if(role==='foliage'){
    m.customProgramCacheKey=()=>group;
    m.onBeforeCompile=s=>leaves(s,group.startsWith('TreeG'));
  }else if(role==='litter'){
    m.onBeforeCompile=s=>s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>',
      '#include <normal_fragment_begin>\nnormal=mat3(viewMatrix)*vec3(0.,1.,0.);');
  }else if(role==='room'){
    m.onBeforeCompile=s=>s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',
      '#include <color_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*vec3(.65,.53,.42);');
  }else if(role==='lamp'){
    m.emissive.setRGB(3.2,2.6,1.9);
  }else if(['metal','body','column'].includes(role)){
    Object.assign(m,{metalness:.48,roughness:.39,envMap:sky});
  }
  return m;
}
