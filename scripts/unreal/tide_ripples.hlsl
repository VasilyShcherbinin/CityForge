// Derivatives of a directional gravity wave field. XY coordinates in metres.
// Fade unresolved wavelengths instead of turning distant moorings into glitter.
float2 p = Site.xy * .01;
float area = 1.0 - smoothstep(450,500,max(abs(p.x),abs(p.y)));
float3 basin = lerp(float3(1,1,.5),Harbour.rgb,area);
float fetch = (.46+.54*basin.r)*(.45+.55*basin.g);
float breeze = .92+.16*sin(dot(p,float2(.21,.095))-ClockS*1.06)
                  +.11*sin(dot(p,float2(-.37,.41))-.65*ClockS);
float2 q = p+float2(.07*sin(.41*p.y+.34*ClockS),.049*sin(.48*p.x-.51*ClockS));
float footprint = max(length(ddx(p)),length(ddy(p)));
float2 gradient = 0;
// Slow spatial modulation separates groups of wind ripples.
q += float2(.049*cos(dot(p,float2(.962,1.96))+.61*ClockS),.054*sin(dot(p,float2(1.842,-.765))-.86*ClockS));
const float2 directions[10] = {
 float2(.88,-.475),float2(.41,-.912),float2(.963,.27),float2(.715,-.699),
 float2(.03,-1),float2(.98,-.199),float2(.772,.636),float2(.343,-.94),
 float2(.955,-.296),float2(-.35,-.937)};
const float wavelengths[10]={3.7,2.15,1.46,.881,.55,.38,.254,.159,.103,.065};
const float slopes[10]={.013,.021,.018,.023,.021,.026,.021,.024,.018,.014};
[unroll] for(int i=0;i<10;i++){
 float k=6.2831853/wavelengths[i];
 float travel=sqrt(9.81*k)*ClockS;
 float amp=slopes[i]*(1-smoothstep(.18,.53,footprint/wavelengths[i]));
 float2 d=directions[i];
 float2 turn=float2(-d.y,d.x);
 gradient+=d*(.69*amp*cos(k*dot(q,d)-travel+3.31*i));
 float2 second=.938*d+.346*turn;
 gradient+=second*(.46*amp*sin(1.223*k*dot(p,second)-travel*1.106+2.741*i));
}
gradient+=.61*Chop.xy+.43*float2(Capillary.y,-Capillary.x);
return normalize(float3(-gradient*fetch*breeze,1));
