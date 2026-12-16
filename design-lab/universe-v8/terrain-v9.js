import * as T from '../world/vendor/build/three.module.min.js';
const frac=x=>x-Math.floor(x),mix=(a,b,t)=>a+(b-a)*t;
function hash(x,y,z){x=frac(x*.3183099+.11)*17;y=frac(y*.3183099+.71)*17;z=frac(z*.3183099+.23)*17;return frac(x*y*z*(x+y+z))}
function noise(x,y,z){let a=Math.floor(x),b=Math.floor(y),c=Math.floor(z);x=frac(x);y=frac(y);z=frac(z);x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);return mix(mix(mix(hash(a,b,c),hash(a+1,b,c),x),mix(hash(a,b+1,c),hash(a+1,b+1,c),x),y),mix(mix(hash(a,b,c+1),hash(a+1,b,c+1),x),mix(hash(a,b+1,c+1),hash(a+1,b+1,c+1),x),y),z)}
function fb(x,y,z){let a=.54,s=0;for(let j=0;j<5;j++){s+=a*noise(x,y,z);x=x*2.03+7.4;y=y*2.03+13.8;z=z*2.03+3.1;a*=.49}return s}
function warp(x,y,z){return [fb(x+3.1,y,z+7)-.5,fb(x,y+11,z+2)-.5,fb(x+7,y+2,z+5)-.5]}
function warped(x,y,z,f,w,m){let d=warp(x*w,y*w,z*w);return fb(x*f+d[0]*m,y*f+d[1]*m,z*f+d[2]*m)}
function height(x,y,z,k){if(k===0)return (fb(x*6,y*6,z*6)-.5)*.035;let a=warped(x,y,z,3.4,3.1,1.3),crest=Math.pow(1-Math.abs(2*warped(x,y,z,8,6,2)-1),3),ridge=Math.pow(1-Math.abs(2*warped(x,y,z,22,9,3)-1),4);let e=(mix(a,Math.floor(a*12)/12,.43)-.48)*.28+crest*.065+ridge*.025;if(k===2)return e*1.45-.055*Math.exp(-Math.abs(a-.49+.018*Math.sin(y*20+z*15))*45);return e*[1,.85,1,.73,.75,1.35,.48,1.5][k]}
const cache=new Map();
export function terrainGeometry(kind,detail=false){const key=kind+':'+detail;if(cache.has(key))return cache.get(key);const g=new T.SphereGeometry(1,detail?144:72,detail?100:48),p=g.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i),r=1+height(x,y,z,kind);let sx=1,sy=1,sz=1;if(kind===1){sx=1.055;sy=.94;sz=1.055}else if(kind===7){sx=1.12;sy=.88;sz=.98; r*=1+.065*Math.sin(x*5+y*4)*Math.cos(z*7)}p.setXYZ(i,x*r*sx,y*r*sy,z*r*sz)}g.computeVertexNormals();g.computeBoundingSphere();cache.set(key,g);return g}
