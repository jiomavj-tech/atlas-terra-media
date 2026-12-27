(()=>{'use strict';
/* Beleriand da Primeira Era em 3D: um segundo mapa, montado pelo mesmo motor do relevo (AtlasRelevoFab).
   O relevo, a luz e a textura ficam em imagens/relevo/ e só são baixados quando o leitor abre Beleriand. */
const D=window.ATLAS_BELERIAND;if(!D)return;
const MW=D.MW,MH=D.MH;
const P={};for(const p of D.lugares)P[p.k]=[p.u*MW,p.v*MH];
let svg=null,rota=null,passo=0,box=null,stage,pinsEl,card,msg,R=null,ok=false,busy=false,W=360,H=420,zFit=1,anim=0,raf=0,names=true;
const cam={x:MW*0.5,y:MH*0.5,z:1,t:46,h:0};
const pins=[];
function el(t,c,h){const e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e}
function esc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function build(){
  box=el('div','blr-box');box.id='blrBox';box.hidden=true;box.setAttribute('role','dialog');box.setAttribute('aria-label','Beleriand da Primeira Era em 3D');
  box.innerHTML=`<div class="blr-top"><div><b>Beleriand</b><span>Primeira Era · O Silmarillion</span></div><button type="button" class="blr-x" id="blrClose" aria-label="Fechar Beleriand e voltar à Terra-média">✕</button></div>
<div class="blr-stage" id="blrStage"><div class="blr-pins" id="blrPins"></div>
<div class="blr-tools"><button type="button" id="blrIn" aria-label="Aproximar">＋</button><button type="button" id="blrOut" aria-label="Afastar">－</button><button type="button" id="blrTilt" aria-label="Alternar visão inclinada ou de cima">⛰</button><button type="button" id="blrNomes" aria-pressed="true" aria-label="Esconder ou mostrar os nomes">🏷️</button><button type="button" id="blrNorte" aria-label="Apontar para o norte"><span>🧭</span></button><button type="button" id="blrHome" aria-label="Ver Beleriand inteira">◎</button><button type="button" id="blrRotas" aria-label="Rotas da Primeira Era">🥾</button></div>
<svg class="blr-svg" id="blrSvg"></svg>
<div class="blr-msg" id="blrMsg">Carregando Beleriand…</div>
<p class="blr-help">Arraste para mover; dois dedos para girar, aproximar e inclinar. Toque num nome para ler sobre o lugar.</p>
<div class="blr-card" id="blrCard" hidden></div></div>
<p class="blr-nota">Estas terras afundaram no mar no fim da Primeira Era, na Guerra da Ira; só restou Lindon, a leste. As posições seguem o mapa de O Silmarillion; o desenho é do Atlas.</p>`;
  document.body.appendChild(box);
  stage=box.querySelector('#blrStage');svg=box.querySelector('#blrSvg');pinsEl=box.querySelector('#blrPins');card=box.querySelector('#blrCard');msg=box.querySelector('#blrMsg');
  for(const p of D.lugares){const e=el('div','blr-pin blr-'+p.tipo+(p.n>1?' blr-n'+p.n:''));e.innerHTML=(p.tipo==='lug'?'<span class="blr-dot"></span>':'')+'<span class="blr-lbl">'+esc(p.nome)+'</span>';e.dataset.k=p.k;pinsEl.appendChild(e);pins.push({p,e,w:0,h:0})}
  box.querySelector('#blrClose').onclick=close;
  box.querySelector('#blrIn').onclick=()=>fly({z:cam.z*1.8},450);
  box.querySelector('#blrOut').onclick=()=>fly({z:cam.z/1.8},450);
  box.querySelector('#blrTilt').onclick=()=>fly({t:cam.t>20?0:46},550);
  box.querySelector('#blrNorte').onclick=()=>fly({h:0},550);
  box.querySelector('#blrHome').onclick=home;
  box.querySelector('#blrRotas').onclick=menuRotas;
  const nb=box.querySelector('#blrNomes');nb.onclick=()=>{names=!names;nb.setAttribute('aria-pressed',String(names));stage.classList.toggle('blr-sem-nomes',!names);req()};
  gestures();
  window.addEventListener('resize',()=>{if(!box.hidden){measure();req()}});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&box&&!box.hidden){if(!card.hidden)card.hidden=true;else close()}});
}
function measure(){W=stage.clientWidth||360;H=stage.clientHeight||420;zFit=Math.min(W/MW*1.05,H/MH*1.6)}
function zMin(){return Math.min(zFit*0.6,Math.min(W/MW,H/MH)*0.9)}
function perto(){return (D.perto||[]).some(p=>cam.x>p.rect[0]-6&&cam.x<p.rect[2]+6&&cam.y>p.rect[1]-6&&cam.y<p.rect[3]+6)}
function clampCam(){cam.z=Math.max(zMin(),Math.min(zFit*(perto()?70:16),cam.z));cam.t=Math.max(0,Math.min(65,cam.t));cam.x=Math.max(0,Math.min(MW,cam.x));cam.y=Math.max(0,Math.min(MH,cam.y))}
function req(){if(!raf)raf=requestAnimationFrame(()=>{raf=0;render()})}
function render(){if(!box||box.hidden||!ok)return;clampCam();R.draw(cam,W,H);place();desenhaRota();const c=box.querySelector('#blrNorte span');if(c)c.style.transform=`rotate(${cam.h}deg)`}
/* nomes: os mais importantes primeiro; um nome que encosta em outro já posto fica escondido */
function place(){if(!names){return}
  const lvl=cam.z<zFit*1.8?1:cam.z<zFit*4.5?2:cam.z<zFit*10?3:4,placed=[];
  const rank={reg:0,lug:1,mt:2,agua:3},order=pins.slice().sort((a,b)=>a.p.n-b.p.n||rank[a.p.tipo]-rank[b.p.tipo]);
  for(const q of order){const p=q.p,e=q.e;let show=p.n<=lvl&&!(lvl===4&&p.n<3&&p.tipo!=='lug')&&!(lvl===4&&p.k==='Gondolin');if(show&&p.tipo==='reg'&&p.n<4&&cam.z>zFit*7)show=false;
    if(show){const [x,y]=P[p.k];const s=R.project(x,y,cam,W,H);show=s[2]>0&&s[0]>-40&&s[0]<W+40&&s[1]>-20&&s[1]<H+40;
      if(show){if(e.style.display==='none')e.style.display='';if(!q.w){q.w=e.offsetWidth;q.h=e.offsetHeight}
        const lift=p.tipo==='lug'?q.h:q.h/2,r={l:s[0]-q.w/2,r:s[0]+q.w/2,t:s[1]-lift,b:s[1]-lift+q.h};
        if(placed.some(o=>r.l<o.r+2&&r.r>o.l-2&&r.t<o.b+1&&r.b>o.t-1))show=false;else{placed.push(r);e.style.left=s[0]+'px';e.style.top=s[1]+'px';e.style.zIndex=String(1000+Math.round(s[3]||0))}}}
    if(!show)e.style.display='none'}}
