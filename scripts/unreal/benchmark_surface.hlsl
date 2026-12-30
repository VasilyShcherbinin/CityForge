// Preserve the measured per-building palette. Divide by the mean linear
// reflectance of each scan to avoid painting limestone orange.
float3 p=Site.xyz*.01;
float3 grain=Grain.rgb/Mean.rgb;
float shade=dot(grain,float3(.28,.57,.15));
float3 variation=lerp(shade.xxx,grain,.42);
float3 tint=Tint.rgb;
float3 albedo;
if(Kind<.5){
    float mortar=smoothstep(.44,.88,Grain.b)*smoothstep(.18,.36,Grain.g);
    albedo=lerp(tint*lerp(1,variation,.69)*.77,Grain.rgb*.77,mortar);
}else if(Kind<1.5){
    albedo=tint*lerp(1,variation,.85);
}else{
    albedo=variation*float3(.205,.203,.198);
}
float2 q=Kind>1.5?p.xy:float2(p.x+p.y,p.z*.33);
float streak=sin(q.x*3.64+.7*sin(q.x*1.61+q.y*.53));
float dirt=sin(dot(q,float2(.44,-1.05)))+.64*sin(dot(q,float2(1.05,.95)))+.38*streak;
float patina=1+.054*dirt+.037*sin(dot(q,float2(.35,.48)));
return clamp(albedo*patina,.009,.86);
