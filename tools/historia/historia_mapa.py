"""Linha do tempo (aba História): os botões "Explorar ... no mapa" passam a abrir o mapa no lugar certo.
Antes eles só escreviam o nome numa busca antiga e nada acontecia. Agora: Primeira Era → Beleriand em 3D (rota ou lugar),
Antes das Eras, Anos das Árvores e Númenor → globo de Arda, Segunda a Quarta Era → mapa da Terra-média, no ponto do lugar.
Roda de novo sem duplicar. Uso: python3 tools/historia/historia_mapa.py"""
import os
IDX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'index.html')
s = open(IDX, encoding='utf-8').read()
JS = r"""<script id="atlas-historia-mapa">(()=>{'use strict';
/* destino de cada acontecimento: [tipo, alvo, extra] — b: Beleriand (r = rota, c = lugar), g: globo de Arda, m: mapa da Terra-média */
const ALVO={'A Música dos Ainur':['g',''],'Criação e formação de Arda':['g','Valinor'],'Despertar dos elfos':['g','Cuiviénen'],'As Silmarils':['g','Tirion'],
 'Fuga dos Noldor':['b','r','noldor'],'Beren e Lúthien':['b','r','beren'],'Queda de Gondolin':['b','r','tuor',5],'Guerra da Ira':['b','c','Angband'],
 'Fundação de Númenor':['g','Númenor'],'Queda de Númenor':['g','Meneltarma'],'Forja dos Anéis de Poder':['m','Azevim'],'Derrota de Sauron na Última Aliança':['m','Dagorlad'],
 'Desastre dos Campos de Lis':['m','Campos de Lis'],'A aventura de Bilbo':['m','Erebor'],'A Sociedade do Anel parte de Valfenda':['m','Valfenda'],
 'Batalha dos Campos do Pelennor':['m','Batalha do Pelennor'],'Destruição do Um Anel':['m','Montanha da Perdição'],'Partida dos Portadores dos Anéis':['m','Portos Cinzentos'],
 'Reinado de Elessar':['m','Minas Tirith'],'Morte de Aragorn':['m','Rath Dínen']};
const POR_ERA={'Primeira Era':['b','c','Thangorodrim'],'Antes das Eras':['g',''],'Anos das Árvores':['g','Valinor']};
const espera=(ok,ms=20000)=>new Promise(res=>{const t0=performance.now();const f=()=>{if(ok())res(true);else if(performance.now()-t0>ms)res(false);else setTimeout(f,200)};f()});
function abreMapa(){const sel=document.getElementById('atlasUxSelect');if(sel&&document.body.dataset.view!=='mapas-originais'){sel.value='mapas-originais';sel.dispatchEvent(new Event('change',{bubbles:true}))}
  const st=document.getElementById('m3Stage');if(st)setTimeout(()=>st.scrollIntoView({behavior:'smooth',block:'center'}),150)}
async function vai(a){
  if(a[0]==='b'){const B=window.AtlasBeleriand;if(!B)return false;B.open();if(!await espera(()=>B.ok,30000))return true;
    if(a[1]==='r'){B.rota(a[2]);if(a[3]!=null)setTimeout(()=>B.passo(a[3]),300)}else{const p=B.P[a[2]];if(p)B.fly({x:p[0],y:p[1]+12,z:B.zFit()*3,t:46},1000);B.card(a[2])}return true}
  abreMapa();
  if(a[0]==='g'){await espera(()=>window.AtlasArdaGo);const G=window.AtlasArdaGo;if(G&&!G.isGlobe()){await espera(()=>window.AtlasMapa3D&&window.AtlasRelevo&&window.AtlasRelevo.ok,15000);G.fromME()}
    if(!a[1])return true;await espera(()=>window.AtlasArdaGo&&window.AtlasArdaGo.isGlobe(),8000);setTimeout(()=>{const pin=[...document.querySelectorAll('#arPins .ar-pin')].find(e=>e.firstChild&&e.firstChild.textContent===a[1]);if(pin)pin.click()},700);return true}
  if(a[0]==='m'){const G=window.AtlasArdaGo;if(G&&G.isGlobe())G.toME();await espera(()=>window.AtlasRelevo&&window.AtlasRelevo.ok,15000);
    const pin=[...document.querySelectorAll('#m3Stage .m3-pin')].find(e=>(e.textContent||'').trim()===a[1]);const b=pin&&pin.querySelector('.m3-in');if(b){setTimeout(()=>b.click(),400);return true}return true}
  return false}
document.addEventListener('click',e=>{const bt=e.target.closest('#timeItems .time-item button');if(!bt)return;const art=bt.closest('.time-item');const tit=art&&art.querySelector('h3')?art.querySelector('h3').textContent:'';
  const era=art&&art.querySelector('.time-pill')?art.querySelector('.time-pill').textContent.split(' • ')[0]:'';const a=ALVO[tit]||POR_ERA[era];if(!a)return;
  e.preventDefault();e.stopPropagation();vai(a)},true);
})();</script>
"""
if '<script id="atlas-historia-mapa">' in s:
    a = s.index('<script id="atlas-historia-mapa">'); b = s.index('</script>', a)+len('</script>\n'); s = s[:a]+JS+s[b:]
else:
    k = s.index('<script id="atlas-dias-dados">'); s = s[:k]+JS+s[k:]
open(IDX, 'w', encoding='utf-8').write(s)
print('botões da linha do tempo ligados ao mapa')