function ease(t){return t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2}
function fly(to,ms,onEnd){cancelAnimationFrame(anim);const from={...cam},t0=performance.now();const tgt={...from,...to};
  {let d=((tgt.h-from.h)%360+540)%360-180;tgt.h=from.h+d}
  const step=now=>{const k=Math.min(1,(now-t0)/(ms||800)),e=ease(k);for(const key of ['x','y','t','h'])cam[key]=from[key]+(tgt[key]-from[key])*e;cam.z=from.z*Math.pow(tgt.z/from.z,e);render();if(k<1)anim=requestAnimationFrame(step);else{anim=0;onEnd&&onEnd()}};anim=requestAnimationFrame(step)}
function home(){measure();fly({x:MW*0.5,y:MH*0.5,z:zFit*(H>W*1.4?1.45:1.1),t:42,h:0},900)}
function openCard(k){const p=D.lugares.find(q=>q.k===k);if(!p)return;
  const caps=p.caps.map(c=>'cap. '+c+' ('+esc(D.caps[c])+')').join('; ');
  card.innerHTML=`<button type="button" class="blr-cx" aria-label="Fechar">✕</button><b>${esc(p.nome)}</b>${p.outros?'<i>'+esc(p.outros)+'</i>':''}<p>${esc(p.txt)}</p><small>O Silmarillion: ${caps}</small><button type="button" class="blr-go">Aproximar</button>`;
  card.hidden=false;card.querySelector('.blr-cx').onclick=()=>{card.hidden=true};
  card.querySelector('.blr-go').onclick=()=>{const [x,y]=P[k];flyAcima(x,y,Math.max(cam.z,zFit*(p.tipo==='reg'?2.6:5)),k==='Gondolin'?22:50,1100)};
  for(const q of pins)q.e.classList.toggle('on',q.p.k===k)}
