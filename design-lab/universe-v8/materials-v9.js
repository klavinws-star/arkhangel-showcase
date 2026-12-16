// Original material studies for Celestial Foundry V9. No imported artwork.
export const geology = `
uniform sampler2D grain;
float n3(vec3 p){float z=floor(p.z),t=fract(p.z);t=t*t*(3.-2.*t);vec2 u=(p.xy+vec2(37.,17.)*z+.5)/128.;return mix(texture2D(grain,u).r,texture2D(grain,u+vec2(37.,17.)/128.).r,t);}
float fb(vec3 p){return .54*n3(p)+.26*n3(p*2.03+vec3(7.4,13.8,3.1))+.13*n3(p*4.12+vec3(22.4,42.1,9.4))+.06*n3(p*8.3+vec3(52.,88.,24.));}
float rid(vec3 p){return 1.-abs(2.*fb(p)-1.);}
vec3 warp(vec3 p){return vec3(fb(p+vec3(3.1,0.,7.)),fb(p+vec3(0.,11.,2.)),fb(p+vec3(7.,2.,5.)))-.5;}
float plates(vec3 p){return fb(p*3.4+warp(p*3.1)*1.3);}
float fissure(vec3 p){float a=plates(p);return abs(a-.49+.018*sin(p.y*20.+p.z*15.));}
float elevation(vec3 p,float k){float a=plates(p);float crest=pow(rid(p*8.+warp(p*6.)*2.),3.);float ridge=pow(rid(p*22.+warp(p*9.)*3.),4.);float cliff=floor(a*12.)/12.;float terrace=mix(a,cliff,.43);float e=(terrace-.48)*.28+crest*.065+ridge*.025;
if(k<.5)return (fb(p*6.)-.5)*.035;
if(k<1.5)return e*.85;
if(k<2.5)return e*1.8-.075*exp(-fissure(p)*45.);
if(k<3.5)return e*.73;
if(k<4.5)return e*.75;
if(k<5.5)return e*1.35;
if(k<6.5)return e*.48;
return e*1.5;
}
`;
export const terrainVertex = `uniform float kind;varying vec3 vP,vW;varying float vH;${geology}
void main(){vP=normalize(position);vH=length(position)-1.;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
export const terrainFragment = `uniform float kind,time;uniform vec3 tint;varying vec3 vP,vW;varying float vH;${geology}
void main(){vec3 p=normalize(vP);vec3 q=p*8.+warp(p*7.)*2.4;float a=plates(p),b=fb(q*2.6),c=fb(q*10.),d=rid(q*4.);float layers=.5+.5*sin(260.*vH+12.*b);float snow=smoothstep(.08,.16,vH)*smoothstep(.36,.78,b);vec3 base=mix(vec3(.035,.043,.065),vec3(.29,.30,.36),smoothstep(.28,.83,b*.63+c*.37));base*=.55+.65*layers;base=mix(base,vec3(.53,.49,.62),snow*.68);vec3 col=base;vec3 glow=vec3(0.);float rough=.55;
if(kind<.5){float stream=rid(p*5.+warp(p*4.+time*.015)*4.5);float veins=pow(rid(q*1.8),13.);float fil=pow(max(0.,sin(38.*p.y+28.*fb(q)+time*.13)),8.);col=mix(vec3(.035,.009,.095),vec3(.38,.10,.64),pow(stream,3.));glow=vec3(.62,.22,1.)*(veins*.95+pow(stream,9.)*.65+fil*.12)+vec3(1.,.73,.97)*pow(veins,3.);rough=.25;}
else if(kind<1.5){float aur=pow(abs(p.y),6.)*pow(rid(q*1.4),8.);col=mix(base,vec3(.055,.12,.18),.38);glow=vec3(.44,.55,1.)*aur*1.2;}
else if(kind<2.5){float cr=fissure(p);float zone=smoothstep(.38,.60,fb(p*2.3+vec3(0.,11.,5.)));float hot=exp(-cr*125.)*zone;float shoulder=exp(-cr*38.)*zone;col=mix(base,vec3(.22,.035,.055),shoulder*.7);glow=vec3(1.,.15,.018)*shoulder*.75+vec3(1.,.52,.13)*hot*1.3+vec3(1.,.88,.55)*pow(hot,4.);rough=.84;}
else if(kind<3.5){float water=1.-smoothstep(.39,.46,a);float route=pow(rid(p*53.+warp(p*8.)*5.),30.)*smoothstep(.4,.51,a);float settlement=pow(max(0.,sin(p.x*150.)*sin(p.z*148.)),22.)*smoothstep(.43,.54,a);col=mix(base*.8,vec3(.009,.032,.061),water);glow=vec3(.99,.77,.38)*(route*.47+settlement*1.2);rough=mix(.7,.12,water);}
else if(kind<4.5){float flow=rid(p*4.+warp(p*3.)*4.);float stream=pow(flow,10.);vec3 op=.48+.48*cos(vec3(0.,2.15,4.2)+12.*fb(p*3.)+6.*b);col=mix(base*.65,op*.83,stream*.9);glow=op*stream*.65+vec3(.7,.75,1.)*pow(stream,5.)*.3;rough=.19;}
else if(kind<5.5){float seam=pow(rid(q*.66),15.);col=mix(base,vec3(.18,.105,.35),.53);glow=vec3(.46,.18,.94)*seam*.8+vec3(.71,.45,1.)*pow(seam,5.)*.4;rough=.24;}
else if(kind<6.5){col=mix(base,vec3(.16,.12,.23),.33);glow=vec3(.45,.31,.8)*pow(rid(p*12.),18.)*.34;rough=.53;}
else{float hot=pow(rid(p*7.+warp(p*4.)*3.),10.);col=base*.83;glow=vec3(1.,.22,.055)*hot*.85+vec3(.9,.58,.4)*pow(hot,3.);rough=.65;}
vec3 normal=normalize(cross(dFdx(vW),dFdy(vW)));if(!gl_FrontFacing)normal=-normal;vec3 light=normalize(vec3(-12.,13.,8.)-vW);vec3 view=normalize(cameraPosition-vW);float diff=max(0.,dot(normal,light));float rim=pow(1.-abs(dot(normal,view)),3.);float spec=pow(max(0.,dot(normal,normalize(light+view))),mix(84.,9.,rough));vec3 lit=col*(.28+diff*1.37)+tint*rim*.19+vec3(.9,.8,1.)*spec*(1.-rough)*.65+glow;
lit=1.-exp(-lit*1.45);gl_FragColor=vec4(lit,1.);}`;

// Multiple independently moving spherical cloud layers; terrain is separate real geometry.
export const cloudVertex=`varying vec3 p,N,V;void main(){p=normalize(position);vec4 mv=modelViewMatrix*vec4(position,1.);N=normalize(normalMatrix*normal);V=normalize(-mv.xyz);gl_Position=projectionMatrix*mv;}`;
export const cloudFragment=`uniform float time,kind,layer;uniform vec3 tint;varying vec3 p,N,V;${geology}
void main(){vec3 q=normalize(p);vec3 x=q*(3.1+layer*3.4)+vec3(time*.008,layer*9.,0.);float flow=fb(x+warp(x*1.2)*2.7);float detail=fb(x*4.+warp(x)*2.);float density=smoothstep(.43,.69,flow*.85+detail*.15);float facing=abs(dot(normalize(N),normalize(V)));float rim=pow(1.-facing,2.);float day=.55+.45*max(0.,dot(q,normalize(vec3(-.5,.7,.4))));vec3 color=mix(vec3(.22,.23,.34),vec3(.8,.75,.94),day);if(kind>1.5&&kind<2.5)color=mix(color,vec3(.43,.25,.29),.36);if(kind>3.5&&kind<4.5)color=mix(color,vec3(.48,.79,.87),.25);float coverage=kind>2.5&&kind<3.5?.55:kind>3.5&&kind<4.5?.32:1.;float alpha=density*(layer<.5?.58:.31)*coverage+rim*.05;gl_FragColor=vec4(color,alpha);}`;
