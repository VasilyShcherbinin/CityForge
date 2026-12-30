// World metres on the road plane. Two scales of the Realm material keep
// the grain, chips and worn paint registered across unrelated mesh sections.
float2 p = PositionWS.xy * 0.01;
float luminance = dot(Chips.rgb, float3(.2126,.7152,.0722));
float worn = dot(Wear.rgb, float3(.2126,.7152,.0722));
float3 base = max(.025, .097 + (luminance-.082)*1.11 + (worn-.082)*.48)
              * float3(.947,.995,1.041);

// Irregular saw-cut patches. One per occupied cell, with generous margins
// so a repair never splits at cell boundaries. Long axis follows the two
// main street directions. Break up edges at the scale of exposed chips.
float2 block = p / 12.7;
float3 seed = frac(floor(block).xyx * float3(.1031,.1030,.0973) + .73);
seed += dot(seed,seed.yzx + 33.33);
float3 randoms = frac((seed.xxy + seed.yzz)*seed.zyx);
float2 delta = (frac(block) - .5)*12.7 - (randoms.xy - .5)*5.6;
float2 offset = lerp(delta,delta.yx,step(.5,randoms.z));
float2 size = float2(.72 + 2.45*randoms.y, .26 + .56*randoms.x);
float2 d = abs(offset) - size;
float jagged = clamp((luminance-.082)*.42 + (worn-.082)*.51,-.038,.038);
float edge = max(d.x,d.y) + jagged;
float patch = 1.0 - smoothstep(-.018,.018,edge);
float seal = 1.0 - smoothstep(.008,.044,abs(edge));
base *= 1.0 - patch*(.11+.20*randoms.z) - .21*seal;

// Larger dark repair filaments and narrower old fractures.
float fracture = saturate(Binder.r*.93 + GritMask.r*.57);
base *= 1.0 - fracture*.58;
base *= .947 + .075 * sin(p.x*.76 + p.y*.39 + sin(p.y*1.22)) + .116 * Binder.g;

// Use the authored marking colour. Paint is missing on open seams, some
// of the high aggregate, and worn local patches. Retain distant legibility.
float erosion = smoothstep(.023,.076,(worn-.082)*.96 + (luminance-.082)*.68
                               + (.76-Binder.g)*.101);
float coverage = (1.0 - .89*erosion) * (1.0-fracture*.94);
float3 pigment = PaintRGB.rgb * clamp(.83 + (luminance-.082)*1.2, .65,1.0);
return saturate(lerp(base,pigment,coverage*PaintWeight));
