import * as T from '../world/vendor/build/three.module.min.js';
const V=(x,y,z)=>new T.Vector3(x,y,z), Y=V(0,1,0);
const material=(color,roughness=.65,metalness=.2,emissive=0,emissiveIntensity=0)=>new T.MeshStandardMaterial({color,roughness,metalness,emissive,emissiveIntensity});
const mesh=(parent,geo,mat,p,s)=>{let m=new T.Mesh(geo,mat);if(p)m.position.copy(p);if(s)m.scale.set(...s);parent.add(m);return m};
const arc=(n,fn)=>Array.from({length:n+1},(_,i)=>fn(i/n));
function ribbonGeometry(n,m,fn){let p=[],uv=[],idx=[];for(let a=0;a<=n;a++)for(let b=0;b<=m;b++){let q=fn(a/n,b/m);p.push(q.x,q.y,q.z);uv.push(b/m,a/n);if(a<n&&b<m){let i=a*(m+1)+b;idx.push(i,i+m+1,i+1,i+1,i+m+1,i+m+2)}}let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();return g}
function filament(parent,points,color,opacity){let g=new T.BufferGeometry().setFromPoints(points);let m=new T.LineBasicMaterial({color,transparent:true,opacity,depthWrite:false,blending:T.AdditiveBlending});parent.add(new T.Line(g,m))}
const starShapes=[
 [0.10,.22,1.14,.62,.34],[1.16,-.26,1.48,.77,-.3],[2.36,.41,1.26,.54,.5],[3.57,-.42,1.34,.68,-.25],[4.75,.27,1.39,.60,.22],[5.73,-.19,1.06,.49,-.46]];
