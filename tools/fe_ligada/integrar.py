"""Etapa 12 do plano: Fé ligada ao resto do Atlas.

- Na ficha de cada personagem: "Estudos de Fé sobre <nome>".
- Em cada estudo da Fé: botões para abrir a ficha dos personagens citados.
As ligações vêm só da linha "Personagens" de cada estudo (nada inventado).
Rodar da raiz:  python tools/fe_ligada/integrar.py
"""
from pathlib import Path

ARQ = Path('index.html')
h = ARQ.read_text(encoding='utf-8')
if 'id="atlas-fe-ligada-script"' in h:
    print('Já integrado.')
    raise SystemExit(0)


def uma_vez(velho, novo):
    global h
    assert h.count(velho) == 1, (h.count(velho), velho[:100])
    h = h.replace(velho, novo, 1)


# 1) a Fé passa a responder "quais estudos citam este personagem" e a abrir um estudo pelo id
uma_vez("window.AtlasFe={open:open,",
        "/* v12.58: ligação com as fichas de personagem (só pela linha Personagens de cada estudo) */\n"
        "function casaNome(token,nome){const t=norm(token.trim()),n=norm(nome.trim());if(!t||!n)return false;const A={sam:'samwise'};const t2=A[t]||t;return t2===n||n.startsWith(t2+' ')||t2.startsWith(n+' ')||t2.startsWith(n+',')}\n"
        "function estudosDe(nome){return DATA.filter(d=>String(d[3]||'').split(/[;]/).some(x=>casaNome(x,nome))).map(d=>({id:d[0],area:d[1],titulo:d[2]}))}\n"
        "function abrirEstudo(id){open('');render();const i=found.findIndex(d=>d[0]===id);if(i>=0)showStudy(i)}\n"
        "function estudo(id){const d=DATA.find(x=>x[0]===id);return d?{id:d[0],area:d[1],titulo:d[2],personagens:String(d[3]||'').split(';').map(x=>x.trim()).filter(Boolean)}:null}\n"
        "window.AtlasFe={open:open,estudosDe:estudosDe,abrirEstudo:abrirEstudo,estudo:estudo,casaNome:casaNome,")

CSS = '''<style id="atlas-fe-ligada-css">
.atlas-fe-ligada{margin:14px 0;padding:12px 14px;border:1px solid #6d6346;border-radius:12px;background:#13261f}
.atlas-fe-ligada h4{margin:0 0 8px;color:#e8c783;font-size:15px}
.atlas-fe-ligada .afl-lista{display:flex;flex-wrap:wrap;gap:8px}
.atlas-fe-ligada button{min-height:44px;padding:8px 12px;border-radius:10px;border:1px solid #8c784b;background:#18372e;color:#f1e2bb;font-size:14px;text-align:left}
.atlas-fe-ligada button small{display:block;color:#b9cbb9;font-size:12px}
</style>'''

JS = r'''<script id="atlas-fe-ligada-script">
(()=>{'use strict';
/* v12.58: fichas de personagem e estudos de Fé apontam uns para os outros */
const perfil=document.getElementById('atlasV50Profile'),leitor=document.getElementById('afReaderText');
if(!window.AtlasFe||!AtlasFe.estudosDe)return;
const mk=(tag,txt,pai,cls)=>{const e=document.createElement(tag);if(txt!=null)e.textContent=txt;if(cls)e.className=cls;if(pai)pai.append(e);return e};
function noPerfil(){if(!perfil||perfil.hidden)return;const t=perfil.querySelector('h2,h3');const nome=t?t.textContent.trim():'';if(!nome)return;
 let box=perfil.querySelector('.atlas-fe-ligada');if(box&&box.dataset.nome===nome)return;if(box)box.remove();
 const lista=AtlasFe.estudosDe(nome);if(!lista.length)return;
 box=mk('div',null,null,'atlas-fe-ligada');box.dataset.nome=nome;mk('h4','✝️ Estudos de Fé sobre '+nome+' ('+lista.length+')',box);const l=mk('div',null,box,'afl-lista');
 lista.slice(0,8).forEach(s=>{const b=mk('button',s.titulo,l);b.type='button';mk('small',s.area,b);b.onclick=()=>AtlasFe.abrirEstudo(s.id)});
 if(lista.length>8){const b=mk('button','Ver os '+lista.length+' estudos',l);b.type='button';b.onclick=()=>AtlasFe.open(nome)}
 perfil.append(box)}
function noEstudo(){if(!leitor)return;const id=leitor.dataset.study;if(!id||leitor.querySelector('.atlas-fe-ligada'))return;
 const s=AtlasFe.estudo(id);if(!s)return;const gente=window.atlasP1People||[];
 const achados=[];s.personagens.forEach(tok=>{const p=gente.find(g=>AtlasFe.casaNome(tok,g.name));if(p&&!achados.includes(p.name))achados.push(p.name)});
 if(!achados.length)return;
 const box=mk('div',null,null,'atlas-fe-ligada');mk('h4','👤 Fichas dos personagens deste estudo',box);const l=mk('div',null,box,'afl-lista');
 achados.forEach(n=>{const b=mk('button',n,l);b.type='button';b.onclick=()=>{const d=document.getElementById('atlasFeDialog');if(d&&d.open)d.close();document.dispatchEvent(new CustomEvent('atlas:open-person',{detail:{name:n}}))}});
 const h=[...leitor.querySelectorAll('h3')][0];(h||leitor.firstChild)?(h||leitor.firstChild).after(box):leitor.append(box)}
let t1=0,t2=0;
if(perfil)new MutationObserver(()=>{clearTimeout(t1);t1=setTimeout(noPerfil,0)}).observe(perfil,{attributes:true,attributeFilter:['hidden'],childList:true});
if(leitor)new MutationObserver(()=>{clearTimeout(t2);t2=setTimeout(noEstudo,0)}).observe(leitor,{attributes:true,attributeFilter:['data-study'],childList:true});
noPerfil();
})();
</script>'''

assert h.count('</head>') == 1 and h.count('</body></html>') == 1
h = h.replace('</head>', CSS + '\n</head>', 1).replace('</body></html>', JS + '\n</body></html>', 1)
ARQ.write_text(h, encoding='utf-8')
print('Etapa 12 integrada.')
