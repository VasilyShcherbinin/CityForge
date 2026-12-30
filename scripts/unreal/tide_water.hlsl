// Turbid estuary approximation. No geometry or water datum changes.
float2 p=Site.xy*.01;
float area=1.0-smoothstep(450,500,max(abs(p.x),abs(p.y)));
float3 basin=lerp(float3(1,1,.5),Harbour.rgb,area);
float sediment=saturate((basin.b-.5)*1.28+.46+.085*sin(dot(p,float2(.28,.14))));
float3 pigment=lerp(float3(.007,.033,.041),float3(.023,.061,.053),sediment);
return pigment*(.61+.39*basin.r)*(.85+.15*basin.g);
