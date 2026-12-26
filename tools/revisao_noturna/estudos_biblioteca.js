(()=>{
 'use strict';
 const ligacoes=__LIGACOES__;
 const bib=window.AtlasBiblioteca,fe=window.AtlasFe,rotas=window.AtlasEstudosLinks;
 if(!bib||!fe||!rotas)return;
 const books=new Map(bib.buscar('').map(b=>[b.id,b]));
 const inverse=new Map();
 const tipos={fe:'Fé e Filosofia',estudo:'Roteiro literário'};
 for(const tipo of Object.keys(ligacoes))for(const [id,ids] of Object.entries(ligacoes[tipo])){
  for(const b of ids){if(!inverse.has(b))inverse.set(b,[]);inverse.get(b).push([tipo,id])}
 }
 const node=(tag,txt)=>{const e=document.createElement(tag);if(txt)e.textContent=txt;return e};
 function link(tipo,id,titulo,group){
  const r=rotas.chave(tipo,id);
  if(!r||!titulo)return null;
  const li=node('li'),a=node('a',titulo);
  a.href='#'+r;
  a.onclick=e=>{if(e.ctrlKey||e.altKey||e.metaKey||e.shiftKey||e.button!==0)return;e.preventDefault();rotas.abrir(r,true)};
  li.append(a);if(group)li.append(node('small',' · '+group));return li
 }
 function painel(root,key,title,note,rows){
  if(!root||root.querySelector(':scope > [data-bib-xref]')?.dataset.bibXref===key)return;
  root.querySelector(':scope > [data-bib-xref]')?.remove();
  if(!rows.length)return;
  const d=node('details'),ul=node('ul');d.className='atlas-bib-xref';d.dataset.bibXref=key;
  d.append(node('summary',title+' ('+rows.length+')'),node('p',note),ul);
  rows.forEach(r=>ul.append(r));root.append(d)
 }
 function obras(tipo,id,root){
  const rows=(ligacoes[tipo][id]||[]).map(b=>books.get(b)).filter(Boolean).map(b=>link('livro',b.id,b.title,b.group)).filter(Boolean);
  painel(root,tipo+'/'+id,'📚 Obras para aprofundar','Fichas de edições e leituras relacionadas, não citações de página. Estudos de terceiros são interpretações; a referência primária e a fundamentação do estudo continuam acima.',rows)
 }
 const feRoot=document.getElementById('afReaderText'),bookRoot=document.getElementById('worksDetail');
 let pending=false;
 function updateFe(){obras('fe',feRoot.dataset.study,feRoot)}
 new MutationObserver(()=>{if(!pending){pending=true;queueMicrotask(()=>{pending=false;updateFe()})}}).observe(feRoot,{childList:true,attributes:true,attributeFilter:['data-study']});
 for(const card of document.querySelectorAll('#atlasEstudosLiterarios .ael-estudo[id^="ael-"]'))obras('estudo',card.id.slice(4),card.querySelector('.ael-corpo'));
 function updateBook(){
  // Mesmo os títulos dos estudos podem conter spoilers. O modo leitura
  // protegido nunca lista as conexões inversas do livro.
  if(window.AtlasLeitura?.ativo()){bookRoot.querySelector(':scope > [data-bib-xref]')?.remove();return}
  const id=bib.fichaId(),matches=inverse.get(id)||[];
  const rows=matches.map(([tipo,s])=>{
   const t=tipo==='fe'?fe.estudo(s)?.titulo:document.querySelector('#ael-'+s+' > summary')?.textContent;
   return link(tipo,s,t,tipos[tipo])
  }).filter(Boolean);
  painel(bookRoot,'livro/'+id,'🎓 Estudos relacionados','Roteiros e estudos originais do Atlas que citam esta obra ou a indicam como leitura complementar. Os títulos e textos podem conter spoilers.',rows)
 }
 new MutationObserver(updateBook).observe(bookRoot,{childList:true});
 document.addEventListener('atlas:leitura',updateBook);
 updateFe();updateBook();
 window.AtlasBibliotecaConexoes={contagem:()=>({fe:Object.keys(ligacoes.fe).length,estudo:Object.keys(ligacoes.estudo).length,ligacoes:[...inverse.values()].reduce((a,v)=>a+v.length,0)})}
})();
