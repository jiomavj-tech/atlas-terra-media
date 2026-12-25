"""Etapas 1, 2 e 4 do plano: abrir na hora, Início sem pulos, medidor de abertura.

Troca trechos exatos do index.html (cada um tem que aparecer uma vez só).
Rodar da raiz do repositório:  python tools/abertura/integrar.py
"""
from pathlib import Path

ARQ = Path('index.html')
h = ARQ.read_text(encoding='utf-8')
if 'id="atlas-inicio-css"' in h:
    print('Já integrado.')
    raise SystemExit(0)


def uma_vez(velho, novo):
    global h
    n = h.count(velho)
    assert n == 1, (n, velho[:120])
    h = h.replace(velho, novo, 1)


def recortar(inicio, fim):
    """Tira do arquivo o trecho de `inicio` até `fim` (inclusive) e devolve."""
    global h
    assert h.count(inicio) == 1, inicio[:80]
    a = h.find(inicio)
    b = h.find(fim, a) + len(fim)
    assert b > a
    trecho = h[a:b]
    h = h[:a] + h[b:]
    return trecho


# ---------- Etapa 1: registro do service worker (localhost só para os testes) ----------
uma_vez("<script>if('serviceWorker' in navigator&&location.protocol==='https:')",
        "<script>if('serviceWorker' in navigator&&(location.protocol==='https:'||location.hostname==='localhost'))")

# ---------- Etapa 2: o Início já nasce na ordem final ----------
# 2a) "Explore a Terra-média" sai de baixo da Teia e vai para cima dela
heroi = recortar('<div class="atlas-v50-hero">', '</div></div>')
assert heroi.count('data-atlas-open=') == 7, heroi.count('data-atlas-open=')

# 2b) Línguas e Fé entram na grade de atalhos desde o começo
GEN = '<button data-atlas-open="atlas-genealogia">🌳 Genealogias<span>Famílias e linhagens</span></button>'
assert heroi.count(GEN) == 1
heroi = heroi.replace(GEN, GEN +
    '\n<button type="button" id="atlasLinguasReserva" onclick="var b=document.getElementById(\'atlasLinguasInicio\')||document.getElementById(\'atlasLinguasOpen\');if(b)b.click()">📚 Línguas<span>Élfico, Tengwar e escritas</span></button>'
    '\n<button type="button" id="atlasFeAtalho" onclick="if(window.AtlasFe)AtlasFe.open(\'\')">✝️ Fé e Filosofia<span>Tolkien, teologia e cultura nerd</span></button>', 1)

# 2c) cartão da versão também já nasce no lugar (o script de atualização só liga o botão)
cartao = ('<div id="atlasAtualizar"><span>Você está na <b id="atlasVersaoNum" title="Toque 5 vezes para medir a abertura">versão</b>. '
          'Se algo parecer antigo, atualize.</span><button type="button">🔄 Forçar atualização</button>'
          '<div id="atlasMedidor" hidden></div></div>\n'
          "<script>(function(){var b=document.getElementById('atlasVersaoNum');if(b)b.textContent='versão '+window.ATLAS_VERSAO})()</script>\n")
uma_vez('<div id="atlasHomeGraph" aria-label="Teia completa da Terra-média em esfera">',
        heroi + '\n' + cartao + '<div id="atlasHomeGraph" aria-label="Teia completa da Terra-média em esfera">')

# 2d) o estilo do cartão vai para o cabeçalho (antes ficava a ~15 MB do início)
css_atualizar = recortar('<style id="atlas-atualizar-css">', '</style>')

