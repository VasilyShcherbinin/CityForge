// Retain authored pigment and flower colour. Restrict variation to leaves.
float3 p=Site.xyz*.01;
float green=smoothstep(.003,.06,Tint.g-Tint.r*.68);
float clusters=.5+.24*sin(p.x*2.23+p.z*2.06)+.26*cos(p.y*1.87-p.z*.93);
float3 hue=lerp(float3(.72,.93,1.1),float3(1.21,1.04,.81),Seed);
float3 leaf=Tint.rgb*hue*(.8+.44*clusters);
leaf=lerp(leaf,dot(leaf,float3(.22,.71,.07)).xxx,.13);
return saturate(lerp(Tint.rgb,leaf,green));
