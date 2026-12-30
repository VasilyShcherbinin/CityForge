// Project in metres so a single wall keeps its bond across triangle
// boundaries even where the original UV0 had its integer part removed.
float3 p = Site.xyz*.01;
float3 crossN = cross(ddy(p),ddx(p));
float3 n = crossN / max(length(crossN),1e-11);
float2 uv = p.xy;
if (Ground<.5 && abs(n.z)<.65){
    float2 t = normalize(float2(n.y,-n.x));
    uv=float2(dot(t,p.xy),-p.z);
}
return float3(uv/Period,0);