/* rotas: a linha segue o chão (cada trecho é dividido em pontos projetados no relevo) */
const UV=k=>{const p=D.lugares.find(q=>q.k===k);return [p.u,p.v]};
function caminho(r){const out=[];let a=null;r.passos.forEach((s,i)=>{const pts=[...s.via,UV(s.k)];
    for(const b of pts){if(!a)out.push([b[0]*MW,b[1]*MH,i]);else if(b[0]!==a[0]||b[1]!==a[1]){for(let t=1;t<=12;t++)out.push([(a[0]+(b[0]-a[0])*t/12)*MW,(a[1]+(b[1]-a[1])*t/12)*MH,i])}a=b}});return out}
function desenhaRota(){if(!svg)return;svg.setAttribute('viewBox',`0 0 ${W} ${H}`);if(!rota){svg.replaceChildren();return}
  const ns='http://www.w3.org/2000/svg',segs=[[],[]];let cur=[];const done=[],todo=[];
  for(const [x,y,i] of rota.pts){const s=R.project(x,y,cam,W,H);const pt=s[2]>0?s[0].toFixed(1)+','+s[1].toFixed(1):null;(i<=passo?done:todo).push(pt)}
  const path=(arr,cls)=>{let d='',pen=false;for(const p of arr){if(!p){pen=false;continue}d+=(pen?'L':'M')+p;pen=true}const e=document.createElementNS(ns,'path');e.setAttribute('d',d);e.setAttribute('class',cls);return e};
  svg.replaceChildren(path(todo,'blr-rota-falta'),path(done,'blr-rota-feita'))}
function menuRotas(){card.innerHTML='<button type="button" class="blr-cx" aria-label="Fechar">✕</button><b>Rotas da Primeira Era</b><p>Escolha uma história para seguir no mapa, passo a passo.</p>'+D.rotas.map(r=>`<button type="button" class="blr-rt" data-r="${r.id}">${esc(r.titulo)}</button>`).join('')+(rota?'<button type="button" class="blr-rt blr-sair">Tirar a rota do mapa</button>':'');
  card.hidden=false;card.querySelector('.blr-cx').onclick=()=>{card.hidden=true};
  card.querySelectorAll('.blr-rt[data-r]').forEach(b=>b.onclick=()=>iniciaRota(b.dataset.r));const s=card.querySelector('.blr-sair');if(s)s.onclick=()=>{rota=null;card.hidden=true;req()}}
function iniciaRota(id){const r=D.rotas.find(q=>q.id===id);if(!r)return;rota={...r,pts:caminho(r)};passo=0;mostraPasso()}
function mostraPasso(){const r=rota,s=r.passos[passo],p=D.lugares.find(q=>q.k===s.k);
  card.innerHTML=`<button type="button" class="blr-cx" aria-label="Fechar">✕</button><b>${esc(r.titulo)}</b><i>${passo+1} de ${r.passos.length} · ${esc(p.nome)}</i><p>${esc(s.txt)}</p><small>O Silmarillion: ${r.caps.map(c=>'cap. '+c+' ('+esc(D.caps[c])+')').join('; ')}</small><div class="blr-nav"><button type="button" class="blr-ant"${passo?'':' disabled'}>‹ Anterior</button><button type="button" class="blr-prox"${passo<r.passos.length-1?'':' disabled'}>Próximo ›</button></div>`;
  card.hidden=false;card.querySelector('.blr-cx').onclick=()=>{card.hidden=true};
  card.querySelector('.blr-ant').onclick=()=>{if(passo>0){passo--;mostraPasso()}};card.querySelector('.blr-prox').onclick=()=>{if(passo<r.passos.length-1){passo++;mostraPasso()}};
  for(const q of pins)q.e.classList.toggle('on',q.p.k===s.k);
  const [x,y]=P[s.k],z=Math.max(zFit*2.4,Math.min(cam.z,zFit*3.5));flyAcima(x,y,z,46,1000)}
