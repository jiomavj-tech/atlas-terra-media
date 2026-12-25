/* Biblioteca pessoal: nada é enviado ao servidor; o PDF fica no IndexedDB. */
const normLivro=t=>String(t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLocaleLowerCase('pt-BR');
const livroProgressKey='atlasBibliotecaProgressoV1';
function leituraDados(){try{const d=JSON.parse(localStorage.getItem(livroProgressKey)||'{}');return d&&typeof d==='object'&&!Array.isArray(d)?d:{}}catch(e){return {}}}
function salvarLivro(id,valor){try{const d=leituraDados();d[id]=valor;localStorage.setItem(livroProgressKey,JSON.stringify(d));return true}catch(e){return false}}
function linkLivro(url,label){const a=el('a',label);a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a}
let pdfDB=null,pdfURL=null;
function abrirPDFDB(){if(pdfDB)return pdfDB;pdfDB=new Promise((resolve,reject)=>{
 if(!window.indexedDB){reject(new Error('Armazenamento local indisponível.'));return}
 const req=indexedDB.open('AtlasBibliotecaPDF',1);
 req.onupgradeneeded=()=>{if(!req.result.objectStoreNames.contains('livros'))req.result.createObjectStore('livros',{keyPath:'id'})};
 req.onsuccess=()=>resolve(req.result);req.onerror=()=>reject(req.error||new Error('Falha ao abrir armazenamento.'));
});pdfDB.catch(()=>{pdfDB=null});return pdfDB}
async function pdfAcao(tipo,id,record){const db=await abrirPDFDB();return new Promise((resolve,reject)=>{
 const tx=db.transaction('livros',tipo==='get'?'readonly':'readwrite'),store=tx.objectStore('livros');
 let request,resultado;if(tipo==='get')request=store.get(id);else if(tipo==='put')request=store.put(record);else request=store.delete(id);
 request.onsuccess=()=>{resultado=request.result};tx.oncomplete=()=>resolve(resultado);
 tx.onerror=()=>reject(tx.error||request.error||new Error('Falha no armazenamento.'));tx.onabort=()=>reject(tx.error||new Error('Armazenamento interrompido.'));
})}
function liberarPDF(){if(pdfURL){URL.revokeObjectURL(pdfURL);pdfURL=null}}
function fontesLivro(w){
 if(!w.original&&!w.url)return;
 const panel=el('div');panel.className='works-biblio';panel.append(el('h4','Ficha bibliográfica'));
 if(w.original)panel.append(el('p','Título original: '+w.original));
 if(w.year)panel.append(el('p','Publicação original: '+w.year));
 if(w.editor)panel.append(el('p','Autoria / edição: '+w.editor));
 if(w.group)panel.append(el('p','Coleção: '+w.group));
 if(w.kind)panel.append(el('p','Classificação: '+w.kind));
 if(w.biblioSource&&w.biblioSource!==w.source)panel.append(el('p',w.biblioSource));
 if(w.biblioNote&&w.biblioNote!==w.note)panel.append(el('p',w.biblioNote));
 if(w.url){const p=el('p');p.append(linkLivro(w.url,'Consultar edição / fonte oficial'));panel.append(p)}
 if(w.digital){const p=el('p');p.append(linkLivro(w.digital,w.digitalLabel||'Consultar edição digital autorizada'));panel.append(p)}
 panel.append(el('p','O Atlas não distribui PDFs integrais de edições comerciais. Os links oficiais podem oferecer compra, empréstimo, amostra ou informações da edição.'));detail.append(panel)
}
function bibliotecaPessoal(w){
 if(w.type!=='Livro')return;
 if(w.id==='historybook'){
  const vols=catalog.filter(x=>/^home\d{2}$/.test(x.id)),d=leituraDados(),n=vols.filter(x=>d[x.id]?.status==='concluido').length;
  const panel=el('div');panel.className='works-biblio';panel.append(el('h4','A coleção volume por volume'),el('p',n+' de '+vols.length+' volumes marcados como lidos neste aparelho.'));
  const buttons=el('div');buttons.className='works-chips';vols.forEach(x=>buttons.append(chip(x.title,()=>show(x))));panel.append(buttons);detail.append(panel);return
 }
 const panel=el('div');panel.className='works-biblio works-pessoal';panel.dataset.book=w.id;panel.append(el('h4','Minha leitura — neste aparelho'));
 const progress=leituraDados()[w.id]||{},label=el('label','Situação de leitura');label.htmlFor='worksReadStatus';
 const select=el('select');select.id='worksReadStatus';[['nao-lido','Não comecei'],['lendo','Estou lendo'],['concluido','Concluído']].forEach(([v,t])=>{const o=el('option',t);o.value=v;select.append(o)});select.value=progress.status||'nao-lido';
 const pageLabel=el('label','Última página lida (opcional)');pageLabel.htmlFor='worksReadPage';
 const page=el('input');page.id='worksReadPage';page.type='number';page.inputMode='numeric';page.min='0';page.max='100000';page.placeholder='Página';page.value=progress.page??'';
 const result=el('p');result.id='worksReadFeedback';result.setAttribute('role','status');
 function salvar(){const raw=page.value.trim(),n=Number(raw);if(raw&&(!Number.isInteger(n)||n<0||n>100000)){result.textContent='Informe um número de página válido.';return}result.textContent=salvarLivro(w.id,{status:select.value,page:raw?n:null})?'Progresso salvo neste aparelho.':'Não foi possível salvar o progresso.'}
 select.onchange=page.onchange=salvar;
 panel.append(label,select,pageLabel,page,result);
 if(['hobbit','lotr','silmarillion','lotrvol1','lotrvol2','lotrvol3'].includes(w.id)){
  panel.append(el('p','Para proteger os personagens por capítulo, use o modo sem spoilers existente em Pessoas → Até onde já li. A página anotada aqui não muda esse filtro.'));
  panel.append(chip('Abrir modo sem spoilers',()=>{const s=document.getElementById('atlasUxSelect');if(s){s.value='atlas-portraits';s.dispatchEvent(new Event('change'));document.getElementById('atlasLeituraBox')?.scrollIntoView({block:'start'})}}))
 }else panel.append(el('p','Este acompanhamento guarda a página ou conclusão, mas não filtra spoilers por capítulo nesta obra.'));
 const local=el('div');local.className='works-pdf-local';local.append(el('h4','Meu PDF particular'));
 local.append(el('p','Selecione uma cópia que você tem autorização para usar. Ela fica apenas neste navegador, não é enviada ao GitHub ou à internet, e não é compartilhada com amigos. Limpar os dados do navegador remove a cópia local; guarde sempre o original.'));
 const l=el('label','Adicionar ou substituir PDF');l.htmlFor='worksPDFFile';
 const input=el('input');input.id='worksPDFFile';input.type='file';input.accept='application/pdf,.pdf';
 const status=el('p');status.id='worksPDFStatus';status.setAttribute('role','status');
 const actions=el('div');actions.className='works-pdf-actions';local.append(l,input,status,actions);panel.append(local);detail.append(panel);
 async function atualizar(){
  if(!panel.isConnected)return;actions.replaceChildren();liberarPDF();
  try{const rec=await pdfAcao('get',w.id);if(!panel.isConnected)return;
   if(!rec){status.textContent='Nenhum PDF guardado neste aparelho.';return}
   status.textContent='PDF local: '+rec.name+' ('+(rec.size/1048576).toFixed(2)+' MB).';
   pdfURL=URL.createObjectURL(rec.blob);
   const a=linkLivro(pdfURL,'Abrir meu PDF');a.id='worksPDFOpen';
   const baixar=el('a','Baixar cópia local');baixar.id='worksPDFDownload';baixar.href=pdfURL;baixar.download=rec.name;
   const remove=chip('Remover cópia local',async()=>{
    if(!confirm('Remover apenas esta cópia guardada no Atlas? O arquivo original não será excluído.'))return;
    try{await pdfAcao('delete',w.id);await atualizar()}catch(e){status.textContent='Não foi possível remover a cópia.'}
   });actions.append(a,baixar,remove);
  }catch(e){if(panel.isConnected)status.textContent='O navegador não permitiu guardar ou abrir arquivos locais. Mantenha o PDF original.'}
 }
 input.onchange=async()=>{
  const f=input.files&&input.files[0];if(!f)return;
  if(f.size>100*1024*1024){status.textContent='Limite por PDF: 100 MB. O arquivo original continua intacto.';input.value='';return}
  try{const bytes=new Uint8Array(await f.slice(0,5).arrayBuffer());
   if(String.fromCharCode(...bytes)!=='%PDF-'){status.textContent='Arquivo inválido: selecione um PDF.';input.value='';return}
   input.disabled=true;status.textContent='Guardando somente neste aparelho…';
   await pdfAcao('put',w.id,{id:w.id,name:f.name,size:f.size,blob:new Blob([f],{type:'application/pdf'})});input.value='';await atualizar();
  }catch(e){status.textContent='Não foi possível guardar o PDF (espaço ou permissão do navegador). O original não foi alterado.'}
  finally{input.disabled=false}
 };
 atualizar()
}
