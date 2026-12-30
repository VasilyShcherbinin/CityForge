// Root weight is the local height in the newly exported plant colour alpha.
float2 p=Site.xy*.01;
float gust=sin(dot(p,float2(.78,-.63))-ClockS*1.65)
           +.49*sin(dot(p,float2(2.58,.79))-ClockS*3.27+Phase*4.1);
return float3(.94,-.35,-.08)*(1.7*Flex*Flex*gust);
