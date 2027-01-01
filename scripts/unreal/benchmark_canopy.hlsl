// Autumn pigments in linear space. Preserve the vertex-level variation of
// individual sprays, with variation between trees and between branch groups.
float3 p = Site.xyz * .01;
float branch = .48 * sin(dot(p, float3(1.41,1.82,1.24)))
             + .34 * cos(dot(p, float3(-2.08,1.29,1.93)))
             + .18 * sin(dot(p, float3(4.58,-3.19,2.09)));
float stage = saturate(.88 * Seed + .10 + .14 * branch + (Tint.r - Tint.g*.55)*1.55);
float3 olive = float3(.127,.155,.023);
float3 ochre = float3(.395,.209,.034);
float3 amber = float3(.355,.125,.033);
float3 copper = float3(.25,.078,.031);
float3 leaf = lerp(olive,ochre,smoothstep(.08,.38,stage));
leaf = lerp(leaf,amber,smoothstep(.43,.7,stage));
leaf = lerp(leaf,copper,smoothstep(.7,.97,stage));
float exposure = clamp((Tint.g+.024)*5.9, .26, 1.49);
float rib=abs(LeafUV.x-.5);
float edge=abs(frac(LeafUV.y*6.3+rib*3.8)-.5);
float veins=1-smoothstep(.0,.035,rib)+.43*(1-smoothstep(.0,.082,edge));
return saturate(leaf * exposure * (1.0 + .13 * branch + .21*veins-.15*rib));
