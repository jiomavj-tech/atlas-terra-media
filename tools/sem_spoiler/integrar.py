"""Etapa 8 do plano: modo "até onde já li", sem spoiler. Primeira versão: O Hobbit.

Para cada personagem de O Hobbit no Atlas: o capítulo em que aparece (ou é citado)
pela primeira vez e o capítulo do último acontecimento que a ficha conta.
99 = algo que só se sabe por O Senhor dos Anéis ou pelos apêndices.
Só números de capítulo: nenhum texto do livro entra no repositório.
Rodar da raiz:  python tools/sem_spoiler/integrar.py
"""
import json
from pathlib import Path

# nome no Atlas: (aparece no cap., a ficha conta até o cap., observação)
HOBBIT = {
    'Gandalf': (1, 0, ''),
    'Bilbo Bolseiro': (1, 5, 'acha o Anel no cap. 5'),
    'Gollum (Sméagol)': (5, 99, 'a ficha conta O Senhor dos Anéis'),
    'Bandobras Tûk': (1, 0, 'citado no cap. 1'),
    'Bard, o Arqueiro': (14, 19, 'aparece e mata Smaug no cap. 14; rei de Valle no fim'),
    'Beorn': (7, 18, 'batalha contada no cap. 18'),
    'Thranduil': (8, 17, 'prende os anões no cap. 8; batalha no cap. 17'),
    'Dáin II Pé-de-Ferro': (15, 99, 'a notícia de Dáin chega no cap. 15 [provável]; a morte está em O Senhor dos Anéis'),
    'Thorin Escudo de Carvalho': (1, 18, 'Pedra Arken, reconciliação e morte até o cap. 18'),
    'Balin': (1, 99, 'Moria, em O Senhor dos Anéis'),
    'Dwalin': (1, 0, ''),
    'Fíli': (1, 18, 'morte contada no cap. 18'),
    'Kíli': (1, 18, 'morte contada no cap. 18'),
    'Óin': (1, 99, 'Moria, em O Senhor dos Anéis'),
    'Glóin': (1, 99, 'Gimli e o Conselho de Elrond, em O Senhor dos Anéis'),
    'Bifur': (1, 0, ''), 'Bofur': (1, 0, ''), 'Nori': (1, 0, ''), 'Dori': (1, 0, ''),
    'Bombur': (1, 8, 'rio encantado no cap. 8'),
    'Ori': (1, 99, 'Moria, em O Senhor dos Anéis'),
    'Thrór': (1, 0, 'mapa e morte já contados no cap. 1'),
    'Thráin II': (1, 99, 'o Anel dos anões está nos apêndices'),
    'Dís': (99, 99, 'só nos apêndices'),
    'Smaug': (1, 14, 'citado no cap. 1; morre no cap. 14'),
    'Azog': (1, 99, 'citado no cap. 1; a morte está nos apêndices'),
    'Bolg': (17, 18, 'aparece na batalha; morte contada no cap. 18'),
}
# títulos conferidos na Martins Fontes (tools/livros/REFERENCIA_MARTINS_FONTES.md); os outros ficam só com o número
CAPS = {1: 'Uma festa inesperada', 2: 'Carneiro assado', 3: 'Um breve descanso', 4: 'Montanha acima, montanha adentro',
        5: 'Adivinhas no escuro', 10: 'Uma acolhida calorosa', 12: 'Informação de dentro', 13: 'Fora de casa',
        16: 'Um ladrão na noite', 17: 'Explode a tempestade', 18: 'A viagem de volta'}

ARQ = Path('index.html')
h = ARQ.read_text(encoding='utf-8')
if 'id="atlas-sem-spoiler-script"' in h:
    print('Já integrado.')
    raise SystemExit(0)

dados = {n: [a, s] for n, (a, s, _) in HOBBIT.items()}

CSS = '''<style id="atlas-sem-spoiler-css">
#atlasLeituraBox{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0 10px;padding:10px 12px;border:1px solid #6d6346;border-radius:12px;background:#13261f;color:#d8cba6;font-size:14px}
#atlasLeituraBox select{flex:1 1 220px;min-height:44px;padding:8px;border-radius:10px;border:1px solid #8c784b;background:#18372e;color:#f1e2bb;font-size:15px}
#atlasLeituraAviso{flex:1 1 100%;margin:0;font-size:13px;color:#c8d3c8}
.atlas-v50-card.atlas-spoiler{display:none!important}
.atlas-spoiler-veu{margin:10px 0;padding:12px;border:1px dashed #d4b16a;border-radius:10px;background:#1d3a30;color:#f6e7bd;font-size:14px}
.atlas-spoiler-veu button{margin-top:8px;min-height:40px;padding:6px 12px;border-radius:10px;border:1px solid #d4b16a;background:#18372e;color:#f6e7bd}
</style>'''