CSS_INICIO = '''<style id="atlas-inicio-css">
/* Etapa 2: Início estável. Os atalhos de Línguas e Fé já nascem na grade;
   os botões que os scripts criam soltos no fim do Início ficam escondidos. */
#atlas-home>#atlasLinguasInicio,#atlas-home>#atlasFeInicio{display:none!important}
#atlasLinguasInicio~#atlasLinguasReserva{display:none!important}
#atlasMedidor{flex:1 1 100%;font-size:13px;line-height:1.5;color:#d8cba6;border-top:1px solid #4d5a43;padding-top:8px}
#atlasMedidor b{color:#f1e2bb}
#atlasVersaoNum{cursor:pointer}
/* a busca já nasce sem margem, como fica depois que o 🎙️ entra ao lado dela */
.atlas-v50-hero>#atlasV50HomeSearch{margin:0}
/* Letra mínima de 12 px nos textos de leitura (eram 10,5 a 11,5 px) */
#atlasUxBottom>button[data-grp]{font-size:12px!important}
.atlas-v51-journey-cards button small,.atlas-v66-provisional,.fam-card small,#m3RealmBox small.rb-src,#m3DiaBox small.rb-src{font-size:12px!important}
</style>'''
uma_vez('</head>', css_atualizar + '\n' + CSS_INICIO + '\n</head>')

# ---------- Etapas 1 e 4: script de atualização ----------
VELHO_CARTAO = ("if(home){const d=document.createElement('div');d.id='atlasAtualizar';\n"
 "  d.innerHTML='<span>Você está na <b>versão '+V+'</b>. Se algo parecer antigo, atualize.</span><button type=\"button\">🔄 Forçar atualização</button>';\n"
 "  d.querySelector('button').onclick=e=>forcar(e.currentTarget);\n"
 "  const g=home.querySelector('#atlasHomeGraph');g&&g.nextSibling?home.insertBefore(d,g.nextSibling):home.appendChild(d);\n"
 "  /* põe o cartão logo depois dos atalhos do Início */\n"
 "  const at=home.querySelector('[data-atlas-open=\"atlas-genealogia\"]');const card=at&&at.closest('div')&&at.closest('div').parentElement;if(card&&card.parentElement===home)card.after(d)}")
NOVO_CARTAO = ("if(home){let d=document.getElementById('atlasAtualizar');\n"
 " /* v12.54: o cartão já vem pronto no Início; só cria se faltar */\n"
 " if(!d){d=document.createElement('div');d.id='atlasAtualizar';\n"
 "  d.innerHTML='<span>Você está na <b id=\"atlasVersaoNum\">versão '+V+'</b>. Se algo parecer antigo, atualize.</span><button type=\"button\">🔄 Forçar atualização</button><div id=\"atlasMedidor\" hidden></div>';\n"
 "  const hero=home.querySelector('.atlas-v50-hero');hero?hero.after(d):home.appendChild(d)}\n"
 " d.querySelector('button').onclick=e=>forcar(e.currentTarget);\n"
 " medidor(d)}")
uma_vez(VELHO_CARTAO, NOVO_CARTAO)

VELHO_AVISO = (" if(!j||!j.versao||j.versao===V)return;\n"
 "  const b=document.createElement('div');b.id='atlasNovaVersao';b.setAttribute('role','status');\n"
 "  b.innerHTML='<span>Nova versão <b>'+j.versao+'</b> disponível (você está na '+V+').</span><button type=\"button\">Atualizar</button><button type=\"button\" class=\"x\" aria-label=\"Fechar\">✕</button>';\n"
 "  b.querySelector('button').onclick=e=>forcar(e.currentTarget);b.querySelector('.x').onclick=()=>b.remove();document.body.appendChild(b)}).catch(()=>{})},2500);")
