(()=>{'use strict';
const NOMES={q:'Quenya',s:'Sindarin',t:'Telerin',van:'Vanyarin',nan:'Nandorin',norths:'Sindarin do Norte',kh:'Khuzdul',bs:'Língua Negra',ad:'Adûnaic',wes:'Westron',roh:'Rohírico',ent:'Entês',val:'Valarin',ed:'Falas dos Edain',dun:'Terrapardense',wos:'Língua dos Drúedain',eas:'Orientais',tal:'Taliska'};
let D=null,lang='',soPt=false,lim=120;
const norm=s=>s.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
window.atlasLexico=function(out,q,node){
  if(!D){try{D=JSON.parse(document.getElementById('atlas-lexico-dados').textContent)}catch(e){D=[]}}
  const redo=()=>{const btn=[...document.querySelectorAll('#alTabs button')].find(b=>b.textContent==='Léxico');if(btn)btn.click()};
  const top=node('div',undefined,out);top.className='al-lex-top';
  const sel=node('select',undefined,top);sel.setAttribute('aria-label','Língua');
  const cont={};D.forEach(r=>cont[r[0]]=(cont[r[0]]||0)+1);
  [['','Todas as línguas ('+D.length+')'],...Object.keys(NOMES).filter(k=>cont[k]).map(k=>[k,NOMES[k]+' ('+cont[k]+')'])].forEach(([v,t])=>{const o=node('option',t,sel);o.value=v});sel.value=lang;
  const lb=node('label',undefined,top);const cb=node('input',undefined,lb);cb.type='checkbox';cb.checked=soPt;lb.append(' só palavras das obras publicadas');
  const busca=norm(q.value.trim());
  const rows=D.filter(r=>(!lang||r[0]===lang)&&(!soPt||r[4])&&(!busca||norm(r[1]+' '+r[2]).includes(busca)));
  rows.sort((a,b)=>b[4]-a[4]);
  node('p',rows.length+' verbetes · fonte: Eldamo (Paul Strack, CC BY 4.0); glosas traduzidas para o português pelo Atlas · ⁂ = fora das obras publicadas',out).className='al-count';
  const lst=node('div',undefined,out);lst.className='al-lex';
  rows.slice(0,lim).forEach(r=>{const a=node('div',undefined,lst);a.className='al-lexrow';const h=node('b',r[1],a);h.lang=r[0]==='q'?'qya':r[0]==='s'?'sjn':'und';node('span',(NOMES[r[0]]||r[0])+(r[3]?' · '+r[3]:''),a).className='al-lexmeta';const g=node('span',r[2],a);g.className='al-lexpt';if(!r[4]){g.className='al-lexpt al-lexnp';g.title='Palavra de notas e rascunhos de Tolkien (fora das obras publicadas). Tradução da glosa feita para o Atlas a partir do inglês do Eldamo.'}});
  if(rows.length>lim){const b=node('button','Mostrar mais ('+(rows.length-lim)+' restantes)',out);b.type='button';b.onclick=()=>{lim+=200;redo()}}
  sel.onchange=()=>{lang=sel.value;lim=120;redo()};cb.onchange=()=>{soPt=cb.checked;lim=120;redo()};
};
})();
