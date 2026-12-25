/* Seletor de capítulos e avisos explícitos sobre o alcance da proteção. */
(()=>{'use strict';
const A=window.AtlasLeitura,gal=document.getElementById('atlasV50Gallery'),search=document.getElementById('atlasV50Search');
if(!A||!gal)return;
const box=document.createElement('div');box.id='atlasLeituraBox';
const lab=document.createElement('label');lab.textContent='📖 Até onde já li (capítulo concluído):';lab.htmlFor='atlasLeitura';
const sel=document.createElement('select');sel.id='atlasLeitura';
function op(parent,v,t){const o=document.createElement('option');o.value=v;o.textContent=t;parent.append(o)}
op(sel,'','Sem filtro (mostra tudo)');for(const [title,opts] of A.options()){const group=document.createElement('optgroup');group.label=title;for(const [value,text] of opts)op(group,value,text);sel.append(group)}
const aviso=document.createElement('p');aviso.id='atlasLeituraAviso';aviso.setAttribute('aria-live','polite');
const resume=document.createElement('div');resume.id='atlasLeituraRetomar';
box.append(lab,sel,resume,aviso);(search||gal).before(box);
const note=document.createElement('p');note.id='atlasLeituraAvisoGeral';note.className='atlas-leitura-alerta';note.hidden=true;
const header=document.getElementById('atlasUxTop');if(header)header.append(note);
const avisoHome=document.createElement('div');avisoHome.id='atlasLeituraAvisoInicio';avisoHome.className='atlas-leitura-alerta';avisoHome.hidden=true;
const home=document.getElementById('atlasAtualizar');if(home)home.after(avisoHome);
function atualiza(){
 sel.value=A.atual(); resume.replaceChildren();
 for(const [v,t] of A.saved()){if(v===A.atual())continue;const b=document.createElement('button');b.type='button';b.textContent='Retomar '+t;b.onclick=()=>A.set(v);resume.append(b)}
 aviso.textContent=A.ativo()?'Protege os nomes e as fichas de Pessoas, os resultados da busca do Início e os links diretos. Só são mostradas entradas com referência conferida até o capítulo. Retratos e biografias completas exigem confirmação. Mapas, Teia, cronologia, genealogias, Línguas, Fé e outras áreas NÃO são filtrados.':'Escolha a obra e o último capítulo concluído para proteger a leitura. Seu progresso por obra fica salvo neste aparelho.';
 note.hidden=!A.ativo();note.textContent=A.ativo()?'📖 Leitura protegida em Pessoas e busca. Outras áreas podem conter spoilers.':'';
 avisoHome.hidden=!A.ativo();avisoHome.replaceChildren();if(A.ativo()){
 const p=document.createElement('p');p.textContent='📖 Modo leitura ativo: '+A.capLabel(A.livro(),A.cap())+'. A Teia do Início foi ocultada; outras áreas podem conter spoilers.';avisoHome.append(p);
 const b=document.createElement('button');b.type='button';b.textContent='Ajustar leitura';b.onclick=()=>{const s=document.getElementById('atlasUxSelect');if(s){s.value='atlas-portraits';s.dispatchEvent(new Event('change'));box.scrollIntoView({block:'start'})}};avisoHome.append(b)
 }
 if(window.AtlasLeituraRefresh)AtlasLeituraRefresh();
 if(window.atlasFavoritosDesenhar)atlasFavoritosDesenhar();
 if(window.AtlasBusca&&document.getElementById('atlasV50HomeSearch')?.value.trim())AtlasBusca.buscar()
}
sel.onchange=()=>A.set(sel.value);document.addEventListener('atlas:leitura',atualiza);atualiza();
})();