NOVO_AVISO = (" if(!j||!j.versao||j.versao===V)return;\n"
 " /* v12.54: com a cópia guardada, a versão nova é baixada por trás pelo sw.js;\n"
 "  quando termina, um toque troca. Sem sw.js novo, ou se falhar, volta ao aviso antigo. */\n"
 " const sw=navigator.serviceWorker&&navigator.serviceWorker.controller;\n"
 " if(!sw){avisoNova(j.versao,false);return}\n"
 " let respondeu=false;const reserva=setTimeout(()=>{if(!respondeu)avisoNova(j.versao,false)},120000);\n"
 " navigator.serviceWorker.addEventListener('message',ev=>{const m=ev.data||{};\n"
 "  if(m.tipo==='versao-pronta'){respondeu=true;clearTimeout(reserva);avisoNova(j.versao,true)}\n"
 "  else if(m.tipo==='versao-falhou'){respondeu=true;clearTimeout(reserva);avisoNova(j.versao,false)}});\n"
 " sw.postMessage({tipo:'baixar-versao',versao:j.versao})}).catch(()=>{})},2500);\n"
 "function avisoNova(nova,pronta){const old=document.getElementById('atlasNovaVersao');if(old)old.remove();\n"
 " const b=document.createElement('div');b.id='atlasNovaVersao';b.setAttribute('role','status');\n"
 " b.innerHTML=pronta?'<span>Versão <b>'+nova+'</b> pronta (você está na '+V+').</span><button type=\"button\">Abrir agora</button><button type=\"button\" class=\"x\" aria-label=\"Fechar\">✕</button>'\n"
 "  :'<span>Nova versão <b>'+nova+'</b> disponível (você está na '+V+').</span><button type=\"button\">Atualizar</button><button type=\"button\" class=\"x\" aria-label=\"Fechar\">✕</button>';\n"
 " b.querySelector('button').onclick=e=>{if(pronta){e.currentTarget.disabled=true;location.reload()}else forcar(e.currentTarget)};\n"
 " b.querySelector('.x').onclick=()=>b.remove();document.body.appendChild(b)}\n"
 "/* Etapa 4: medidor de abertura. Toque 5 vezes no número da versão. */\n"
 "function medir(){const n=performance.getEntriesByType('navigation')[0]||{};const p=performance.getEntriesByType('paint').find(x=>x.name==='first-contentful-paint');\n"
 " return{em:Date.now(),tela:p?Math.round(p.startTime):null,pronto:n.domContentLoadedEventEnd?Math.round(n.domContentLoadedEventEnd):null,tudo:n.loadEventEnd?Math.round(n.loadEventEnd):null,\n"
 "  origem:CONTROLADA?'cópia guardada':'internet',v:V}}\n"
 "const CONTROLADA=!!(navigator.serviceWorker&&navigator.serviceWorker.controller);\n"
 "function guardarMedicao(){try{const l=JSON.parse(localStorage.getItem('atlasMedicoes')||'[]');l.unshift(medir());localStorage.setItem('atlasMedicoes',JSON.stringify(l.slice(0,8)))}catch(e){}}\n"
 "if(document.readyState==='complete')setTimeout(guardarMedicao,0);else window.addEventListener('load',()=>setTimeout(guardarMedicao,0));\n"
 "function medidor(d){const num=d.querySelector('#atlasVersaoNum'),caixa=d.querySelector('#atlasMedidor');if(!num||!caixa)return;let toques=0,t;\n"
 " const s=ms=>ms==null?'—':(ms/1000).toFixed(1).replace('.',',')+' s';\n"
 " num.addEventListener('click',()=>{toques++;clearTimeout(t);t=setTimeout(()=>toques=0,1500);if(toques<5)return;toques=0;\n"
 "  let l=[];try{l=JSON.parse(localStorage.getItem('atlasMedicoes')||'[]')}catch(e){}\n"
 "  if(!l.length)l=[medir()];\n"
 "  caixa.innerHTML='<b>Medidor de abertura</b> (últimas '+l.length+')<br>'+l.map(m=>{const dt=new Date(m.em);return dt.toLocaleDateString('pt-BR',{day:'2-digit',month:'2-digit'})+' '+dt.toLocaleTimeString('pt-BR',{hour:'2-digit',minute:'2-digit'})+\n"
 "   ' · primeira tela '+s(m.tela)+' · pronto '+s(m.pronto)+' · tudo '+s(m.tudo)+' · '+m.origem+' · v'+m.v}).join('<br>');\n"
 "  caixa.hidden=!caixa.hidden})}")
uma_vez(VELHO_AVISO, NOVO_AVISO)
uma_vez("if(location.protocol==='https:'&&navigator.onLine)setTimeout(()=>{fetch('versao.json",
        "if((location.protocol==='https:'||location.hostname==='localhost')&&navigator.onLine)setTimeout(()=>{fetch('versao.json")

ARQ.write_text(h, encoding='utf-8')
print('Etapas 1, 2 e 4 integradas.')
