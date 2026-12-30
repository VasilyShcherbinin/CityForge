// Opaque daylit glass over a shallow reveal and an analytic room, in metres.
// UE supplies the external specular lobe and Lumen reflections. Ray goes
// from the eye through the actual pane and away from the wall normal.
float3 film = saturate(Tint.rgb) * float3(.14,.165,.175);
float2 size = Extent.xy;
float3 N = normalize(Facade.xyz);
if(size.x < .40 || size.y < 1.09 || abs(N.z) > .12) return film;
float2 uv = float2(Pane.x,1-Pane.y);
float2 local = (uv-.5)*size;
float3 T = normalize(float3(N.y,-N.x,0));
float facing = abs(dot(Eye,N));
float2 slope = -float2(dot(Eye,T),Eye.z)/max(.095,facing);
float2 salt = Variation.xy;
float r = salt.x;
float r2 = salt.y;
float r3 = frac(r*23.11+r2*3.81);
float3 fabric = lerp(float3(.13,.145,.147),float3(.33,.288,.229),r2);
float reveal = .095 + .068*r2;
float2 entry = local + reveal*slope;
float2 border = .5*size-abs(entry);
float gap = min(border.x,border.y);
float3 jamb = float3(.028,.030,.029)*(.7+.6*r2);
float2 signRay = step(0,slope)*2-1;
float2 room = float2(max(1.65,size.x*.5+.6),max(1.31,size.y*.5+.16));
float2 nextWall = (room-entry*signRay)/max(abs(slope),float2(.0005,.0005));
float lengthRoom = 2.35+1.33*r2;
float depth = min(lengthRoom,min(nextWall.x,nextWall.y));
float2 hitPos = entry + depth*slope;
float edge = min(room.x-abs(hitPos.x),room.y-abs(hitPos.y));
float3 plaster = lerp(float3(.05,.060,.062),float3(.105,.086,.069),r3);
float3 inside = plaster * (.86-.47*saturate(depth/lengthRoom));
float falloff = .62+.38*saturate(.75-hitPos.y/room.y*.62);
inside *= falloff;
if(depth < lengthRoom){
    inside *= (nextWall.y<nextWall.x) ? (slope.y<0?.28:1.48) : .88;
    inside *= .58+.42*saturate((lengthRoom-depth)*3.5);
}else{
    // Back-wall door, picture, shadow line and warm edge of the skirting.
    float2 door = abs(hitPos-float2((r2-.5)*1.78,-.3));
    inside *= (door.x<.42 && door.y<1.01) ? .28 : 1;
    float2 art = abs(hitPos-float2(.98-r2*1.96,.23));
    if(art.x<.44 && art.y<.32 && r3>.28) {
        inside = plaster*.14;
        if(art.x<.396 && art.y<.28) inside = plaster*1.13;
        if(art.x<.343 && art.y<.219)
            inside = lerp(float3(.037,.062,.082),float3(.116,.066,.038),smoothstep(.03,.15,art.y+r3*art.x*.68));
    }
    if(r3<=.28 && hitPos.x>-.69 && hitPos.x<.87 && abs(hitPos.y)<.58){
        float slat = frac((hitPos.y+.58)*3.4);
        float book = frac(floor(13*hitPos.x)*.831+.417*floor((hitPos.y+.58)*3.4));
        inside = slat<.092 ? plaster*.68 : plaster*(slat<.55+.35*book ? .15+.48*book : .092);
    }
    inside *= lerp(.43,1,saturate(edge*6));
}
float2 mid = entry + slope*1.37;
if(depth>1.37){
    float dx = abs(mid.x-.55+r2);
    if(mid.y<-.51 && dx<.89) inside = lerp(float3(.009,.011,.013),plaster*.31,smoothstep(-.78,-.5,mid.y));
    if(mid.y<-.62 && dx<.975) inside *= .67;
    float2 lamp = mid-float2((r3-.5)*.89,.78+.19*r2);
    if(r2<.44 && lamp.y>0 && abs(lamp.x)<.0075) inside = plaster*.19;
    if(r2<.44 && lamp.y<.036 && lamp.y>-.15 && abs(lamp.x)<.13-.42*lamp.y)
        inside = lerp(float3(.21,.159,.09),plaster*.75,saturate(4.5*abs(lamp.x)));
}
// Recessed side drapes or a blind at a second physical depth.
float2 cloth = entry + slope*.092;
float dist = .5*size.x-abs(cloth.x);
float width = size.x*(.063+.247*r3);
float nearEdge = min(min(border.x,border.y),.27);
if(r<.53 && dist<width){
    float phase = 52*cloth.x + .54*sin(10*cloth.x+cloth.y*.8);
    float fold = .64+.21*sin(phase)+.085*cos(phase*2.0+.31);
    inside=fabric*fold*lerp(.55,1,saturate(nearEdge*6));
}else if(r>.62){
    float drop = .5*size.y-size.y*(.08+.77*r3);
    float delta = cloth.y-drop;
    if(delta>0){
        float slats = r>.78 ? smoothstep(.02,.27,frac(delta*24.0)) : 1;
        inside=fabric*(.39+.24*slats)*lerp(.55,1,saturate(nearEdge*6));
        if(delta<.023)inside*=.37;
    }
}
inside *= .6+.4*saturate(gap*9);
float3 base = lerp(jamb,inside,smoothstep(-.004,.004,gap));
float3 behind = base * lerp(float3(.65,.73,.79),float3(.93,.97,1),r2);
float3 result = behind + .35*film;
result *= lerp(.67,1,saturate(9*min(uv.x,1-uv.x)*size.x));
result *= lerp(.71,1,saturate(5*(1-uv.y)*size.y));
return lerp(film,result,smoothstep(.11,.38,facing)*saturate(1.25-DistanceCM/9200.));
