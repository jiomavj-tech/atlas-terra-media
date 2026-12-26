(()=>{
'use strict';
const PUBLICO='https://jiomavj-tech.github.io/atlas-terra-media/';
const fe=window.AtlasFe,literatura=window.AtlasEstudosLiterarios,biblioteca=window.AtlasBiblioteca;
const dialog=document.getElementById('atlasFeDialog'),reader=document.getElementById('afReader'),text=document.getElementById('afReaderText');
const root=document.getElementById('atlasEstudosLiterarios');
if(!fe||!literatura||!biblioteca||!dialog||!reader||!text||!root)return;
// IDs públicos opacos e estáveis, independentes da ordem e do título da ficha.
// O URL não leva consultas, marcações, nomes de arquivos ou páginas lidas.
function codigo(tipo,id){
 let h=0xcbf29ce484222325n;
 for(const c of tipo+':'+id){h^=BigInt(c.codePointAt(0));h=BigInt.asUintN(64,h*0x100000001b3n)}
 return h.toString(16).padStart(16,'0')
}
const cards=[...root.querySelectorAll('.ael-estudo[id^="ael-"]')];
const litIds=cards.map(c=>c.id.slice(4));
const mapa=new Map();
for(const [tipo,ids] of [['fe',fe.ids()],['estudo',litIds],['livro',biblioteca.ids()]]){
 for(const id of ids){const key=tipo+'/'+codigo(tipo,id);if(mapa.has(key))throw new Error('Identificador público de estudo repetido');mapa.set(key,{tipo,id})}
}
const reconhece=r=>mapa.has(r);
const chave=(tipo,id)=>{const r=tipo+'/'+codigo(tipo,id);return mapa.has(r)?r:''};
const notificar=()=>document.dispatchEvent(new CustomEvent('atlas:estudo-rota'));
let ativo='';
function estudoAtivo(id){if(ativo!==id){ativo=id;notificar()}}
const original=literatura.abrir;
literatura.abrir=function(id){
 const result=original(id);
 estudoAtivo(litIds.includes(id)?id:'');
 return result
};
function limparLiteratura(){
 const c=ativo&&document.getElementById('ael-'+ativo);
 estudoAtivo('');
 if(c&&c.open)c.open=false
}
for(const card of cards){
 const id=card.id.slice(4);
 card.addEventListener('toggle',()=>{
  if(document.body.dataset.view!=='fontes-tolkien')return;
  if(card.open)estudoAtivo(id);else if(ativo===id)estudoAtivo('')
 });
}
for(const group of new Set(cards.map(c=>c.parentElement))){
 group.addEventListener('toggle',()=>{if(!group.open&&ativo&&group.contains(document.getElementById('ael-'+ativo)))limparLiteratura()});
}
new MutationObserver(()=>{if(document.body.dataset.view!=='fontes-tolkien'&&ativo)limparLiteratura()})
 .observe(document.body,{attributes:true,attributeFilter:['data-view']});
for(const [node,attr] of [[dialog,'open'],[reader,'hidden'],[text,'data-study']]){
 new MutationObserver(notificar).observe(node,{attributes:true,attributeFilter:[attr]})
}
function rota(){
 if(dialog.open&&!reader.hidden&&text.dataset.study){const r=chave('fe',text.dataset.study);if(r)return r}
 if(document.body.dataset.view==='obras'&&biblioteca.rotaId())return chave('livro',biblioteca.rotaId());
 if(document.body.dataset.view==='fontes-tolkien'&&ativo){const c=document.getElementById('ael-'+ativo);if(c?.open&&c.parentElement.open)return chave('estudo',ativo)}
 return ''
}
function sair(r){
 if(!r.startsWith('fe/')&&dialog.open)dialog.close();
 if(r==='fontes-tolkien')limparLiteratura();
 if(!r.startsWith('livro/'))biblioteca.limparRota()
}
function abrir(r,proteger=true){
 const target=mapa.get(r);if(!target)return false;
 if(rota()===r)return true;
 // Um link que chega de outro leitor não revela enredo automaticamente
 // a quem está no modo sem spoilers. A leitura só é aberta após autorização.
 if(target.tipo==='livro'){if(dialog.open)dialog.close();biblioteca.abrir(target.id);return true}
 if(proteger&&window.AtlasLeitura?.ativo()&&!window.confirm('Este conteúdo pode revelar acontecimentos ainda não lidos. Abrir mesmo assim?'))return false;
 if(target.tipo==='fe'){fe.abrirEstudo(target.id);return true}
 if(dialog.open)dialog.close();
 literatura.abrir(target.id);return true
}
async function copiar(tipo,id,status){
 const r=chave(tipo,id);if(!r)return false;
 const url=PUBLICO+'#'+r;
 const descricao=tipo==='livro'?'desta ficha':'deste estudo';
 if(navigator.clipboard&&typeof navigator.clipboard.writeText==='function'){
  try{await navigator.clipboard.writeText(url);status.textContent='Link '+descricao+' copiado.';return true}catch(e){}
 }
 window.prompt('Copie o endereço '+descricao+':',url);
 status.textContent='Endereço disponível para copiar.';return true
}
function controles(tipo,idFn,container,antes){
 const box=document.createElement('div');box.className='atlas-study-share';
 const btn=document.createElement('button');btn.type='button';btn.textContent='🔗 Copiar link deste estudo';
 const status=document.createElement('span');status.setAttribute('role','status');status.className='atlas-study-share-status';
 btn.addEventListener('click',()=>copiar(tipo,idFn(),status));box.append(btn,status);
 if(antes)container.insertBefore(box,antes);else container.append(box)
}
controles('fe',()=>text.dataset.study,reader,text);
for(const c of cards){const body=c.querySelector('.ael-corpo');if(body)controles('estudo',()=>c.id.slice(4),body,body.querySelector('label'))}
window.AtlasEstudosLinks={rota,reconhece,abrir,sair,chave,copiarLivro:(id,status)=>copiar('livro',id,status)};
})();
