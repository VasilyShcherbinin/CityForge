float2 v=(NR.xy*2-1)*Strength;
return normalize(float3(v,sqrt(saturate(1-dot(v,v)))));
