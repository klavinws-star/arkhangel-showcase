import * as T from '../world/vendor/build/three.module.min.js';
// Linear scene capture, half-resolution optical bloom, restrained film response.
// The scene remains real-time geometry; no baked background or image substitutions.
export function cinema(renderer){
 const sceneTarget=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:true,minFilter:T.LinearFilter,magFilter:T.LinearFilter});
 const a=new T.WebGLRenderTarget(1,1,{type:T.HalfFloatType,depthBuffer:false}),b=a.clone();
 const screen=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,0,1);
 const vertexShader='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
 const make=(uniforms,fragmentShader)=>new T.ShaderMaterial({uniforms,vertexShader,fragmentShader,depthTest:false,depthWrite:false,toneMapped:false});
 const extract=make({src:{value:sceneTarget.texture}},`uniform sampler2D src;varying vec2 v;void main(){vec3 c=texture2D(src,v).rgb;float l=max(c.r,max(c.g,c.b));float w=smoothstep(.52,1.05,l);gl_FragColor=vec4(c*w,1.);}`);
 const blur=make({src:{value:null},stepUV:{value:new T.Vector2()}},`uniform sampler2D src;uniform vec2 stepUV;varying vec2 v;void main(){vec3 c=texture2D(src,v).rgb*.227027;c+=(texture2D(src,v+stepUV*1.384615).rgb+texture2D(src,v-stepUV*1.384615).rgb)*.316216;c+=(texture2D(src,v+stepUV*3.230769).rgb+texture2D(src,v-stepUV*3.230769).rgb)*.070270;gl_FragColor=vec4(c,1.);}`);
 const finish=make({src:{value:sceneTarget.texture},glow:{value:a.texture},exposure:{value:1.08},bloom:{value:.33},warmth:{value:0},clock:{value:0}},`uniform sampler2D src,glow;uniform float exposure,bloom,warmth,clock;varying vec2 v;
 float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
 void main(){vec3 x=texture2D(src,v).rgb+texture2D(glow,v).rgb*bloom;x*=exposure;vec3 tint=mix(vec3(.97,.99,1.045),vec3(1.05,1.,.94),warmth);x*=tint;float l=dot(x,vec3(.2126,.7152,.0722));x=mix(vec3(l),x,.94);x=x/(1.+.31*x);x=pow(max(x,vec3(0.)),vec3(.91));float vig=1.-.23*smoothstep(.19,.76,length((v-.5)*vec2(1.1,.88)));float grain=(hash(gl_FragCoord.xy)-.5)*.012;gl_FragColor=vec4(max(vec3(0.),x*vig+grain),1.);}`);
 const quad=new T.Mesh(new T.PlaneGeometry(2,2),finish);quad.frustumCulled=false;screen.add(quad);
 let w=1,h=1;
 function draw(mat,target){quad.material=mat;renderer.setRenderTarget(target);renderer.render(screen,camera)}
 function resize(){const d=renderer.getDrawingBufferSize(new T.Vector2());w=d.x;h=d.y;sceneTarget.setSize(w,h);a.setSize(Math.max(1,w>>1),Math.max(1,h>>1));b.setSize(a.width,a.height)}
 function render(scene,camera,index){renderer.setRenderTarget(sceneTarget);renderer.render(scene,camera);draw(extract,a);blur.uniforms.src.value=a.texture;blur.uniforms.stepUV.value.set(1.8/a.width,0);draw(blur,b);blur.uniforms.src.value=b.texture;blur.uniforms.stepUV.value.set(0,1.8/a.height);draw(blur,a);finish.uniforms.warmth.value=index===2||index===7?.75:.12;finish.uniforms.bloom.value=index===0?.32:index===2||index===5?.34:.22;finish.uniforms.exposure.value=index===3?1.24:index<0?1.18:1.08;draw(finish,null)}
 return {resize,render};
}
