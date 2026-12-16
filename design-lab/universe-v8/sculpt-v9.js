import * as T from '../world/vendor/build/three.module.min.js';
// Models are generated as meshes, with deterministic placement, not billboards.
const up=new T.Vector3(0,1,0),dummy=new T.Object3D();
const mat=(color,roughness=.58,metalness=.25,emissive=0x000000,emissiveIntensity=0)=>new T.MeshStandardMaterial({color,roughness,metalness,emissive,emissiveIntensity});
function point(rand){let y=rand()*2-1,a=rand()*Math.PI*2,s=Math.sqrt(1-y*y);return new T.Vector3(s*Math.cos(a),y,s*Math.sin(a))}
function batch(body,geo,material,items){if(!items.length)return;let m=new T.InstancedMesh(geo,material,items.length);items.forEach((d,i)=>{dummy.position.copy(d.p);dummy.quaternion.copy(d.q||new T.Quaternion());dummy.scale.set(...d.s);dummy.updateMatrix();m.setMatrixAt(i,dummy.matrix);if(d.c)m.setColorAt(i,new T.Color(d.c))});m.instanceMatrix.needsUpdate=true;body.add(m);return m}
function radial(n,p,s){return {p,q:new T.Quaternion().setFromUnitVectors(up,n),s}}
function ribbon(body,points,width,color,opacity=.7){let v=[],uv=[],idx=[];for(let i=0;i<points.length;i++){let p=points[i],t=points[Math.min(i+1,points.length-1)].clone().sub(points[Math.max(0,i-1)]).normalize(),n=p.clone().normalize(),side=new T.Vector3().crossVectors(t,n).normalize().multiplyScalar(width*(.65+.35*Math.sin(i/points.length*Math.PI)));for(let j of [-1,1]){let a=p.clone().addScaledVector(side,j);v.push(a.x,a.y,a.z);uv.push((j+1)/2,i/(points.length-1))}if(i<points.length-1){let a=i*2;idx.push(a,a+1,a+2,a+1,a+3,a+2)}}let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);let m=new T.ShaderMaterial({side:T.DoubleSide,transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{tint:{value:new T.Color(color)},strength:{value:opacity}},vertexShader:'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform vec3 tint;uniform float strength;varying vec2 v;void main(){float core=pow(sin(v.x*3.14159),4.);float pulse=.7+.3*sin(v.y*170.);gl_FragColor=vec4(mix(tint,vec3(1.),core*.55),strength*core*pulse);}'});body.add(new T.Mesh(g,m))}
function stoneGeometry(){const g=new T.IcosahedronGeometry(1,1),p=g.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i),r=1+.14*Math.sin(x*13+y*9+z*5)+.10*Math.sin(z*17+x*4);p.setXYZ(i,x*r,y*r,z*r)}g.computeVertexNormals();return g}
const stone=stoneGeometry();
const crystal=new T.CylinderGeometry(.09,.46,1,6,1,false);
const needle=new T.ConeGeometry(.32,1,5);
const box=new T.BoxGeometry(1,1,1);
export function sculpt(body,i,r,rand){
 if(i===0){ // A crown of independent magnetic arcs with physical luminous membranes.
   for(let j=0;j<7;j++){let spin=j*2.399,rot=new T.Euler(.65+j*.61,spin,j*.39),p=[];for(let k=0;k<=160;k++){let u=k/160,theta=u*2.7,rr=r*(.68+1.19*Math.sin(Math.PI*u));let v=new T.Vector3(rr*Math.cos(theta),.26*r*Math.sin(u*5.6),rr*Math.sin(theta));v.applyEuler(rot);p.push(v)}ribbon(body,p,.07*r,0xd2a4ff,.82)}
 }
 if(i===1){ // Polar auroral curtains and floating mineral platelets.
   for(let pole of [-1,1])for(let j=0;j<3;j++){let pts=[];for(let k=0;k<=170;k++){let a=k/170*Math.PI*2,lat=.58+.07*j+.035*Math.sin(a*9+j),rr=r*(1.075+.045*Math.sin(a*13));pts.push(new T.Vector3(rr*Math.cos(lat)*Math.cos(a),pole*rr*Math.sin(lat),rr*Math.cos(lat)*Math.sin(a)))}ribbon(body,pts,.028*r,j===1?0xa5b8ff:0xc39bff,.56)}
   let rocks=[];for(let k=0;k<56;k++){let n=point(rand);rocks.push(radial(n,n.clone().multiplyScalar(r*(.99+rand()*.045)),[r*.08,r*(.025+rand()*.06),r*.065]))}batch(body,stone,mat(0x626b83,.85,.12),rocks);
 }
 if(i===2){ // Raised fractured tectonic plates, elongated escarpments and amber vents.
   let rocks=[],vents=[];for(let k=0;k<118;k++){let n=point(rand),h=.018+rand()*.07;if(k%5===0){vents.push(radial(n,n.clone().multiplyScalar(r*1.015),[r*.016,r*.033,r*.016]));continue}rocks.push(radial(n,n.clone().multiplyScalar(r*(1.015+h*.12)),[r*(.06+rand()*.10),r*h,r*(.035+rand()*.055)]))}batch(body,stone,mat(0x4d4557,.9,.10),rocks);batch(body,needle,mat(0xff8c33,.45,.15,0xff4210,.8),vents);
 }
 if(i===3){ // City districts with towers, stepped bases, luminous roof spires and transit rings.
   let bases=[],towers=[],caps=[],spires=[];for(let city=0;city<21;city++){let n=point(rand),t=new T.Vector3().crossVectors(n,Math.abs(n.y)>.9?new T.Vector3(1,0,0):up).normalize(),b=new T.Vector3().crossVectors(n,t).normalize();for(let k=0;k<38;k++){let x=(rand()-.5)*.28,y=(rand()-.5)*.28,nn=n.clone().addScaledVector(t,x).addScaledVector(b,y).normalize();let h=r*(.025+Math.pow(rand(),2)*.105),w=r*(.010+rand()*.013);let at=nn.clone().multiplyScalar(r*1.027);bases.push(radial(nn,at.clone(),[w*1.8,r*.012,w*1.8]));towers.push(radial(nn,at.clone().addScaledVector(nn,h*.48),[w,h,w]));caps.push(radial(nn,at.clone().addScaledVector(nn,h),[w*.8,r*.004,w*.8]));if(k%7===0)spires.push(radial(nn,at.clone().addScaledVector(nn,h+r*.022),[w*.52,r*.05,w*.52]))}}
   // Monumental districts: terraced foundations, slender citadels and elevated causeways.
   const decks=[],citadels=[],bridges=[],beacons=[];for(let j=0;j<7;j++){let n=point(rand),axis=new T.Vector3().crossVectors(n,Math.abs(n.y)>.9?new T.Vector3(1,0,0):up).normalize();let at=n.clone().multiplyScalar(r*1.055);for(let l=0;l<4;l++){let w=r*(.17-l*.031),h=r*.017;decks.push(radial(n,at.clone().addScaledVector(n,l*h),[w,h,w*.82]))}let h=r*.20;citadels.push(radial(n,at.clone().addScaledVector(n,r*.065+h*.5),[r*.033,h,r*.033]));citadels.push(radial(n,at.clone().addScaledVector(n,r*.065+h),[r*.071,r*.024,r*.071]));beacons.push(radial(n,at.clone().addScaledVector(n,r*.065+h+r*.038),[r*.034,r*.075,r*.034]));for(let k=0;k<3;k++){let v=axis.clone().applyAxisAngle(n,k*2.094),q=new T.Quaternion().setFromUnitVectors(up,n);q.multiply(new T.Quaternion().setFromAxisAngle(up,k*2.094));bridges.push({p:at.clone().addScaledVector(v,r*.12).addScaledVector(n,r*.026),q,s:[r*.025,r*.015,r*.24]});}}
   batch(body,box,mat(0x83869f,.51,.39),decks);batch(body,box,mat(0xc1bed1,.29,.57),citadels);batch(body,box,mat(0x8e819c,.58,.43,0xd2ae84,.18),bridges);batch(body,needle,mat(0xe6c9fd,.30,.32,0xc5a0ff,.45),beacons);
   batch(body,box,mat(0x646a81,.75,.24),bases);batch(body,box,mat(0xb6b4c5,.40,.43),towers);batch(body,box,mat(0xf8d49e,.45,.12,0xf4b872,.8),caps);batch(body,needle,mat(0xddd9ec,.35,.5,0xb6a3ff,.2),spires);
   for(let j=0;j<4;j++){let p=[];for(let k=0;k<=150;k++){let a=k/150*6.283,rr=r*1.09;p.push(new T.Vector3(rr*Math.cos(a),r*.12*Math.sin(a*2+j)+r*.07*(j-1.5),rr*Math.sin(a)))}ribbon(body,p,r*.009,0xe5bc80,.52)}
 }
 if(i===4){ // Rivers of opalescent material follow curved terrain.
   for(let j=0;j<8;j++){let p=[],tilt=new T.Euler(j*.44,j*.69,j*.22);for(let k=0;k<=190;k++){let a=k/190*6.283,lat=.30*Math.sin(a*2+j)+.15*Math.sin(a*5+j),rr=r*(1.047+.008*Math.sin(a*8));let v=new T.Vector3(rr*Math.cos(lat)*Math.cos(a),rr*Math.sin(lat),rr*Math.cos(lat)*Math.sin(a));v.applyEuler(tilt);p.push(v)}ribbon(body,p,r*(j%3===0?.036:.016),[0xc9a6ff,0x8ed6f1,0xa3f3d9,0xf0b5d7][j%4],.72)}
 }
 if(i===5){ // Hexagonal prisms, clustered crystal growth, crystalline archive.
   let items=[],tips=[];for(let cluster=0;cluster<19;cluster++){let n=point(rand);for(let k=0;k<6;k++){let nn=n.clone().addScaledVector(point(rand),.14).normalize(),h=r*(.08+Math.pow(rand(),1.5)*.37),w=r*(.038+rand()*.048);let d=radial(nn,nn.clone().multiplyScalar(r*1.01+h*.40),[w*2,h,w*2]);d.c=[0xb786ee,0x9169d5,0xd5b5ff,0x7161aa][(cluster+k)%4];items.push(d);tips.push(radial(nn,nn.clone().multiplyScalar(r*1.01+h*.92),[w*1.04,h*.23,w*1.04]))}}batch(body,crystal,mat(0xffffff,.18,.46,0x6940b0,.24),items);batch(body,needle,mat(0xe6d0ff,.12,.40,0xb181ef,.24),tips);
 }
 if(i===6){ // Physical intertwined orbital structures rather than wire circles.
   for(let j=0;j<2;j++){let p=[];for(let k=0;k<=200;k++){let a=k/200*6.283,rr=r*(1.55+.24*Math.cos(a));let v=new T.Vector3(rr*Math.cos(a),r*.39*Math.sin(a*2+j*Math.PI),rr*Math.sin(a));v.applyEuler(new T.Euler(j*.81,.42,j*.52-.3));p.push(v)}let curve=new T.CatmullRomCurve3(p);let mesh=new T.Mesh(new T.TubeGeometry(curve,180,r*.016,6,true),mat(j?0xd5b6e9:0x918da9,.31,.68,0x8b6bc3,.14));body.add(mesh);ribbon(body,p,r*.045,j?0xe3b4e9:0xbab1ff,.62)}
 }
 if(i===7){ // An accretion belt of individually shaped and shaded stones.
   let rocks=[];for(let k=0;k<380;k++){let a=rand()*6.283,rr=r*(1.21+Math.pow(rand(),1.5)*1.48),sz=r*(.012+Math.pow(rand(),3)*.09),p=new T.Vector3(rr*Math.cos(a),r*.13*(rand()-.5),rr*Math.sin(a));let q=new T.Quaternion().setFromEuler(new T.Euler(rand()*6,rand()*6,rand()*6));rocks.push({p,q,s:[sz,sz*(.45+rand()),sz*(.7+rand()*.7)],c:[0x625768,0x867182,0xa98c85,0x4b4b60][k%4]})}batch(body,stone,mat(0xffffff,.9,.12),rocks);
   for(let j=0;j<5;j++){let p=[];for(let k=0;k<=190;k++){let a=k/190*6.283,rr=r*(1.22+j*.19+.04*Math.sin(a*5+j));p.push(new T.Vector3(rr*Math.cos(a),r*.035*Math.sin(a*3),rr*Math.sin(a)))}ribbon(body,p,r*.022,[0xe3a38f,0xf0d1b6,0xa895ce][j%3],.43)}
 }
}
