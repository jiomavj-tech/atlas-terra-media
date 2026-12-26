(()=>{'use strict';
const tracks=__TRILHAS_JSON__;
const panel=document.getElementById('atlasFeTrailPanel'),sel=document.getElementById('atlasFeTrailSelect');
if(!panel||!sel||!window.AtlasFe||!AtlasFe.estudo||!AtlasFe.abrirEstudo)return;
const desc=document.getElementById('atlasFeTrailDescription'),steps=document.getElementById('atlasFeTrailSteps'),refs=document.getElementById('atlasFeTrailReferences'),counter=document.getElementById('atlasFeTrailCount');
const coverage=new Set(tracks.flatMap(t=>t.ids));
document.getElementById('atlasFeTrailOverview').textContent=tracks.length+' trilhas · '+coverage.size+' estudos únicos';
const node=(tag,txt,parent)=>{const n=document.createElement(tag);if(txt!==null&&txt!==undefined)n.textContent=txt;if(parent)parent.append(n);return n};
const groups=new Map();
for(const t of tracks){
 let g=groups.get(t.group);
 if(!g){g=node('optgroup',null,sel);g.label=t.group;groups.set(t.group,g)}
 const o=node('option',t.title+' ('+t.ids.length+')',g);o.value=t.id;
}
function render(){
 const t=tracks.find(x=>x.id===sel.value)||tracks[0];
 desc.replaceChildren();steps.replaceChildren();refs.replaceChildren();
 node('h3',t.title,desc);node('p',t.description,desc);
 const guide=node('p',null,desc);node('strong','Como estudar: ',guide);guide.append(document.createTextNode(t.guide));
 counter.textContent=t.ids.length+' estudos em ordem recomendada';
 for(const id of t.ids){
  const row=AtlasFe.estudo(id);
  if(!row)continue;
  const li=node('li',null,steps),btn=node('button',row.titulo,li);btn.type='button';btn.dataset.feTrailStudy=id;
  node('small',row.area,btn);
  btn.addEventListener('click',()=>AtlasFe.abrirEstudo(id));
 }
 if(t.references.length){
  node('h4','Fontes de apoio da trilha (internet)',refs);
  for(const [label,url] of t.references){const p=node('p',null,refs),a=node('a',label,p);a.href=url;a.target='_blank';a.rel='noopener noreferrer'}
 }
}
sel.addEventListener('change',render);
function select(id){
 if(!tracks.some(t=>t.id===id))return false;
 sel.value=id;panel.open=true;render();return true;
}
render();
window.AtlasFeTrilhas={count:tracks.length,coverage:coverage.size,select};
})();

