import * as T from './vendor/build/three.module.min.js';
const TAU=Math.PI*2;
function grain(kind){const n=128,a=new Uint8Array(n*n*4);let seed=783;for(let y=0;y<n;y++)for(let x=0;x<n;x++){seed=(seed*1664525+1013904223)>>>0;let r=seed/4294967296;let v=kind==='metal'?150+55*Math.sin(y*2.7)+25*r:180+45*r;let j=(y*n+x)*4;a[j]=a[j+1]=a[j+2]=v;a[j+3]=255}const tex=new T.DataTexture(a,n,n);tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.repeat.set(3,3);tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.needsUpdate=true;return tex}
export function makeArk(){const root=new T.Group(),spine=new T.Group(),deckA=new T.Group(),deckB=new T.Group(),paths=new T.Group(),halo=new T.Group();root.add(spine,deckA,deckB,paths,halo);
const mat=(c,m,r,extra={})=>new T.MeshStandardMaterial({color:c,metalness:m,roughness:r,...extra});
const ceramic=mat('#d3d5c7',.08,.46,{bumpMap:grain('ceramic'),bumpScale:.015}),alloy=mat('#8b9b99',.86,.33,{roughnessMap:grain('metal')}),dark=mat('#202f35',.75,.39),copper=mat('#b77b4c',.8,.32),glass=new T.MeshPhysicalMaterial({color:'#16404a',metalness:.47,roughness:.18,clearcoat:1,clearcoatRoughness:.14}),light=mat('#b4e9d6',.18,.4,{emissive:'#8cdbc1',emissiveIntensity:.8}),amber=mat('#dfae7d',.3,.36,{emissive:'#bc7840',emissiveIntensity:.4}),black=mat('#0c171b',.25,.55);
function mesh(g,geo,m,x=0,y=0,z=0){const o=new T.Mesh(geo,m);o.position.set(x,y,z);g.add(o);return o}
function shell(g,m,points,h,bevel=.055){const s=new T.Shape();s.moveTo(...points[0]);points.slice(1).forEach(p=>s.lineTo(...p));s.closePath();const ge=new T.ExtrudeGeometry(s,{depth:h,bevelEnabled:true,bevelSize:bevel,bevelThickness:bevel,bevelSegments:2,curveSegments:8});ge.rotateX(-Math.PI/2);ge.translate(0,-h/2,0);return mesh(g,ge,m)}
function box(g,m,w,h,d,x,y,z){return mesh(g,new T.BoxGeometry(w,h,d),m,x,y,z)}
function cyl(g,m,r1,r2,h,y,n=24){return mesh(g,new T.CylinderGeometry(r1,r2,h,n),m,0,y,0)}
function rod(g,m,a,b,r=.025){const A=new T.Vector3(...a),B=new T.Vector3(...b),d=B.clone().sub(A),o=mesh(g,new T.CylinderGeometry(r,r,d.length(),8),m);o.position.copy(A).add(B).multiplyScalar(.5);o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize());return o}
function curve(g,m,pts,r=.022){return mesh(g,new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(...p))),32,r,6,false),m)}
// Architectural spine: faceted ceramic fuselage with a dark central chamber and stacked heat sinks.
const profile=[[.04,-2.17],[.24,-1.94],[.30,-1.38],[.52,-.95],[.61,-.38],[.52,.03],[.62,.44],[.44,1.04],[.30,1.63],[.12,2.10],[.03,2.24]].map(p=>new T.Vector2(...p));
mesh(spine,new T.LatheGeometry(profile,12),dark);
cyl(spine,glass,.52,.52,.62,0,24);cyl(spine,alloy,.61,.61,.09,.36);cyl(spine,alloy,.61,.61,.09,-.36);cyl(spine,copper,.32,.40,.16,1.18,12);cyl(spine,ceramic,.14,.31,.56,1.58,12);cyl(spine,alloy,.31,.18,.42,-1.62,12);
for(let i=0;i<8;i++){let a=i*TAU/8;let v=[Math.cos(a),Math.sin(a)];const fin=shell(spine,i%2?alloy:ceramic,[[.36,-.095],[.76,-.075],[.87,.02],[.64,.10],[.36,.085]],.78,.025);fin.rotation.y=-a;fin.position.y=i%2?.70:-.70;rod(spine,light,[v[0]*.57,-.27,v[1]*.57],[v[0]*.57,.27,v[1]*.57],.016)}
for(let j=0;j<6;j++)cyl(spine,j===0?copper:dark,.35,.35,.038,-1.34-j*.063,16);
// Each work domain is a pair of sweeping open wings. Their boundaries never cross the central chamber.
function wings(g,scale,phase){g.scale.setScalar(scale);g.rotation.y=phase;
for(const side of [-1,1]){
const w=new T.Group();w.rotation.y=side===1?0:Math.PI;g.add(w);
const base=[[.48,-.19],[.94,-.42],[1.47,-.80],[2.18,-.94],[2.76,-.54],[3.05,-.12],[2.72,.20],[2.15,.30],[1.50,.22],[.88,.11]];
shell(w,dark,base,.19,.035);
const outer=[[.80,-.26],[1.48,-.70],[2.17,-.84],[2.69,-.49],[2.88,-.14],[2.57,.04],[2.10,.12],[1.47,.08],[.88,-.02]];
const o=shell(w,ceramic,outer,.18,.065);o.position.y=.16;
const lower=shell(w,alloy,[[1.05,-.18],[1.60,-.54],[2.19,-.67],[2.64,-.36],[2.69,-.13],[2.06,-.08],[1.55,-.14]],.06,.018);lower.position.y=-.14;
const glaze=shell(w,glass,[[1.14,-.19],[1.66,-.51],[2.18,-.65],[2.48,-.45],[2.62,-.20],[2.12,-.18],[1.59,-.09]],.045,.022);glaze.position.y=.30;
const seam=shell(w,copper,[[2.51,-.47],[2.76,-.26],[2.88,-.13],[2.67,-.08],[2.53,-.24]],.05,.012);seam.position.y=.23;
for(let j=0;j<5;j++){const x=1.35+j*.23,z=-.22-Math.sin(j/5*Math.PI)*.19;const v=box(w,dark,.028,.045,.30,x,.335,z);v.rotation.y=-.24;box(w,alloy,.038,.025,.18,x,.365,z+.03)}
for(let j=0;j<6;j++){const x=1.48+j*.19;const v=box(w,black,.12,.08,.32,x,-.09,-.55+Math.abs(j-3)*.035);v.rotation.y=.14}
for(let j=0;j<3;j++){const x=1.47+j*.43;const pod=shell(w,j===1?alloy:ceramic,[[x,-.09],[x+.30,-.12],[x+.40,.06],[x+.20,.16],[x,.12]],.10,.027);pod.position.y=.27;box(w,light,.12,.03,.028,x+.16,.347,.10)}
curve(w,copper,[[.55,-.13,.10],[1.12,-.14,.20],[1.9,-.14,.30],[2.7,-.10,.16]],.021);curve(w,light,[[.94,.24,-.13],[1.48,.30,-.04],[2.04,.31,.03],[2.55,.27,-.04]],.012);
rod(w,alloy,[.43,-.15,0],[1.24,-.35,-.24],.072);rod(w,alloy,[1.24,-.35,-.24],[2.36,-.22,-.34],.044);
}
}
wings(deckA,1,.13);wings(deckB,.79,Math.PI*.53);deckA.position.y=.66;deckB.position.y=-.66;
for(let i=0;i<4;i++){let a=i*TAU/4;curve(paths,i%2?amber:light,[[.48*Math.cos(a),.12,.48*Math.sin(a)],[.85*Math.cos(a),.42,.85*Math.sin(a)],[1.65*Math.cos(a),.66,1.65*Math.sin(a)]],.026)}
paths.visible=false;
for(const [a,b] of [[.2,1.7],[3.35,5.5]]){const pts=[];for(let j=0;j<=32;j++){let t=a+(b-a)*j/32;pts.push([Math.cos(t)*3.05,Math.sin(t*2)*.10,Math.sin(t)*3.05])}curve(halo,alloy,pts,.016)}
// Bake all meshes into material buckets in each independently moving group.
// All attributes are position, normal and uv. Non-indexed geometry ensures compatible topology.
function batch(group){group.updateMatrixWorld(true);const inv=group.matrixWorld.clone().invert(),groups=new Map(),old=[];group.traverse(o=>{if(!o.isMesh)return;const m=o.material;if(Array.isArray(m))throw Error('Unexpected multi-material source');let geo=o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone();geo.applyMatrix4(inv.clone().multiply(o.matrixWorld));if(!groups.has(m))groups.set(m,[]);groups.get(m).push(geo);old.push(o)});for(const o of old){o.removeFromParent();o.geometry.dispose()}for(const [m,geos] of groups){let total=geos.reduce((n,g)=>n+g.attributes.position.count,0);let p=new Float32Array(total*3),n=new Float32Array(total*3),u=new Float32Array(total*2),off=0;for(const g of geos){p.set(g.attributes.position.array,off*3);n.set(g.attributes.normal.array,off*3);u.set(g.attributes.uv.array,off*2);off+=g.attributes.position.count;g.dispose()}const geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(p,3));geo.setAttribute('normal',new T.BufferAttribute(n,3));geo.setAttribute('uv',new T.BufferAttribute(u,2));geo.computeBoundingSphere();group.add(new T.Mesh(geo,m))}}
for(const g of [spine,deckA,deckB,paths,halo])batch(g);
return {root,spine,deckA,deckB,paths};
}
