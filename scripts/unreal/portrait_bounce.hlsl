// Diffuse shop lighting behind actual panes, in scene luminance units.
// Floor and shelving get a warm fill. Window light fades over the room.
float3 p=Site.xyz*.01;
float z=p.z-15.20;
float depth=-(p.x+1003.09-.0457*(p.y+1179.235));
float day=exp(-max(0,depth)*.68);
float ceiling=1-smoothstep(2.84,3.38,z);
float shelf=.95+.1*cos((p.y+depth*.0457)*3.96);
return Pigment.rgb*(float3(617,510,393)*shelf+day*float3(314,368,409))*(.41+.59*ceiling);
