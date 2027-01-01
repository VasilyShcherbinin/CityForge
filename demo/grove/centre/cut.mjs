export const detail=/^(SM_W_Centre_|SM_P_Retained_brick|SM_T_SM_P_paint|SM_P_plain|SM_CF_Benchmark_(paint|plain)|SM_(T_|CF_Retained_)CF_Outer_(glass|paint|brick|plain))/;

// Keep the roof and returns. Remove street faces by triangle centroid in each
// measured wall frame. Reject long faces crossing the back of the cut.
export function replaceFront(geometry,sites,name){
  const position=geometry.attributes.position;
  const source=geometry.index?.array;
  const length=source?.length??position.count;
  const keep=[];
  for(let i=0;i<length;i+=3){
    const a=source?source[i]:i,b=source?source[i+1]:i+1,c=source?source[i+2]:i+2;
    const e=(position.getX(a)+position.getX(b)+position.getX(c))/3;
    const n=-(position.getZ(a)+position.getZ(b)+position.getZ(c))/3;
    const y=(position.getY(a)+position.getY(b)+position.getY(c))/3;
    const cut=sites.some(s=>{
      const x=(e-s.e)*s.u+(n-s.n)*s.v;
      if(s.key==='beatnik'&&x<-.012&&x>-1.1&&y>s.ground+4){
        // The chamfer towards the park has a separate wall normal.
        const offset=(e-s.e)*s.v-(n-s.n)*s.u;
        if(Math.abs(offset-1.6*x)<.42 && y<s.ground+10.1)return true;
      }
      if(s.key==='oneills' && x>-.16 && x<s.w+.17 && y>s.ground+13.8){
        const depth=(e-s.e)*s.v-(n-s.n)*s.u;
        if(depth>=-2.24 && depth<1.7 && /_(glass|paint)/.test(name))return true;
      }
      if(x<-.012||x>s.w+.012||y<s.ground-.7||y>s.ground+s.height+.36)return false;
      const z=(e-s.e)*s.v-(n-s.n)*s.u;
      if(z<-.12||z>(s.key==='slug'?2.13:1.7))return false;
      return [a,b,c].every(j=>(position.getX(j)-s.e)*s.v+(position.getZ(j)+s.n)*s.u>-.38);
    });
    if(!cut)keep.push(a,b,c);
  }
  // Recess only the high front edge of the retained O'Neill's roof and
  // its brick returns. The three old roof corners share an ODN of 32.59 m.
  const pub=sites.find(s=>s.key==='oneills');
  if(pub && /^SM_CF_Retained_CF_Outer_(brick|plain|paint)_/.test(name)){
    for(let i=0;i<position.count;i++){
      if(Math.abs(position.getY(i)-32.51)>.11)continue;
      const e=position.getX(i)-pub.e,n=-position.getZ(i)-pub.n;
      const x=e*pub.u+n*pub.v,z=e*pub.v-n*pub.u;
      if(x<-.06||x>pub.w+.06||Math.abs(z)>.055)continue;
      position.setX(i,position.getX(i)-2.2*pub.v);
      position.setZ(i,position.getZ(i)-2.2*pub.u);
    }
    geometry.computeBoundingSphere();
  }
  if(keep.length===length)return 0;
  geometry.setIndex(keep);
  return (length-keep.length)/3;
}
