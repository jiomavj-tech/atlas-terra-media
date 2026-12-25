/* Leitura por capítulos: estado local, catálogo conservador e rótulos seguros. */
(()=>{'use strict';
const DATA=__DATA__, KEYS=__KEYS__, PREV=__PREV__;
const books={hobbit:'O Hobbit',lotr:'O Senhor dos Anéis',silm:'O Silmarillion'};
const vols=[['A Sociedade do Anel','I',12],['A Sociedade do Anel','II',10],['As Duas Torres','III',11],['As Duas Torres','IV',10],['O Retorno do Rei','V',10],['O Retorno do Rei','VI',9]];
const hobbitTitles={1:'Uma festa inesperada',2:'Carneiro assado',3:'Um breve descanso',4:'Montanha acima, montanha adentro',5:'Adivinhas no escuro',10:'Uma acolhida calorosa',12:'Informação de dentro',13:'Fora de casa',16:'Um ladrão na noite',17:'Explode a tempestade',18:'A viagem de volta'};
function valid(l){return !!l&&Object.hasOwn(books,l.livro)&&Number.isInteger(l.cap)&&l.cap>=0&& (l.livro==='hobbit'?(l.cap<=19||l.cap===98):l.livro==='lotr'?l.cap<=63:l.cap<=28)}
function read(k,f){try{return JSON.parse(localStorage.getItem(k)||'null')??f}catch(e){return f}}
function save(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
let L=read('atlasLeitura',null);if(!valid(L))L=null;
let history=read('atlasLeituraProgressoV2',{});if(!history||Array.isArray(history)||typeof history!=='object')history={};
if(L)history[L.livro]=L.cap;
function ativo(){return L!==null}
function cap(){return L?.cap??null}
function key(n){return typeof n==='object'?n.key:KEYS[n]||n}
function row(n){return L&&DATA[L.livro]?.[key(n)]}
function naoApareceu(n){const d=row(n);return ativo()&&(!d||d[0]>L.cap)}
function label(n){const fallback=typeof n==='object'?n.name:String(n);return ativo()?(row(n)?.[2]||fallback):fallback}
function capLabel(livro,c,short=false){
 if(c===0)return books[livro]+' — antes da leitura';
 if(livro==='hobbit')return c===98?'O Hobbit — concluído':(short?'cap. ':'O Hobbit — cap. ')+c+(hobbitTitles[c]?': '+hobbitTitles[c]:'');
 if(livro==='lotr'){if(c===63)return 'O Senhor dos Anéis — narrativa e apêndices concluídos';let n=c;for(const [v,b,len] of vols){if(n<=len)return (short?'':v+' — ')+'Livro '+b+', cap. '+n;n-=len}}
 if(c===1)return 'Ainulindalë';if(c===2)return 'Valaquenta';if(c===27)return 'Akallabêth';if(c===28)return 'Dos Anéis de Poder e da Terceira Era';return 'Quenta Silmarillion — cap. '+(c-2);
}
function options(){const groups=[['O Hobbit',Array.from({length:20},(_,c)=>['hobbit:'+c,capLabel('hobbit',c)]).concat([['hobbit:98',capLabel('hobbit',98)]])]];
 let c=0;for(const [v,b,n] of vols){const o=[];if(c===0)o.push(['lotr:0','Antes de começar']);for(let i=1;i<=n;i++){c++;o.push(['lotr:'+c,capLabel('lotr',c,true)])}if(c===62)o.push(['lotr:63','Li também os apêndices']);groups.push([v+' · Livro '+b,o])}
 groups.push(['O Silmarillion',Array.from({length:29},(_,c)=>['silm:'+c,capLabel('silm',c)])]);return groups;
}
function applyFlag(){document.documentElement.dataset.atlasLeitura=ativo()?'ativa':'inativa'}
function set(value){const [livro,raw]=String(value||'').split(':');const next={livro,cap:Number(raw)};L=value&&valid(next)?next:null;if(L)history[L.livro]=L.cap;save('atlasLeituraProgressoV2',history);save('atlasLeitura',L);applyFlag();document.dispatchEvent(new CustomEvent('atlas:leitura'))}
function saved(){return Object.keys(books).filter(k=>valid({livro:k,cap:history[k]})).map(k=>[k+':'+history[k],books[k]])}
function show(profile,p,reveal){
 const v=document.createElement('article');v.className='atlas-spoiler-veu';v.setAttribute('aria-label','Ficha protegida');
 const heading=document.createElement('h2');heading.textContent=naoApareceu(p)?'🙈 Ficha protegida':label(p);v.append(heading);
 const info=document.createElement('p'),d=row(p);info.textContent=naoApareceu(p)?'Este personagem ainda não foi liberado no ponto escolhido, ou não tem referência suficientemente conferida para esta obra. Nome, retrato e biografia ficam ocultos.':'Já citado ou apresentado até o ponto de leitura escolhido.';
 v.append(info);
 if(!naoApareceu(p)&&d){const preview=PREV[L.livro]?.[key(p)];if(preview&&preview[0]<=L.cap){const summary=document.createElement('p');summary.textContent=preview[1];v.append(summary)}
 const ref=document.createElement('p');ref.textContent='Referência de leitura: '+capLabel(L.livro,d[0])+'. ';if(d[1]){const a=document.createElement('a');a.href=d[1];a.target='_blank';a.rel='noopener noreferrer';a.textContent='Consultar referência externa (pode conter spoilers)';ref.append(a)}v.append(ref)}
 const caution=document.createElement('p');caution.textContent='A biografia completa, retratos, relações e estudos podem antecipar fatos desta ou de outras obras.';v.append(caution);
 const b=document.createElement('button');b.type='button';b.textContent='Mostrar mesmo assim';b.onclick=reveal;v.append(b);profile.append(v)
}
applyFlag(); window.AtlasLeitura={ativo,cap,naoApareceu,contaDemais:n=>ativo(),label,set,saved,options,show,atual:()=>L?L.livro+':'+L.cap:'',livro:()=>L?.livro??null,capLabel};
})();