JS = r'''<script id="atlas-sem-spoiler-script">
(()=>{'use strict';
/* v12.60: modo "até onde já li" (O Hobbit). Esconde personagens que ainda não apareceram e
   cobre o resumo da ficha quando ele conta coisas de capítulos que a pessoa ainda não leu. */
const D=__DADOS__,CAPS=__CAPS__;
const galeria=document.getElementById('atlasV50Gallery'),perfil=document.getElementById('atlasV50Profile'),busca=document.getElementById('atlasV50Search');
if(!galeria||!perfil)return;
const ler=()=>{try{return JSON.parse(localStorage.getItem('atlasLeitura')||'null')}catch(e){return null}};
let L=ler();
function cap(){return L&&L.livro==='hobbit'?L.cap:null}
function naoApareceu(n){const c=cap(),d=D[n];return c!=null&&d&&d[0]>c}
function contaDemais(n){const c=cap(),d=D[n];return c!=null&&d&&d[1]>c}
window.AtlasLeitura={naoApareceu,contaDemais,cap};
/* seletor no alto de Pessoas */
const box=document.createElement('div');box.id='atlasLeituraBox';
const lab=document.createElement('label');lab.textContent='📖 Até onde já li:';lab.htmlFor='atlasLeitura';
const s=document.createElement('select');s.id='atlasLeitura';
const op=(v,t)=>{const o=document.createElement('option');o.value=v;o.textContent=t;s.append(o)};
op('','Sem filtro (mostra tudo)');for(let i=1;i<=19;i++)op('hobbit:'+i,'O Hobbit — cap. '+i+(CAPS[i]?': '+CAPS[i]:''));op('hobbit:98','Terminei O Hobbit (esconde só O Senhor dos Anéis)');
s.value=L?('hobbit:'+L.cap):'';
const aviso=document.createElement('p');aviso.id='atlasLeituraAviso';
box.append(lab,s,aviso);(busca||galeria).before(box);
s.onchange=()=>{const v=s.value;L=v?{livro:'hobbit',cap:Number(v.split(':')[1])}:null;try{localStorage.setItem('atlasLeitura',JSON.stringify(L))}catch(e){};aplicar()};
function nomeCard(c){const i=c.querySelector('img');return i?String(i.alt||'').replace(/^Ilustração artística de /,''):''}
function aplicar(){let esc=0;galeria.querySelectorAll('.atlas-v50-card').forEach(c=>{const x=naoApareceu(nomeCard(c));c.classList.toggle('atlas-spoiler',x);if(x)esc++});
 aviso.textContent=cap()==null?'Escolha o capítulo para esconder o que ainda não aconteceu na sua leitura.':esc?esc+' personagem(ns) de O Hobbit ainda não apareceram até aqui e estão escondidos.':'Nada escondido nesta lista até este capítulo.';
 noPerfil()}
function noPerfil(){if(perfil.hidden)return;const t=perfil.querySelector('h2');const n=t?t.textContent.trim():'';const old=perfil.querySelector('.atlas-spoiler-veu');
 const intro=t&&t.nextElementSibling&&t.nextElementSibling.tagName==='P'?t.nextElementSibling:null;
 if(!naoApareceu(n)&&!contaDemais(n)){if(old)old.remove();if(intro)intro.hidden=false;return}
 if(old)return;const v=document.createElement('div');v.className='atlas-spoiler-veu';
 v.textContent=naoApareceu(n)?'🙈 '+n+' ainda não apareceu no capítulo em que você está em O Hobbit.':'🙈 O resumo desta ficha conta coisas de mais adiante na sua leitura.';
 const b=document.createElement('button');b.type='button';b.textContent='Mostrar mesmo assim';b.onclick=()=>{if(intro)intro.hidden=false;v.remove()};v.append(document.createElement('br'),b);
 if(intro){intro.hidden=true;intro.before(v)}else if(t)t.after(v)}
let a=0,b2=0;
new MutationObserver(()=>{clearTimeout(a);a=setTimeout(aplicar,0)}).observe(galeria,{childList:true});
new MutationObserver(()=>{clearTimeout(b2);b2=setTimeout(noPerfil,0)}).observe(perfil,{attributes:true,attributeFilter:['hidden'],childList:true});
aplicar();
})();
</script>'''.replace('__DADOS__', json.dumps(dados, ensure_ascii=False)).replace('__CAPS__', json.dumps(CAPS, ensure_ascii=False))

assert h.count('</head>') == 1 and h.count('</body></html>') == 1
h = h.replace('</head>', CSS + '\n</head>', 1).replace('</body></html>', JS + '\n</body></html>', 1)
# a busca do Início também respeita o modo sem spoiler
OLD_B = 'const pessoas=(window.atlasP1People||[]).filter(p=>tem(p.name)||tem(p.people)||tem(p.origin));'
if h.count(OLD_B) == 1:
    h = h.replace(OLD_B, 'const pessoas=(window.atlasP1People||[]).filter(p=>tem(p.name)||tem(p.people)||tem(p.origin)).filter(p=>!(window.AtlasLeitura&&AtlasLeitura.naoApareceu(p.name)));', 1)
ARQ.write_text(h, encoding='utf-8')
print('Etapa 8 integrada.')
