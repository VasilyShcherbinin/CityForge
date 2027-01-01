// Vertex channels store shoot pigmentation, light access and a per-leaf seed.
float3 key = pow(saturate(Tint.rgb), .45);
float patch = sin(dot(Site.xyz, float3(.0213,.012,-.014))) *
              cos(dot(Site.xyz, float3(-.013,.017,.0084)));
float stage = saturate(key.r + .32*(Seed-.5) + .092*patch);
float3 tone = lerp(float3(.049,.106,.018),float3(.176,.19,.027),smoothstep(.05,.41,stage));
tone = lerp(tone,float3(.452,.254,.038),smoothstep(.38,.66,stage));
tone = lerp(tone,float3(.265,.064,.019),smoothstep(.64,.94,stage));
float rib = abs(LeafUV.x-.5);
float vein = abs(frac(LeafUV.y*5.4+rib*4.5+key.b*.24)-.5);
float highlights = .29*(1-smoothstep(.005,.032,rib))+.13*(1-smoothstep(.0,.062,vein));
float exposure = (.17 + 1.13*key.g) * (.82+.33*key.b);
return saturate(tone * exposure * (1.05 + highlights - .26*rib));
