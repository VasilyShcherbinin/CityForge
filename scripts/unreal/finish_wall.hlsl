// UV0 stays fixed to the original course spacing. Large-scale variation
// uses world metres so adjacent surfaces share the same weathering.
float3 p = PositionWS.xyz*.01;
float3 raw = max(Tint.rgb,0);
float luma = dot(raw,float3(.2126,.7152,.0722));
float3 tinted = lerp(raw,luma.xxx,Desaturate);
float3 face = tinted*max(Grain.rgb*1.16-.122,0.0);
float3 bed = Mortar.rgb*(.81+.28*Grain.g);
float3 albedo = lerp(face,bed,MaskRGB.r);
float streak = sin(p.x*2.93+p.y*2.37+.35*sin(p.y*3.4+p.z*.53));
float stain = .5+.25*sin(dot(p,float3(1.82,-.95,.22)))+.25*streak;
float wash = .955+.064*sin(dot(p,float3(.56,.97,.42)))+.051*streak;
float base = saturate((4.38-p.z)*.92);
return saturate(albedo * wash * (1-.31*base*stain) * lerp(.83,1,MaskRGB.b));
