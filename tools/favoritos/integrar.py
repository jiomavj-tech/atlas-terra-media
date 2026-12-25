"""Etapa 7 do plano: favoritos e "continuar de onde parei".

Rodar da raiz:  python tools/favoritos/integrar.py
"""
from pathlib import Path

ARQ = Path('index.html')
h = ARQ.read_text(encoding='utf-8')
if 'id="atlas-favoritos-script"' in h:
    print('Já integrado.')
    raise SystemExit(0)


def uma_vez(velho, novo):
    global h
    assert h.count(velho) == 1, (h.count(velho), velho[:100])
    h = h.replace(velho, novo, 1)


CSS = '''<style id="atlas-favoritos-css">
#atlasFavoritosInicio{margin:12px 0;padding:12px 14px;border:1px solid #6d6346;border-radius:14px;background:#13261f}
#atlasFavoritosInicio[hidden]{display:none!important}
#atlasFavoritosInicio h3{margin:0 0 8px;font-size:15px;color:#e8c783;font-family:system-ui,sans-serif}
#atlasFavoritosInicio .af-lista{display:flex;flex-wrap:wrap;gap:8px}
#atlasFavoritosInicio button{min-height:44px;padding:8px 12px;border-radius:22px;border:1px solid #8c784b;background:#18372e;color:#f1e2bb;font-size:14px}
#atlasFavoritosInicio .af-continuar{display:block;width:100%;margin-bottom:10px;border-radius:12px;text-align:left;background:#1d3a30;border-color:#d4b16a}
.atlas-fav-btn{margin:0 0 10px;min-height:44px;padding:8px 14px;border-radius:22px;border:1px solid #d4b16a;background:#18372e;color:#f6e7bd;font-size:15px}
.atlas-fav-btn[aria-pressed="true"]{background:#d4b16a;color:#102b25;font-weight:700}
</style>'''

# bloco do Início montado já durante o carregamento (lê só o que está guardado no celular)
BLOCO = r'''<div id="atlasFavoritosInicio" hidden></div>
<script>(function(){
/* v12.57: favoritos e "continuar de onde parei" já aparecem no lugar certo, sem esperar o resto do Atlas */
function ler(k,d){try{return JSON.parse(localStorage.getItem(k)||'')||d}catch(e){return d}}
window.atlasFavoritosDesenhar=function(){var box=document.getElementById('atlasFavoritosInicio');if(!box)return;
 var fav=ler('atlasFavoritos',[]),ult=ler('atlasUltimaFicha',null);box.innerHTML='';
 function abrir(n){document.dispatchEvent(new CustomEvent('atlas:open-person',{detail:{name:n}}))}
 if(ult&&ult.nome){var c=document.createElement('button');c.type='button';c.className='af-continuar';c.textContent='↩ Continuar: '+ult.nome;c.onclick=function(){abrir(ult.nome)};box.appendChild(c)}
 if(fav.length){var h=document.createElement('h3');h.textContent='⭐ Seus favoritos';box.appendChild(h);var l=document.createElement('div');l.className='af-lista';
  fav.forEach(function(f){var b=document.createElement('button');b.type='button';b.textContent=f.nome;b.onclick=function(){abrir(f.nome)};l.appendChild(b)});box.appendChild(l)}
 box.hidden=!(fav.length||(ult&&ult.nome))};
window.atlasFavoritosDesenhar();
})()</script>
'''
uma_vez('<div id="atlasHomeGraph" aria-label="Teia completa da Terra-média em esfera">',
        BLOCO + '<div id="atlasHomeGraph" aria-label="Teia completa da Terra-média em esfera">')

JS = r'''<script id="atlas-favoritos-script">
(()=>{'use strict';
/* v12.57: estrela nas fichas de personagem; o Início lembra a última ficha aberta */
const perfil=document.getElementById('atlasV50Profile');if(!perfil)return;
const ler=(k,d)=>{try{return JSON.parse(localStorage.getItem(k)||'')||d}catch(e){return d}};
const gravar=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
function nomeAberto(){if(perfil.hidden)return'';const t=perfil.querySelector('h2,h3');return t?t.textContent.trim():''}
function botao(){const n=nomeAberto();if(!n)return;
 gravar('atlasUltimaFicha',{nome:n,em:Date.now()});
 let b=perfil.querySelector('.atlas-fav-btn');
 if(!b){b=document.createElement('button');b.type='button';b.className='atlas-fav-btn';
  b.onclick=()=>{const m=nomeAberto();let f=ler('atlasFavoritos',[]);const tem=f.some(x=>x.nome===m);f=tem?f.filter(x=>x.nome!==m):[{nome:m,em:Date.now()}].concat(f).slice(0,30);gravar('atlasFavoritos',f);marcar(b,!tem);if(window.atlasFavoritosDesenhar)atlasFavoritosDesenhar()};
  const voltar=perfil.querySelector('.atlas-v50-back');voltar?voltar.after(b):perfil.prepend(b)}
 marcar(b,ler('atlasFavoritos',[]).some(x=>x.nome===n));
 if(window.atlasFavoritosDesenhar)atlasFavoritosDesenhar()}
function marcar(b,on){b.setAttribute('aria-pressed',String(on));b.textContent=on?'★ Nos favoritos':'☆ Favoritar'}
let t=0;new MutationObserver(()=>{clearTimeout(t);t=setTimeout(botao,0)}).observe(perfil,{attributes:true,attributeFilter:['hidden'],childList:true});
botao();
})();
</script>'''

assert h.count('</head>') == 1 and h.count('</body></html>') == 1
h = h.replace('</head>', CSS + '\n</head>', 1).replace('</body></html>', JS + '\n</body></html>', 1)
ARQ.write_text(h, encoding='utf-8')
print('Etapa 7 integrada.')
