"""Etapa 3 do plano: endereço para cada tela e ficha; Voltar do Android volta uma tela.

Rodar da raiz:  python tools/rotas/integrar.py
"""
from pathlib import Path

ARQ = Path('index.html')
h = ARQ.read_text(encoding='utf-8')
if 'id="atlas-rotas-script"' in h:
    print('Já integrado.')
    raise SystemExit(0)


def uma_vez(velho, novo):
    global h
    assert h.count(velho) == 1, (h.count(velho), velho[:100])
    h = h.replace(velho, novo, 1)


ROTAS = r'''<script id="atlas-rotas-script">
(()=>{'use strict';
/* v12.55: cada tela e cada ficha de personagem tem o seu endereço (#teia-viva, #pessoa/frodo-bolseiro).
   O Voltar do celular volta uma tela, e o link de uma ficha abre direto nela. */
const sel=document.getElementById('atlasUxSelect'),perfil=document.getElementById('atlasV50Profile');
if(!sel||!window.history||!history.pushState)return;
const slug=t=>String(t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'');
function nomes(){try{return window.atlasRelationsAuditV76().map(p=>p.name)}catch(e){return[]}}
function nomeDe(s){return nomes().find(n=>slug(n)===s)}
function perfilAberto(){return document.body.dataset.view==='atlas-portraits'&&perfil&&!perfil.hidden}
function rotaAtual(){const v=document.body.dataset.view||'atlas-home';if(perfilAberto()){const t=perfil.querySelector('h2,h3');if(t&&t.textContent.trim())return'pessoa/'+slug(t.textContent)}return v}
function lerHash(){let r='';try{r=decodeURIComponent(location.hash.slice(1))}catch(e){}return r||'atlas-home'}
let atual=rotaAtual(),aplicando=0,agendado=0;
function registrar(){agendado=0;if(aplicando)return;const r=rotaAtual();
 /* mesma tela: o código antigo pode ter trocado o endereço mesmo assim (ex.: reabrir a mesma ficha) */
 if(r===atual){if(location.hash!=='#'+r)history.replaceState({atlas:r},'','#'+r);return}
 /* o código antigo troca o endereço da tela anterior; devolvo o dela e abro uma entrada nova */
 history.replaceState({atlas:atual},'','#'+atual);history.pushState({atlas:r},'','#'+r);atual=r;
 document.dispatchEvent(new CustomEvent('atlas:rota',{detail:{rota:r}}))}
function agendar(){if(!agendado){agendado=1;setTimeout(registrar,0)}}
function aplicar(r){aplicando++;
 try{
  if(r.startsWith('pessoa/')){const n=nomeDe(r.slice(7));if(n)document.dispatchEvent(new CustomEvent('atlas:open-person',{detail:{name:n}}))}
  else{if(perfilAberto()&&r==='atlas-portraits'){const b=perfil.querySelector('.atlas-v50-back');if(b)b.click()}
   if(document.body.dataset.view!==r&&(document.getElementById(r)||[...sel.options].some(o=>o.value===r))){sel.value=r;sel.dispatchEvent(new Event('change'))}}
 }finally{setTimeout(()=>{aplicando--;atual=rotaAtual();history.replaceState({atlas:atual},'','#'+atual)},0)}}
window.addEventListener('popstate',()=>{const r=lerHash();if(r!==rotaAtual())aplicar(r);else atual=r});
new MutationObserver(agendar).observe(document.body,{attributes:true,attributeFilter:['data-view']});
if(perfil)new MutationObserver(agendar).observe(perfil,{attributes:true,attributeFilter:['hidden'],childList:true});
/* abriu por um link de ficha: entra no Início e abre a ficha por cima, para o Voltar levar ao Início */
const inicial=lerHash();
history.replaceState({atlas:'atlas-home'},'','#'+(inicial.startsWith('pessoa/')?'atlas-home':atual));
if(inicial.startsWith('pessoa/')&&nomeDe(inicial.slice(7))){atual='atlas-home';setTimeout(()=>{document.dispatchEvent(new CustomEvent('atlas:open-person',{detail:{name:nomeDe(inicial.slice(7))}}))},0)}
window.AtlasRotas={atual:()=>rotaAtual(),slug,nomeDe,ir:r=>{if(r!==rotaAtual())aplicar(r)}};
})();
</script>'''

uma_vez('</body></html>', ROTAS + '\n</body></html>')

# compartilhar manda a tela ou a ficha aberta
uma_vez("const data={title:'Atlas da Terra-média',text:'Conheça o Atlas da Terra-média: explore personagens, mapas e histórias de Tolkien!',url:URL_PUBLICA};",
        "function dados(){const r=window.AtlasRotas?AtlasRotas.atual():'atlas-home';\n"
        " /* v12.55: manda o link da tela ou da ficha aberta */\n"
        " if(r.startsWith('pessoa/')){const t=document.querySelector('#atlasV50Profile h2,#atlasV50Profile h3');const n=t?t.textContent.trim():'';return{title:n+' — Atlas da Terra-média',text:'Veja a ficha de '+n+' no Atlas da Terra-média.',url:URL_PUBLICA+'#'+r}}\n"
        " return{title:'Atlas da Terra-média',text:'Conheça o Atlas da Terra-média: explore personagens, mapas e histórias de Tolkien!',url:r==='atlas-home'?URL_PUBLICA:URL_PUBLICA+'#'+r}}")
uma_vez("try{await navigator.share(data);return}", "const data=dados();\n    try{await navigator.share(data);return}")
uma_vez("try{await navigator.clipboard.writeText(URL_PUBLICA);aviso('Link do Atlas copiado!');return}", "try{await navigator.clipboard.writeText(dados().url);aviso('Link do Atlas copiado!');return}")
uma_vez("window.prompt('Copie o link do Atlas para compartilhar:',URL_PUBLICA);", "window.prompt('Copie o link do Atlas para compartilhar:',dados().url);")

ARQ.write_text(h, encoding='utf-8')
print('Etapa 3 integrada.')