/* com a ficha aberta embaixo, o lugar fica no alto da tela, acima dela */
function flyAcima(x,y,z,t,ms){const d=0.2*H/z/Math.max(.45,Math.cos(t*Math.PI/180)),hr=cam.h*Math.PI/180;fly({x:x+Math.sin(hr)*d,y:y+Math.cos(hr)*d,z,t},ms)}
function gestures(){const pts=new Map();let last=null,moved=false,g0=null,lastTap=null;
  const mid=()=>{const a=[...pts.values()];const x=(a[0].x+a[1].x)/2,y=(a[0].y+a[1].y)/2,d=Math.hypot(a[0].x-a[1].x,a[0].y-a[1].y),ang=Math.atan2(a[1].y-a[0].y,a[1].x-a[0].x)*180/Math.PI;return {x,y,d,ang}};
  const panBy=(dx,dy)=>{const hr=cam.h*Math.PI/180,c=Math.cos(hr),s=Math.sin(hr),dyg=dy/Math.max(.35,Math.cos(cam.t*Math.PI/180));cam.x-=(dx*c+dyg*s)/cam.z;cam.y-=(-dx*s+dyg*c)/cam.z};
  stage.addEventListener('pointerdown',e=>{if(e.target.closest('.blr-tools,.blr-card'))return;pts.set(e.pointerId,{x:e.clientX,y:e.clientY});cancelAnimationFrame(anim);anim=0;
    if(pts.size===1){last={x:e.clientX,y:e.clientY};moved=false;g0={x:e.clientX,y:e.clientY}}else if(pts.size===2){for(const id of pts.keys()){try{stage.setPointerCapture(id)}catch(_){}}last=mid();moved=true}});
  stage.addEventListener('pointermove',e=>{if(!pts.has(e.pointerId))return;pts.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(pts.size===1&&last&&last.d===undefined){const dx=e.clientX-last.x,dy=e.clientY-last.y;if(!moved&&Math.hypot(e.clientX-g0.x,e.clientY-g0.y)>6){moved=true;try{stage.setPointerCapture(e.pointerId)}catch(_){}}if(moved){panBy(dx,dy);req()}last={x:e.clientX,y:e.clientY}}
    else if(pts.size===2&&last){const m=mid();if(last.d>0)cam.z*=m.d/last.d;let da=m.ang-last.ang;if(da>180)da-=360;if(da<-180)da+=360;cam.h+=da;
      const dy=m.y-last.y;if(Math.abs(dy)>Math.abs(m.x-last.x)*0.6&&Math.abs(m.d-last.d)<6)cam.t-=dy*0.35;else panBy(m.x-last.x,m.y-last.y);last=m;req()}});
  const up=e=>{const had=pts.delete(e.pointerId);if(had&&pts.size===0&&!moved&&e.type==='pointerup')tap(e);
    if(pts.size===1){const v=[...pts.values()][0];last={x:v.x,y:v.y};g0={x:v.x,y:v.y}}else if(pts.size===0){last=null;setTimeout(()=>{moved=false},30)}};
  stage.addEventListener('pointerup',up);stage.addEventListener('pointercancel',up);
  stage.addEventListener('wheel',e=>{e.preventDefault();cam.z*=Math.exp(-e.deltaY*0.0015);req()},{passive:false});
  function tap(e){if(e.target.closest('.blr-tools,.blr-card'))return;const pe=e.target.closest('.blr-pin');if(pe){openCard(pe.dataset.k);return}
    const t=performance.now();if(lastTap&&t-lastTap.t<350&&Math.hypot(e.clientX-lastTap.x,e.clientY-lastTap.y)<40){lastTap=null;fly({z:cam.z*2},450);return}
    lastTap={t,x:e.clientX,y:e.clientY};if(!card.hidden){card.hidden=true;for(const q of pins)q.e.classList.remove('on')}}
}
/* árvores: o canal azul do relevo guarda a densidade das matas; as cores seguem cada floresta */
function matas(px,FW,FH){const T=[];let sd=1251;const rnd=()=>(sd=(sd*1103515245+12345)&0x7fffffff)/0x7fffffff;const dx=MW/FW,dy=MH/FH;
  for(let j=0;j<FH;j++)for(let i=0;i<FW;i++){const d=px[(j*FW+i)*4+2]/255;if(d<0.3){rnd();continue}if(rnd()>Math.pow(d,1.3)*0.12)continue;
    const x=(i+rnd())*dx,y=(j+rnd())*dy,u=x/MW,v=y/MH,c=0.85+rnd()*0.3;let col;
    if(v<0.33&&u>0.42&&u<0.65)col=[0.10,0.20,0.13];            // pinheiros de Dorthonion
    else if(u>0.645&&u<0.69&&v>0.45&&v<0.58)col=[0.08,0.15,0.11]; // Nan Elmoth
    else if(v>0.74&&u>0.38&&u<0.45)col=[0.36,0.55,0.26];         // salgueiros de Nan-tathren
    else col=[0.17+rnd()*0.06,0.32+rnd()*0.08,0.15];
    T.push([x,y,col[0]*c,col[1]*c,col[2]*c])}
  return T}
