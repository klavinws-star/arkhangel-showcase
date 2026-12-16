(()=>{'use strict';
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)], tau=2*Math.PI, reduce=matchMedia('(prefers-reduced-motion: reduce)');
let mode='station',paused=reduce.matches,phase=0,layer=0,t=0,last=0,raf=0,px=0,py=0,visible=true;
const canvas={station:$('#station-canvas'),signal:$('#signal-canvas')},ctx={station:canvas.station.getContext('2d'),signal:canvas.signal.getContext('2d')};
const size={};function fit(k){let c=canvas[k],r=c.getBoundingClientRect();if(!r.width)return;let d=Math.min(devicePixelRatio||1,1.5);c.width=Math.round(r.width*d);c.height=Math.round(r.height*d);ctx[k].setTransform(d,0,0,d,0,0);size[k]=[r.width,r.height]}
function status(){ $('#motion').setAttribute('aria-pressed',String(paused));$('#motion').textContent=paused?'▶ Движение':'Ⅱ Пауза'}
function updateMode(k){mode=k;visible=true;$$('.direction').forEach(e=>e.hidden=e.id!==k);$$('[data-mode]').forEach(e=>e.setAttribute('aria-pressed',String(e.dataset.mode===k)));if(canvas[k])fit(k);render();schedule()}
$$('[data-mode]').forEach(b=>b.addEventListener('click',()=>updateMode(b.dataset.mode)));
$('.mark').addEventListener('click',e=>{e.preventDefault();updateMode('station')});
$('#motion').addEventListener('click',()=>{paused=!paused;status();render();schedule()});
reduce.addEventListener('change',e=>{paused=e.matches;status();schedule()});
document.addEventListener('visibilitychange',()=>{last=0;schedule()});
const ro=new ResizeObserver(()=>{if(canvas[mode]){fit(mode);render()}});Object.values(canvas).forEach(c=>ro.observe(c));
const io=new IntersectionObserver(es=>{for(const e of es)if(e.target===canvas[mode])visible=e.isIntersecting;schedule()});Object.values(canvas).forEach(c=>io.observe(c));
canvas.station.addEventListener('pointermove',e=>{let r=e.currentTarget.getBoundingClientRect();px=(e.clientX-r.left)/r.width-.5;py=(e.clientY-r.top)/r.height-.5;if(paused)render()});canvas.station.addEventListener('pointerleave',()=>{px=py=0;if(paused)render()});
const notes=[['Поручение','Обычный чат задаёт цель. Действия ограничены разрешённой рабочей областью.','ПОДТВЕРЖДЕНО / ОДИН СЦЕНАРИЙ'],['Рабочая среда','Цель исследования — отдельный экран, ввод и данные для каждого агента. Независимость двух обычных чатов ещё не принята.','ИССЛЕДОВАНИЕ'],['Проверяемый результат','В одном подтверждённом фоновом сценарии ввод и форматирование были прочитаны обратно.','ПОДТВЕРЖДЕНО / ОДИН СЦЕНАРИЙ']];
function setLayer(i){layer=i;$$('[data-layer]').forEach(e=>{let on=+e.dataset.layer===i;if(e.tagName.toLowerCase()==='button')e.setAttribute('aria-pressed',String(on));else e.classList.toggle('chosen',on)});$('#layer-title').textContent=notes[i][0];$('#layer-text').textContent=notes[i][1];$('#layer-status').textContent=notes[i][2]}
$$('[data-layer]').forEach(e=>{e.addEventListener('click',()=>setLayer(+e.dataset.layer));if(e.tagName.toLowerCase()!=='button')e.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();setLayer(+e.dataset.layer)}})});
const phrases=['Поручение из обычного чата становится входом в локальную систему исполнения.','Изолированный редактор выполнил ввод и форматирование. Это подтверждённый ограниченный сценарий.','Проверка читает результат обратно. Цель — перенос этой модели на профессиональные задачи.'];
$$('[data-signal]').forEach(b=>b.addEventListener('click',()=>{phase=+b.dataset.signal;$$('[data-signal]').forEach(e=>e.setAttribute('aria-pressed',String(e===b)));$('#signal-text').textContent=phrases[phase];render()}));
let seed=2035;function rand(){seed=(seed*1664525+1013904223)>>>0;return seed/4294967296}
const stars=Array.from({length:110},()=>[rand(),rand(),rand()]);
function station(){if(!size.station||!ctx.station)return;const g=ctx.station,[w,h]=size.station,s=Math.min(w,h)*.34,cx=w*.50,cy=h*.48;g.clearRect(0,0,w,h);
for(const [x,y,a] of stars){g.fillStyle='rgba(186,216,216,'+(.06+a*.26)+')';g.fillRect(x*w,y*h,a*1.4+.3,a*1.4+.3)}
const rot=t*.17+px*.7,tilt=.85+py*.45,ca=Math.cos(rot),sa=Math.sin(rot),ct=Math.cos(tilt),st=Math.sin(tilt);
function project(x,y,z){let X=x*ca-z*sa,Z=x*sa+z*ca,Y=y*ct-Z*st,Z2=y*st+Z*ct,k=4.7/(4.7-Z2);return[cx+X*s*k,cy+Y*s*k,Z2]}
const polys=[];function polygon(v,fill,stroke){let a=v.map(p=>project(...p));polys.push({a,fill,stroke,z:a.reduce((sum,p)=>sum+p[2],0)/a.length})}
function ring(r,width,y,n,material){for(let i=0;i<n;i++){let a=i/n*tau,b=(i+.90)/n*tau;let p=(r,v,Y)=>[Math.cos(v)*r,Y,Math.sin(v)*r];let lit=.5+.5*Math.cos(a+rot-.8);polygon([p(r-width,a,y),p(r,a,y),p(r,b,y),p(r-width,b,y)],material(lit,i),'#77908e66');polygon([p(r,a,y),p(r,a,y+.045),p(r,b,y+.045),p(r,b,y)],'rgba(35,61,65,.93)','#77908e33')}}
ring(1.31,.14,-.05,68,(l,i)=>i%11===0?'#cb986a':'rgb('+Math.round(68+l*100)+','+Math.round(96+l*100)+','+Math.round(98+l*91)+')');
ring(.99,.22,.18,24,(l,i)=>i%6===0?'#d4aa82':'rgb('+Math.round(47+l*106)+','+Math.round(75+l*106)+','+Math.round(78+l*110)+')');
ring(.56,.055,-.20,44,(l)=>'rgba(175,211,207,'+(.23+l*.60)+')');
for(let i=0;i<6;i++){let a=i*tau/6;let p=(r,o,y)=>[Math.cos(a+o)*r,y,Math.sin(a+o)*r];polygon([p(.30,-.07,0),p(.92,-.035,.12),p(.92,.035,.12),p(.30,.07,0)],'#758b88','#b5c3bb');polygon([p(.75,-.09,-.03),p(1.05,-.09,-.03),p(1.05,.09,-.03),p(.75,.09,-.03)],i===1?'#dba978':'#384e53','#a6bdb8')}
const core=Array.from({length:8},(_,i)=>[Math.cos(i*tau/8)*.29,-.36,Math.sin(i*tau/8)*.29]);for(let i=0;i<8;i++){let j=(i+1)%8;polygon([core[i],core[j],[core[j][0],.34,core[j][2]],[core[i][0],.34,core[i][2]]],i%2?'#91a7a1':'#4b6367','#b2c5be');}polygon(core,'#bdcfc5','#e6eee3');
polys.sort((a,b)=>a.z-b.z);for(const p of polys){g.beginPath();p.a.forEach((v,i)=>i?g.lineTo(v[0],v[1]):g.moveTo(v[0],v[1]));g.closePath();g.fillStyle=p.fill;g.fill();g.strokeStyle=p.stroke;g.lineWidth=.7;g.stroke()}
g.strokeStyle='#73949355';g.lineWidth=1;g.beginPath();g.arc(cx,cy,s*1.65,0,tau);g.stroke();g.setLineDash([2,7]);g.beginPath();g.arc(cx,cy,s*1.53,0,tau);g.stroke();g.setLineDash([]);g.font='10px monospace';g.fillStyle='#a2bab7';g.fillText('ORBIT / 01',cx-s*1.46,cy-s*.87);g.fillText('LOCAL FIRST',cx+s*.79,cy+s*1.03);let q=project(Math.cos(t*.4)*1.5,0,Math.sin(t*.4)*1.5);g.fillStyle='#f0ba87';g.beginPath();g.arc(q[0],q[1],3,0,tau);g.fill();}
function signal(){if(!size.signal||!ctx.signal)return;const g=ctx.signal,[w,h]=size.signal;g.clearRect(0,0,w,h);let x=w*.75,y=h*.48,r=Math.min(w,h)*.45;
let bg=g.createRadialGradient(x,y,r*.05,x,y,r*1.8);bg.addColorStop(0,'#8b4f39');bg.addColorStop(.35,'#3c2022');bg.addColorStop(1,'#160d11');g.fillStyle=bg;g.fillRect(0,0,w,h);
const k=phase*.85+t*.06;g.save();g.translate(x,y);g.rotate(-.20+Math.sin(k)*.07);for(let i=0;i<84;i++){let a=i/84*tau+k*.3,rad=r*(.49+.22*Math.sin(a*3+k));let c1=Math.cos(a),s1=Math.sin(a);g.beginPath();g.moveTo(c1*rad,s1*rad);g.bezierCurveTo(Math.cos(a+1.1)*r*1.2,Math.sin(a+1.1)*r*.72,Math.cos(a+3)*r*.42,Math.sin(a+3)*r*1.2,Math.cos(a+4.8)*r*.84,Math.sin(a+4.8)*r*.84);g.strokeStyle='hsla('+(25+18*Math.sin(a+k))+',65%,'+(52+22*Math.cos(a*2+k))+'%,'+(.12+.17*(1+Math.cos(a+k))/2)+')';g.lineWidth=1;g.stroke()}
let core=g.createRadialGradient(0,0,0,0,0,r*.52);core.addColorStop(0,'#1c1014');core.addColorStop(.77,'#24141a');core.addColorStop(.9,'#c8865d');core.addColorStop(.94,'#ffdfb5');core.addColorStop(1,'#ce806600');g.fillStyle=core;g.beginPath();g.arc(0,0,r*.52,0,tau);g.fill();g.restore();
const shade=g.createLinearGradient(0,0,w*.74,0);shade.addColorStop(0,'#160d11f5');shade.addColorStop(.54,'#160d1170');shade.addColorStop(1,'#160d1100');g.fillStyle=shade;g.fillRect(0,0,w,h)}
function render(){if(mode==='station')station();if(mode==='signal')signal()}
function loop(now){raf=0;if(paused||document.hidden||!visible||!canvas[mode]){last=0;return}if(last)t+=Math.min((now-last)/1000,.05);last=now;render();schedule()}
function schedule(){if(paused||document.hidden||!visible||!canvas[mode]){if(raf)cancelAnimationFrame(raf);raf=0;last=0;return}if(!raf)raf=requestAnimationFrame(loop)}
setLayer(0);status();updateMode('station');
})();