// Expansão linguística: conteúdo com fontes e consulta conservadora.
const EXPANSAO=__ATLAS_LINGUAS_DATA__;
const fontesLing=new Map();
function ligarFonte(parent,label,url){
  if(!url||!/^https:\/\//.test(url))return;
  const p=node('p',undefined,parent), a=node('a',label,p);a.href=url;a.target='_blank';a.rel='noopener noreferrer';
}
function fonteFicha(parent,title,url){ligarFonte(parent,title,url)}
for(const l of LANG){
  const a=EXPANSAO.ajustes?.[l[0]];
  if(a){
    if(a.title)l[0]=a.title;
    if(a.context)l[2]=a.context;
    if(a.period)l[3]=a.period;
    if(a.status)l[4]=a.status;
    if(a.source)fontesLing.set(l[0],a.source);
  }
}
for(const l of EXPANSAO.catalogo){
  if(!LANG.some(x=>x[0]===l[0]))LANG.push(l.slice(0,5));
  if(l[5])fontesLing.set(l[0],l[5]);
}
const fontesPessoa=new Map();
const certezaPessoa=new Map();
for(const p of PEOPLE)p[0]=EXPANSAO.aliases?.[p[0]]||p[0];
const combined=PEOPLE.findIndex(p=>p[0]==='Shagrat e Gorbag');
if(combined!==-1)PEOPLE.splice(combined,1);
for(const p of EXPANSAO.personagens){
  const index=PEOPLE.findIndex(x=>norm(x[0])===norm(p[0]));
  if(index===-1)PEOPLE.push(p.slice(0,3));
  else PEOPLE[index]=p.slice(0,3);
  if(p[3])fontesPessoa.set(p[0],p[3]);
  if(p[4])certezaPessoa.set(p[0],p[4]);
}
const adaptationNames=new Set();
for(const p of (window.atlasP1People||[])){
  const adaptation=['Jogos','Filmes','Séries'].includes(p.media);
  if(adaptation)adaptationNames.add(p.name);
  if(!PEOPLE.some(x=>x[0]===p.name)){
    PEOPLE.push([p.name,adaptation?'Não determinado nas obras literárias':'Não determinado individualmente',
      adaptation?'Adaptação: '+p.media+'. Um repertório próprio desta versão exige fonte e transcrição específicas. Não se atribui automaticamente o repertório literário.':'As fontes consultadas não permitem confirmar o repertório linguístico individual.']);
    certezaPessoa.set(p.name,adaptation?'Adaptação — não auditado':'Não determinado');
  }
}
function fichaLinguistica(l){
  const a=entry(l[0],[l[1]+' · '+l[4],l[2],l[3]]);
  fonteFicha(a,'Fonte e documentação',fontesLing.get(l[0])||'https://eldamo.org/content/languages/index.html');
}
function fichaPessoa(p){
  const a=entry(p[0],[p[1],p[2],certezaPessoa.get(p[0])?'Grau de evidência: '+certezaPessoa.get(p[0]):'Referência cultural do catálogo original; nível individual não determinado.']);
  if(fontesPessoa.has(p[0]))fonteFicha(a,'Fonte e contexto',fontesPessoa.get(p[0]));
}
let pPage=0,pScope='all',pQuery='';
function pessoasLinguas(){
  const query=norm(q.value.trim());if(query!==pQuery){pQuery=query;pPage=0}
  const panel=node('div',undefined,out);
  const select=node('select',undefined,panel);select.id='alPessoasEscopo';select.setAttribute('aria-label','Grupo de personagens');
  [['all','Todos os personagens'],['livros','Obras literárias'],['adapt','Adaptações — jogos, filmes e séries']].forEach(([v,t])=>{const o=node('option',t,select);o.value=v});select.value=pScope;
  select.onchange=()=>{pScope=select.value;pPage=0;render()};
  const rows=PEOPLE.filter(p=>(pScope==='all'||(pScope==='adapt')===adaptationNames.has(p[0]))&&norm(p.join(' ')+' '+(certezaPessoa.get(p[0])||'')).includes(query));
  const SIZE=20,last=Math.max(0,Math.ceil(rows.length/SIZE)-1);pPage=Math.max(0,Math.min(last,pPage));
  node('p',rows.length+' de '+PEOPLE.length+' personagens · Línguas documentadas, contexto e lacunas são distinguidos. Adaptações não são automaticamente canônicas.',out).className='al-count';
  rows.slice(pPage*SIZE,(pPage+1)*SIZE).forEach(fichaPessoa);
  const pager=node('div',undefined,out);pager.style.display='flex';pager.style.gap='8px';pager.style.justifyContent='center';pager.style.alignItems='center';
  const prev=node('button','‹ Anterior',pager), label=node('span',(pPage+1)+' / '+(last+1),pager), next=node('button','Próxima ›',pager);
  prev.type=next.type='button';prev.disabled=pPage===0;next.disabled=pPage===last;prev.onclick=()=>{pPage--;render();root.scrollTop=0};next.onclick=()=>{pPage++;render();root.scrollTop=0};
}
function historiaLinguistica(){
  EXPANSAO.origens.forEach(([title,detail,url])=>{
    const a=entry(title,Array.isArray(detail)?detail:[detail]);
    fonteFicha(a,'Fonte para aprofundamento',url);
  });
}
function estudoLinguistico(kind){
  const cards=EXPANSAO[kind];
  const buscado=norm(q.value.trim());
  const rows=cards.filter(c=>norm(c.slice(0,3).flat().join(' ')).includes(buscado));
  const top=entry(kind==='gramatica'?'Gramática documentada':'Conjugação documentada',[
    'Guia de estudo, não uma gramática universal. Tolkien revisou suas línguas durante décadas; os exemplos indicam a fase e o nível de certeza.',
    'As formas modernas de estudo e reconstruções não são apresentadas como citações de Tolkien.'
  ]);
  node('p',rows.length+' de '+cards.length+' estudos',top);
  for(const [title,language,details,url] of rows){
    const a=entry(title,[language,...(Array.isArray(details)?details:[details])]);
    fonteFicha(a,'Consultar referência',url);
  }
}
function consultaAssistida(){
  const a=entry('Tradução assistida — consulta documentada',[
    'Pesquisa palavras e expressões já registradas, nas duas direções. Uma frase só recebe tradução integral se corresponder a uma expressão documentada deste Atlas.',
    'Para texto novo, mostra possibilidades por palavra sem construir uma frase artificial. Não infere flexões, mutações, sintaxe nem significados desconhecidos.'
  ]);
  const labels={ad:'Adûnaic',bs:'Língua Negra',dun:'Terrapardense',eas:'Orientais',ed:'Falas dos Edain',ent:'Entês',kh:'Khuzdul',nan:'Nandorin',norths:'Sindarin do Norte',q:'Quenya',roh:'Rohírico',s:'Sindarin',t:'Telerin',tal:'Taliska',val:'Valarin',van:'Vanyarin',wes:'Westron',wos:'Língua dos Drúedain'};
  const lang=node('select',undefined,a);lang.id='alAssLinguas';lang.setAttribute('aria-label','Língua da consulta');
  Object.entries(labels).sort((a,b)=>a[1].localeCompare(b[1],'pt')).forEach(([v,t])=>{const o=node('option',t,lang);o.value=v});lang.value='q';
  const direction=node('select',undefined,a);direction.id='alAssDirecao';direction.setAttribute('aria-label','Direção da consulta');
  [['pt','Português → língua escolhida'],['el','Língua escolhida → português']].forEach(([v,t])=>{const o=node('option',t,direction);o.value=v});
  const input=node('textarea',undefined,a);input.id='alAssTexto';input.setAttribute('aria-label','Palavra ou frase para consultar');input.maxLength=200;input.rows=3;input.placeholder='Ex.: estrela, ou uma frase registrada';
  const pub=node('label',undefined,a);pub.style.display='flex';pub.style.alignItems='center';pub.style.gap='8px';const chk=node('input',undefined,pub);chk.type='checkbox';chk.checked=true;chk.id='alAssPublicado';chk.style.width='22px';pub.append('Somente verbetes das obras publicadas');
  const button=node('button','Consultar',a);button.type='button';button.id='alAssConsultar';
  const result=node('div',undefined,a);result.id='alAssResultado';result.setAttribute('aria-live','polite');
  const normalize=s=>norm(s.normalize('NFC')).replace(/[’']/g,"'").replace(/[.,!?;:]+/g,' ').replace(/\s+/g,' ').trim();
  const glossParts=s=>s.split(/[;,/]/).map(normalize).filter(Boolean);
  function run(){
    result.replaceChildren();
    const text=input.value.trim();if(!text){node('p','Digite uma palavra ou frase.',result);return}
    const key=normalize(text), isPt=direction.value==='pt', language=labels[lang.value];
    const phrase=FRASES.filter(p=>p[0]===language&&normalize(isPt?p[2]:p[1])===key);
    if(phrase.length){
      for(const p of phrase){node('h3',isPt?p[1]:p[2],result);node('p','Expressão registrada: '+p[3],result);}
      return;
    }
    let D=[];try{D=JSON.parse(document.getElementById('atlas-lexico-dados').textContent)}catch(e){}
    D=D.filter(r=>r[0]===lang.value&&(!chk.checked||r[4]));
    const exact=t=>D.filter(r=>isPt?glossParts(r[2]).includes(t)||normalize(r[2])===t:normalize(r[1])===t).sort((a,b)=>b[4]-a[4]);
    function show(token,rows){
      const box=node('article',undefined,result);box.className='al-entry';node('h3',token,box);
      if(!rows.length){node('p','Sem correspondência exata nesta base e no filtro selecionado.',box);return;}
      rows.slice(0,12).forEach(r=>{const p=node('p',undefined,box);node('strong',r[1],p);p.append(' — '+r[2]+' · '+(r[3]||'classe não especificada')+' · '+(r[4]?'obra publicada':'notas/rascunhos de Tolkien') );});
      if(rows.length>12)node('small',rows.length+' correspondências; veja o Léxico para explorar todas.',box);
    }
    const full=exact(key);if(full.length){node('p','Correspondência lexical exata (não tradução de uma frase nova):',result);show(text,full);return;}
    const words=key.split(' ').filter(Boolean);
    if(words.length===1){show(text,[]);return}
    node('p','Frase não localizada. Abaixo, só candidatos individuais; não são uma tradução:',result);
    for(const w of words.slice(0,18))show(w,exact(w));
    if(words.length>18)node('p','Consulta limitada a 18 palavras por vez.',result);
  }
  button.onclick=run;
  input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();run()}});
  fonteFicha(a,'Base lexical Eldamo — Paul Strack (CC BY 4.0)','https://eldamo.org/content/languages/index.html');
}