/* construções: pequenas e simples, como os prédios do mapa da Terra-média */
function models(P,h){const {cyl,box,g,land,mark}=h;const WH=[0.92,0.90,0.86],ST=[0.62,0.60,0.56],DK=[0.16,0.13,0.13],GOLD=[0.85,0.70,0.35],RF=[0.35,0.38,0.48],WD=[0.45,0.32,0.20];
  const at=k=>P[k];
  {const [x,y]=at('Gondolin'),z=g(x,y);mark();cyl(x,y,z-1,z+2.6,9,8,14,WH);for(let k=0;k<10;k++){const a=k/10*Math.PI*2,xx=x+Math.cos(a)*6.5,yy=y+Math.sin(a)*6.5;cyl(xx,yy,z+2,z+5.5+(k%3),1.1,1.0,6,WH,RF)}
    cyl(x,y,z+2.6,z+12,2.4,2.0,8,WH);cyl(x,y,z+12,z+16,2.6,0,8,GOLD);land('Gondolin',16)}
  {const [x,y]=at('TolSirion'),z=g(x,y);mark();cyl(x,y,z-0.5,z+3,4,3.6,8,ST);cyl(x,y,z+3,z+15,1.9,1.5,8,ST);cyl(x,y,z+15,z+18,2.2,0,8,[0.30,0.32,0.38]);land('TolSirion',18)}
  {const [x,y]=at('Himring'),z=g(x,y);mark();cyl(x,y,z-1,z+3,8,7.4,10,ST);for(let k=0;k<4;k++){const a=k*Math.PI/2+0.4;cyl(x+Math.cos(a)*7,y+Math.sin(a)*7,z+2,z+6,1.4,1.3,6,ST)}cyl(x,y,z+3,z+12,2.4,2.1,8,ST);cyl(x,y,z+12,z+14.5,2.6,0,8,[0.45,0.22,0.18]);land('Himring',14.5)}
  {const [x,y]=at('EithelSirion'),z=g(x,y);mark();cyl(x,y,z-1,z+9,2.2,1.9,8,ST);cyl(x,y,z+9,z+11.5,2.5,0,8,RF);land('EithelSirion',11.5)}
  {const [x,y]=at('BaradNimras'),z=g(x,y);mark();cyl(x,y,z-1,z+12,2,1.6,8,WH);cyl(x,y,z+12,z+14,2.3,0,8,RF);land('BaradNimras',14)}
  for(const k of ['Brithombar','Eglarest']){const [x,y]=at(k),z=g(x,y);mark();[[0,0,0.2],[3,1.5,0.6],[-2.6,2,1.1],[1.5,-3,0.4],[-3,-1.6,0.9],[4,-1.2,1.3]].forEach(([dx,dy,r])=>box(x+dx,y+dy,1.4,1,z-0.3,z+1.8,WH,r,RF));cyl(x-5,y+3,z-0.5,z+8,1.4,1.2,8,WH);cyl(x-5,y+3,z+8,z+10,1.6,0,8,RF);land(k,10)}
  {const [x,y]=at('Vinyamar'),z=g(x,y);mark();box(x,y,4,2.4,z-0.5,z+3.5,WH,0.3,RF);box(x+4.5,y+2.5,2,1.6,z-0.5,z+2.6,WH,0.3,RF);land('Vinyamar',4)}
  {const [x,y]=at('Menegroth'),z=g(x,y);mark();cyl(x,y,z-1,z+4,9,5,12,[0.30,0.42,0.24]);box(x,y+7.5,2.4,0.7,z-0.6,z+3,ST,0,ST);box(x,y+11,0.9,3,z-0.4,z+0.4,ST,0);land('Menegroth',5)}
  {const [x,y]=at('Nargothrond'),z=g(x,y);mark();box(x+1.5,y,0.7,2.6,z-0.5,z+3.6,ST,0,ST);box(x+5,y,3.4,0.8,z-0.6,z+0.3,ST,0);land('Nargothrond',4)}
  {const [x,y]=at('Angband'),z=g(x,y);mark();box(x,y,5,1.4,z-1,z+7,DK,0,[0.30,0.10,0.06]);box(x-6,y,1.6,1.6,z-1,z+9,DK,0);box(x+6,y,1.6,1.6,z-1,z+9,DK,0);land('Angband',9)}
  for(const k of ['Belegost','Nogrod']){const [x,y]=at(k),z=g(x,y);mark();box(x,y,3,0.8,z-0.8,z+5,ST,1.57,ST);land(k,5)}
}
/* lugares de perto: casas e árvores sorteadas aqui, sempre iguais (semente fixa), para não pesar no index.html */
function expande(p,base){const o={...p,name:p.nome,hm:base+p.hm,tex:base+p.tex,models:[...(p.models||[])],trees:[...(p.trees||[])]};let sd=p.seed||7;const rnd=()=>(sd=(sd*1103515245+12345)&0x7fffffff)/0x7fffffff;const [x0,y0,x1,y1]=p.rect;
  if(p.arv){const [n,r0,r1]=p.arv,[cx,cy]=p.c;let k=0,t=0;while(k<n&&t++<n*60){const x=x0+3+rnd()*(x1-x0-6),y=y0+3+rnd()*(y1-y0-6),rr=Math.hypot(x-cx,(y-cy)*1.05);if(rr<r0||rr>r1)continue;if(p.arvx){const gx=Math.min(23,Math.floor((x-x0)/(x1-x0)*24)),gy=Math.min(23,Math.floor((y-y0)/(y1-y0)*24));if(!((parseInt(p.arvx[gy*6+(gx>>2)],16)>>(3-(gx&3)))&1))continue}o.trees.push([x,y,0.7+rnd()*0.5,(p.tipos?p.tipos[Math.floor(rnd()*p.tipos.length)]:Math.floor(rnd()*3)),0.17+rnd()*0.07,0.33+rnd()*0.1,0.17]);k++}}
  if(p.casas){const [n,R]=p.casas,[cx,cy]=p.c;let k=0,t=0;while(k<n&&t++<n*60){const a=rnd()*Math.PI*2,rr=Math.sqrt(0.04+rnd()*0.96)*R,x=cx+Math.cos(a)*rr,y=cy+Math.sin(a)*rr;if(Math.abs(x-cx)<1.3&&Math.abs(y-cy)<1.3)continue;const w=0.3+rnd()*0.25,d=0.25+rnd()*0.2,h=0.35+rnd()*0.45;o.models.push(['box',x,y,w/2,d/2,-0.1,h,a,'#e8e4da','#7f93a8']);k++}}
  return o}