export function masterpieceStar(body,r){
 const plume=new T.Group();plume.rotation.set(1.06,.15,.12);body.add(plume);
 for(let i=0;i<starShapes.length;i++){const [rot,tilt,len,width,curl]=starShapes[i],g=new T.Group();g.rotation.set(tilt,rot,.30*Math.sin(rot));plume.add(g);
 // individually shaped radial plume, folds converge into a luminous heart and curl outward.
 function form(t,v){let u=v*2-1,rr=r*(.25+len*Math.pow(t,.8)),a=.27+curl*t+.40*t*t+u*width*Math.pow(Math.sin(Math.PI*t),.70),z=r*(.10+Math.sin(t*Math.PI)*.36+.24*t*t+u*.26*Math.sin(Math.PI*t)+.10*Math.sin(u*4+t*5));return V(rr*Math.cos(a),z,rr*Math.sin(a))}
 let geom=ribbonGeometry(100,36,form);
 let mat=new T.ShaderMaterial({side:T.DoubleSide,transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{time:{value:0},phase:{value:i*1.7}},vertexShader:'varying vec2 v;uniform float time,phase;void main(){v=uv;vec3 p=position;p.y+=.024*sin(uv.y*12.+uv.x*6.+time*.38+phase)*sin(uv.y*3.14159);gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);}',fragmentShader:`uniform float time,phase;varying vec2 v;
 float h(vec2 x){return fract(sin(dot(x,vec2(127.1,311.7)))*43758.5453);}
 float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
 void main(){float u=v.x,t=v.y;float edge=pow(sin(u*3.14159),.55)*pow(sin(t*3.14159),.43);float warp=n(vec2(u*5.,t*7.+phase));float veins=pow(.5+.5*sin(u*122.+warp*15.+t*5.),10.);float cloud=.62*n(vec2(u*13.+warp*6.,t*7.-time*.08))+.25*n(vec2(u*31.+warp*9.,t*15.+phase))+.13*n(vec2(u*76.,t*40.));float energy=exp(-t*2.1);float knot=smoothstep(.40,.83,cloud);vec3 col=mix(vec3(.12,.025,.43),vec3(.70,.28,1.),knot);col=mix(col,vec3(1.,.81,.97),clamp(veins*energy*.8+knot*.35,0.,1.));float a=edge*(.07+.30*pow(knot,1.3)+.31*veins)*(.73+.82*energy);gl_FragColor=vec4(col,a);}`});
 let p=mesh(g,geom,mat);p.userData.flow=true;
 for(let j=0;j<9;j++){let u=.10+j*.10;filament(g,arc(120,t=>form(t,u)),j%3===0?0xf4baff:0xa777eb,j%3===0?.23:.065)}
 }
 // interior corona and a few bright arch filaments, independent of outer petal shape.
 const glow=new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.FrontSide,vertexShader:'varying vec3 N,V;void main(){vec4 p=modelViewMatrix*vec4(position,1.);N=normalize(normalMatrix*normal);V=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',fragmentShader:'varying vec3 N,V;void main(){float d=max(0.,dot(normalize(N),normalize(V)));gl_FragColor=vec4(.83,.37,1.,pow(d,4.)*.28);}'});
 mesh(body,new T.SphereGeometry(r*.64,48,32),glow);
 return plume;
}
export const CITY_NORMAL=V(-.82,.24,.52).normalize();
function islandGeo(w,d,h,seed){let p=[],idx=[],n=32;for(let l=0;l<4;l++){let scale=[.45,.85,1,.88][l],y=[-h,-h*.50,-h*.07,0][l];for(let j=0;j<n;j++){let a=j*2*Math.PI/n,k=1+.15*Math.sin(a*5+seed)+.08*Math.cos(a*9-seed);p.push(Math.cos(a)*w*scale*k,y+((l===1||l===2)?h*.08*Math.sin(a*11+seed):0),Math.sin(a)*d*scale*k)}}for(let l=0;l<3;l++)for(let j=0;j<n;j++){let a=l*n+j,b=l*n+(j+1)%n,c=a+n,d=b+n;idx.push(a,c,b,b,c,d)}p.push(0,0,0);let center=p.length/3-1;for(let j=0;j<n;j++)idx.push(center,3*n+(j+1)%n,3*n+j);let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(idx);g.computeVertexNormals();let color=[];const pAttr=g.attributes.position;for(let j=0;j<pAttr.count;j++){let y=pAttr.getY(j),x=pAttr.getX(j),z=pAttr.getZ(j),strata=.70+.22*Math.sin(90*y/h+9*x/w+seed)+.10*Math.sin(21*z/d);let a=y>-.01*h?1.15:Math.max(.43,strata);color.push(a,a*.97,a*1.09);}g.setAttribute("color",new T.Float32BufferAttribute(color,3));return g}
function tower(g,x,z,h,w,base,mats){const [dark,stone,metal,gold]=mats;let p=V(x,base+h*.5,z);mesh(g,new T.CylinderGeometry(w*.50,w,h,6),stone,p);mesh(g,new T.CylinderGeometry(w*.78,w*.78,h*.12,6),dark,V(x,base+h*.18,z));for(let j=1;j<5;j++)mesh(g,new T.CylinderGeometry(w*(.92-j*.055),w*(.92-j*.055),Math.min(.006,h*.055),6),gold,V(x,base+h*j/5,z));mesh(g,new T.ConeGeometry(w*.60,h*.26,6),metal,V(x,base+h*1.12,z));}
function bridge(g,a,b,w,mat,light){let points=arc(28,t=>a.clone().lerp(b,t).add(V(0,.032*Math.sin(Math.PI*t),0)));let c=new T.CatmullRomCurve3(points);mesh(g,new T.TubeGeometry(c,36,w,5,false),mat);for(let j=0;j<2;j++){let pts=points.map(p=>p.clone().add(V(0,w*.63,(j-.5)*w*1.5)));filament(g,pts,light,.9)}}
function fall(g,x,y,z,w,h){let geom=ribbonGeometry(30,10,(t,u)=>V(x+(u-.5)*w*(1+.65*t),y-h*t,z+.028*t*t+.012*Math.sin(u*12+t*7)));let mat=new T.ShaderMaterial({side:T.DoubleSide,transparent:true,depthWrite:false,uniforms:{time:{value:0}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform float time;varying vec2 v;void main(){float f=.5+.5*sin(v.x*74.+sin(v.y*20.-time*1.5)*1.7);float m=pow(sin(v.x*3.14159),.6)*(1.-pow(v.y,6.));gl_FragColor=vec4(mix(vec3(.22,.39,.64),vec3(.83,.87,1.),f),m*(.25+.48*f));}'});let m=mesh(g,geom,mat);m.userData.flow=true;return m}
export function masterpieceCity(body,r){
 const group=new T.Group();group.position.copy(CITY_NORMAL.clone().multiplyScalar(r*1.04));group.quaternion.setFromUnitVectors(Y,CITY_NORMAL);body.add(group);const localKey=new T.PointLight(0xd5d9ff,4.1,r*3.2,1.4);localKey.position.set(r*.45,r*.85,r*.60);group.add(localKey);const localFill=new T.PointLight(0xe2a4f0,1.2,r*2.5,1.5);localFill.position.set(-r*.62,r*.52,-r*.25);group.add(localFill);
 const cliff=material(0x777587,.86,.08,0x24203b,.24),dark=material(0x414860,.74,.24,0x25243c,.22),stone=material(0xaaaec1,.52,.30,0x45465c,.18),metal=material(0xd4d1e0,.34,.44,0x4b4669,.17),gold=material(0xffd5a1,.45,.22,0xe7ac68,.8),mats=[dark,stone,metal,gold];
 // deliberately placed skyline: a large central tier, two terraces and a distant low district.
 cliff.vertexColors=true;const platforms=[{x:0,z:0,y:.13,w:.34,d:.25,h:.16},{x:-.32,z:.11,y:.055,w:.22,d:.16,h:.14},{x:.32,z:-.08,y:.09,w:.23,d:.17,h:.16},{x:.08,z:-.31,y:.12,w:.19,d:.15,h:.14}];
 for(let i=0;i<platforms.length;i++){let q=platforms[i],x=q.x*r,z=q.z*r,y=q.y*r;mesh(group,islandGeo(q.w*r,q.d*r,q.h*r,i*3),cliff,V(x,y,z));mesh(group,new T.CylinderGeometry(q.w*r*.77,q.w*r*.85,r*.015,12),dark,V(x,y+r*.006,z),[1,1,q.d/q.w]);for(let k=0;k<7;k++){let a=k*2.399+i,w=r*(.013+.007*Math.sin(k*2+i)),h=r*(.065+.05*Math.sin(k*3+i));tower(group,x+Math.cos(a)*q.w*r*.53,z+Math.sin(a)*q.d*r*.53,h,w,y+r*.015,mats)}if(i===0){tower(group,x,z,r*.32,r*.055,y+.015,mats);for(let j=0;j<3;j++){let a=j*2.094;tower(group,x+Math.cos(a)*r*.10,z+Math.sin(a)*r*.10,r*.19,r*.029,y+.012,mats)}}else tower(group,x,z,r*.16,r*.027,y+.012,mats);for(let k=0;k<2;k++)fall(group,x+(k-.5)*q.w*r*.65,y-.008,z+q.d*r*.83,r*.038,r*.19)}
 const p=platforms.map(q=>V(q.x*r,(q.y+.025)*r,q.z*r));for(let j=1;j<4;j++)bridge(group,p[0],p[j],r*.018,stone,0xffd0a0);
 return group;
}
