// Metres in Unreal axes. Keep multi-pane shop windows continuous even
// where the original long display panels have no per-opening UVs.
float3 p = Site.xyz*.01;
float3 n = normalize(Facade.xyz);
float y = -p.y;
float fade = 1-smoothstep(4800,9200,DistanceCM);
if (abs(n.z)>.13 || fade<=0) return 0;
float3 tint = float3(1,.77,.55);
float3 ambient = lerp(float3(25,29,31),float3(88,64,39),step(.87,Variation.x));
float3 upstairs = (Extent.x>.4 && Extent.y>1.09) ? ambient*(Base.rgb*12+.12)*fade : 0;
bool north = y>1465 && y<1560 && p.x>-1014 && p.x<-995;
bool south = y>1100 && y<1215 && p.x>-1011 && p.x<-965;
float h = p.z - (north ? 17.24 : 15.05);
if (!(north || south) || h>3.90 || h<-.4 || abs(n.x)<.74) return upstairs;
bool cafe = north && y>1504.75 && y<1515.2;
bool bakery = south && p.x<-990 && y>1180.6 && y<1188.4;
bool travel = south && p.x<-990 && y>1172.9 && y<=1180.6;
bool office = (south && p.x>-990 && y>1142 && y<1168) || travel;
float facing = abs(dot(Eye,n));
float2 d = -Eye.yz / max(.14,facing);
float2 origin = float2(p.y,h);
float depth = min(5.9, (d.y>0 ? 3.96-h : h+.4)/max(.0001,abs(d.y)));
float2 back = origin + d*depth;
float3 light = float3(46,44,39);
float2 grid = float2(back.x,depth);
float2 panel = abs(frac(grid*float2(.68,.51))-.5);
if(depth<5.9){
    if(d.y>0){
        light=tint*(130.+40.*smoothstep(0,.3,panel.y));
        light*=1-.45*smoothstep(.48,.502,max(panel.x,panel.y));
        light+=tint*(2050*(1-smoothstep(.024,.055,length(panel))));
    }else light*=1.7;
}else{
    float s=frac(back.x*.29);
    float poster=step(.08,s)*step(s,.39)*step(abs(back.y-1.83),.72);
    light=lerp(float3(89,68,50),float3(310,321,297),poster);
    light*=.6+.4*smoothstep(0,2,back.y);
}
// Stock on shelves and light under each shelf edge. Product tones vary
// with position in the room, independent of camera or screen resolution.
float2 shelf=origin+3.72*d;
if (office && depth>3.72){
    float k=frac(shelf.x*.37);
    light=lerp(float3(103,91,76),float3(59,113,168),smoothstep(.4,.46,k));
    if(k<.024 || shelf.y<.43)light*=.23;
    if(shelf.y>2.52)light=tint*196;
    if(abs(shelf.y-2.44)<.033)light=tint*1120;
    if(abs(shelf.y-1.28)<.24 && k>.1 && k<.36)light=float3(19,28,32);
}else if (depth>3.72 && shelf.y<2.31 && frac(shelf.x*.221)<.82){
    float2 slot=shelf*float2(6.4,2.48);
    float item=frac(dot(floor(slot),float2(.673,.391)));
    float u=frac(slot.x), v=frac(slot.y);
    light=lerp(float3(162,63,22),float3(78,154,194),smoothstep(.4,.6,item));
    light*=.43+1.43*item;
    light*=.21+.79*step(.065,u)*step(v,.41+item*.48);
    if(bakery)light=tint*(24+280*(1-smoothstep(.28,.52,length(float2(u-.5,v*1.4-.42)))));
    if(cafe)light*=float3(.55,.32,.15);
    if(v<.087)light=(v<.057?34:410)*tint;
}
float2 nearPos=origin+1.45*d;
if(depth>1.45){
    float r=abs(frac(nearPos.x*(cafe?.52:.435))-.5);
    if(nearPos.y<1.13 && r<.406){
        light=float3(52,34,21)*(.85+.15*cos(nearPos.x*58));
        if(nearPos.y>1.063)light=tint*210;
    }
    float t=nearPos.y-2.56;
    if(!office && t>0 && r<.0045)light=9;
    if(!office && t<.16 && t>-.04 && r<.087-t*.34)light=tint*(t<0?2250:57);
}
return light*(cafe?.69:1.16)*fade*smoothstep(.1,.32,facing);
