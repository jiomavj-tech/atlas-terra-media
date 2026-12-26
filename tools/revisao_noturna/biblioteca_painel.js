/* Inventário privativo e trilhas de leitura. Não sincroniza nem transmite dados. */
const filtroAcervo=document.getElementById('worksAcervoFilter');
const trilhaSelect=document.getElementById('worksTrilhaSelect');
const trilhaDetalhes=document.getElementById('worksTrilhaDetalhes');
const acervoResumo=document.getElementById('worksAcervoResumo');
function livrosInventariaveis(){return catalog.filter(w=>w.type==='Livro'&&w.id!=='historybook')}
function acervoDados(){try{const d=JSON.parse(localStorage.getItem('atlasBibliotecaAcervoV1')||'{}');return d&&typeof d==='object'&&!Array.isArray(d)?d:{}}catch(e){return {}}}
function salvarAcervo(id,tem){try{const d=acervoDados();if(tem)d[id]=true;else delete d[id];localStorage.setItem('atlasBibliotecaAcervoV1',JSON.stringify(d));return true}catch(e){return false}}
function acervoAceita(w,d,progresso){
 const val=filtroAcervo.value;if(val==='all')return true;
 if(w.type!=='Livro'||w.id==='historybook')return false;
 if(val==='tenho')return d[w.id]===true;
 if(val==='nao-marcado')return d[w.id]!==true;
 return (progresso[w.id]?.status||'nao-lido')===val;
}
function atualizarResumoAcervo(){
 const d=acervoDados(),t=livrosInventariaveis(),p=leituraDados();
 acervoResumo.textContent=t.filter(w=>d[w.id]===true).length+' de '+t.length+' fichas marcadas como tenho exemplar · '+t.filter(w=>p[w.id]?.status==='concluido').length+' concluídas. A contagem inclui volumes e antologias que se sobrepõem; não representa o número de textos únicos.';
}
function painelAcervo(w,panel){
 const label=el('label','Tenho exemplar (impresso ou digital)');label.htmlFor='worksOwnBook';
 const input=el('input');input.type='checkbox';input.id='worksOwnBook';input.checked=acervoDados()[w.id]===true;
 const msg=el('p');msg.id='worksOwnFeedback';msg.setAttribute('role','status');
 input.onchange=()=>{const ok=salvarAcervo(w.id,input.checked);if(!ok)input.checked=!input.checked;
  msg.textContent=ok?'Acervo atualizado neste aparelho.':'Não foi possível salvar o acervo.';
  render();mostrarTrilha();
 };
 const wrap=el('div');wrap.className='works-own';wrap.append(input,label);panel.append(wrap,msg);
}
function mostrarTrilha(){
 const r=TRILHAS_BIBLIO.find(x=>x.id===trilhaSelect.value);
 trilhaDetalhes.replaceChildren();if(!r)return;
 const prog=leituraDados(),ids=r.ids.filter(id=>byKey.has(id));
 const total=ids.filter(id=>prog[id]?.status==='concluido').length;
 trilhaDetalhes.append(el('p',r.intro),el('p',total+' de '+ids.length+' fichas marcadas como concluídas.'));
 const ol=el('ol');ids.forEach(id=>{const w=byKey.get(id),li=el('li');const b=chip(w.title,()=>window.AtlasBiblioteca.abrir(id));li.append(b);if(prog[id]?.status==='concluido')li.append(el('span',' ✓ Lido'));ol.append(li)});trilhaDetalhes.append(ol);
 if(r.id==='primeira'){
  const p=el('p','O Senhor dos Anéis pode ser lido em um único volume ou em três: não são obras diferentes. Abra diretamente a ficha da edição que você possui.');trilhaDetalhes.append(p);
 }
}
function iniciarTrilhas(){
 for(const r of TRILHAS_BIBLIO){const o=el('option',r.title);o.value=r.id;trilhaSelect.append(o)}
 trilhaSelect.onchange=mostrarTrilha;mostrarTrilha();
 filtroAcervo.onchange=()=>{if(filtroAcervo.value!=='all')kind.value='Livro';render()};
}
function leituraAtivaBiblioteca(){
 if(window.AtlasLeitura?.ativo)return window.AtlasLeitura.ativo();
 try{const l=JSON.parse(localStorage.getItem('atlasLeitura')||'null');return !!l&&typeof l==='object'&&typeof l.livro==='string'}catch(e){return false}
}
let fichaAtual=null;
function mostrarFichaProtegida(w){
 detail.append(el('h4','🔒 Detalhes narrativos ocultos'),el('p','Modo leitura ativo. Sinopses e conexões foram recolhidas nesta ficha. Os próprios títulos, edições e links externos ainda podem conter spoilers.'));
 detail.append(chip('Mostrar detalhes e conexões mesmo assim',()=>show(w,true)));
 if(w.type==='Livro'){
  fontesLivro({...w,biblioSource:null,biblioNote:null});
  bibliotecaPessoal(w);
 }
}