function start(){if(R||busy)return;busy=true;msg.hidden=false;msg.textContent='Carregando Beleriand…';
  if(!window.AtlasRelevoFab||!window.AtlasRelevo||!window.AtlasRelevo.supported()){msg.textContent='Este aparelho não consegue mostrar o mapa em 3D.';busy=false;return}
  const A=D.arquivos,base='imagens/relevo/';
  R=window.AtlasRelevoFab({HM:base+A.relevo,LM:base+A.luz,TEX:base+A.textura,MW,MH,id:'blrGl',details:()=>(D.perto||[]).map(p=>expande(p,base)),matas,models,perdido:()=>{ok=false;R=null;msg.hidden=false;msg.textContent='O mapa 3D parou. Feche e abra Beleriand de novo.'}});
  R.init(stage).then(v=>{busy=false;if(!v){msg.textContent='Não consegui montar Beleriand neste aparelho.';R=null;return}
    try{R.setModels(P)}catch(e){console.warn('beleriand',e)}ok=true;msg.hidden=true;measure();cam.x=MW*0.5;cam.y=MH*0.52;cam.z=zFit*0.7;cam.t=30;cam.h=0;render();home()})
   .catch(e=>{busy=false;R=null;console.warn('beleriand',e);msg.textContent='Não consegui baixar o relevo de Beleriand. Ele precisa da internet na primeira vez, ou do Atlas aberto pelo site.'})}
function open(k){if(!box)build();box.hidden=false;document.body.classList.add('blr-on');measure();if(ok){render();if(k)openCard(k)}else start()}
function close(){if(!box)return;box.hidden=true;card.hidden=true;document.body.classList.remove('blr-on');cancelAnimationFrame(anim);anim=0}
window.AtlasBeleriand={detalhes:()=>R&&ok?R.details():[],rota:id=>iniciaRota(id),passo:n=>{if(rota){passo=n;mostraPasso()}},open,close,get ok(){return ok},cam:()=>({...cam}),setCam:c=>{Object.assign(cam,c);render()},fly:(c,ms)=>new Promise(r=>fly(c,ms,r)),zFit:()=>zFit,P,card:k=>openCard(k)};
const btn=document.getElementById('m3BtnBeleriand');if(btn)btn.addEventListener('click',()=>open());
})();
