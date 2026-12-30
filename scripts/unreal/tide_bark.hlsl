// Fine vertical ridges with noise across the grain. Suppress distant aliasing.
float3 p=Site.xyz*.01;
float2 q=p.xy+float2(.009*sin(4*p.z),.017*sin(2*p.z));
float a=sin(119*q.x+87*q.y+1.7*sin(q.x*28))+cos(73*q.x-102*q.y+.8*sin(p.z*7));
float b=cos(337*q.x+219*q.y+a)*sin(343*q.y-124*q.x);
float w=1-smoothstep(.002,.027,max(length(ddx(p)),length(ddy(p))));
float v=1+.11*sin(19*p.x+31*p.y+sin(p.z*4))+w*(.14*a+.29*b);
return saturate(Tint.rgb*float3(.89,.91,.94)*v);
