"""Etapa 6 do plano: busca única no Início (personagens, lugares, Teia, palavras élficas, Fé).

Rodar da raiz:  python tools/busca/integrar.py
"""
from pathlib import Path

ARQ = Path('index.html')
h = ARQ.read_text(encoding='utf-8')
if 'id="atlas-busca-script"' in h:
    print('Já integrado.')
    raise SystemExit(0)

CSS = '''<style id="atlas-busca-css">
#atlasBusca{margin:10px 0 4px;display:grid;gap:10px}
#atlasBusca[hidden]{display:none!important}
#atlasBusca h3{margin:4px 0 0;font-size:14px;color:#e8c783;font-family:system-ui,sans-serif;letter-spacing:.02em}
#atlasBusca .ab-lista{display:grid;gap:6px}
#atlasBusca button{display:block;width:100%;text-align:left;min-height:44px;padding:9px 12px;border-radius:10px;border:1px solid #6f6545;background:#15322a;color:#f1e2bb;font-size:15px}
#atlasBusca button small{display:block;color:#b9cbb9;font-size:12.5px;margin-top:2px}
#atlasBusca .ab-palavra{padding:8px 12px;border:1px solid #4d5a43;border-radius:10px;background:#112821;font-size:14px;color:#d8cba6}
#atlasBusca .ab-palavra b{color:#f6dfa0;font-size:15px}
#atlasBusca .ab-nada{color:#c8d3c8;font-size:14px;margin:0}
</style>'''

JS = r'''<script id="atlas-busca-script">
(()=>{'use strict';
/* v12.56: a busca do Início procura em tudo e mostra o resultado ali mesmo, separado por tipo */
const inp=document.getElementById('atlasV50HomeSearch');if(!inp)return;
const norm=t=>String(t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const box=document.createElement('div');box.id='atlasBusca';box.hidden=true;box.setAttribute('aria-live','polite');
const ancora=inp.closest('.atlas-v84-search-row')||inp;ancora.after(box);
const sel=document.getElementById('atlasUxSelect');
function ir(id){if(sel&&document.body.dataset.view!==id){sel.value=id;sel.dispatchEvent(new Event('change'))}}
let LEX=null;function lexico(){if(!LEX){try{LEX=JSON.parse(document.getElementById('atlas-lexico-dados').textContent)}catch(e){LEX=[]}}return LEX}
const LINGUA={q:'Quenya',s:'Sindarin',t:'Telerin',van:'Vanyarin',nan:'Nandorin',norths:'Sindarin do Norte',kh:'Khuzdul',bs:'Língua Negra',ad:'Adûnaico',wes:'Westron',roh:'Rohírico',ent:'Entês',val:'Valarin',ed:'Falas dos Edain',dun:'Terrapardense',wos:'Língua dos Drúedain',eas:'Orientais',tal:'Taliska'};
function lugares(){return[...document.querySelectorAll('#atlasMap3D .m3-pin .m3-in[aria-label]')].map(e=>({nome:e.getAttribute('aria-label'),el:e}))}
function teia(){try{return window.atlasGraphData().N.filter(n=>!['Personagem','Lugar'].includes(n.category))}catch(e){return[]}}
function item(lista,titulo,sub,acao){const b=document.createElement('button');b.type='button';b.textContent=titulo;if(sub){const s=document.createElement('small');s.textContent=sub;b.append(s)}b.onclick=()=>{box.hidden=true;acao()};lista.append(b);return b}
function grupo(t){const h=document.createElement('h3');h.textContent=t;const l=document.createElement('div');l.className='ab-lista';box.append(h,l);return l}
function buscar(){const q=norm(inp.value.trim());box.replaceChildren();if(q.length<2){box.hidden=true;return}
 const tem=t=>norm(t).includes(q);let total=0;
 const pessoas=(window.atlasP1People||[]).filter(p=>tem(p.name)||tem(p.people)||tem(p.origin));
 if(pessoas.length){const l=grupo('👤 Personagens ('+pessoas.length+')');pessoas.slice(0,5).forEach(p=>item(l,p.name,[p.people,p.origin].filter(Boolean).join(' · '),()=>document.dispatchEvent(new CustomEvent('atlas:open-person',{detail:{name:p.name}}))));
  if(pessoas.length>5)item(l,'Ver os '+pessoas.length+' na galeria','Personagens com “'+inp.value.trim()+'”',()=>{const s=document.getElementById('atlasV50Search');if(s){s.value=inp.value;ir('atlas-portraits');s.dispatchEvent(new Event('input'))}});total+=pessoas.length}
 const ls=lugares().filter(x=>tem(x.nome));
 if(ls.length){const l=grupo('🗺️ Lugares no mapa ('+ls.length+')');ls.slice(0,5).forEach(x=>item(l,x.nome,'Abrir no mapa',()=>{ir('mapas-originais');setTimeout(()=>x.el.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true})),450)}));total+=ls.length}
 const ns=teia().filter(n=>tem(n.name));
 if(ns.length){const l=grupo('🕸️ Obras, eras e objetos ('+ns.length+')');ns.slice(0,5).forEach(n=>item(l,n.name,[n.category,n.era].filter(Boolean).join(' · '),()=>{ir('grafo');setTimeout(()=>{try{window.atlasGraphSelect(n.id)}catch(e){}},350)}));total+=ns.length}
 const ws=lexico().filter(r=>norm(r[1]).includes(q)||(q.length>=3&&norm(r[2]).split(/[^a-z0-9]+/).includes(q))).sort((a,b)=>b[4]-a[4]);
 if(ws.length){const l=grupo('📚 Palavras élficas e outras línguas ('+ws.length+')');ws.slice(0,4).forEach(r=>{const d=document.createElement('div');d.className='ab-palavra';const b=document.createElement('b');b.textContent=r[1];d.append(b,' — '+r[2]+' ('+(LINGUA[r[0]]||r[0])+')');l.append(d)});
  item(l,'Abrir as Línguas','Léxico, Tengwar e escritas',()=>{const b=document.getElementById('atlasLinguasInicio')||document.getElementById('atlasLinguasOpen');if(b)b.click()});total+=ws.length}
 if(window.AtlasFe){const l=grupo('✝️ Fé e Filosofia');item(l,'Procurar “'+inp.value.trim()+'” nos estudos','Tolkien, teologia e cultura nerd',()=>AtlasFe.open(inp.value.trim()))}
 if(!total){const p=document.createElement('p');p.className='ab-nada';p.textContent='Nada encontrado em personagens, lugares, obras ou palavras.';box.prepend(p)}
 box.hidden=false}
let t=0;
/* fica na frente do código antigo, que pulava para a galeria na primeira letra */
inp.addEventListener('input',e=>{e.stopImmediatePropagation();clearTimeout(t);t=setTimeout(buscar,120)},true);
inp.addEventListener('keydown',e=>{if(e.key==='Enter'){const b=box.querySelector('button');if(b){e.preventDefault();b.click()}}else if(e.key==='Escape'){box.hidden=true}});
window.AtlasBusca={buscar};
})();
</script>'''

OLD_PH = 'placeholder="Buscar personagem, povo ou lugar…" aria-label="Buscar personagens"'
assert h.count(OLD_PH) == 1
h = h.replace(OLD_PH, 'placeholder="Buscar personagem, lugar, obra ou palavra élfica…" aria-label="Buscar no Atlas"', 1)
assert h.count('</head>') == 1 and h.count('</body></html>') == 1
h = h.replace('</head>', CSS + '\n</head>', 1).replace('</body></html>', JS + '\n</body></html>', 1)
ARQ.write_text(h, encoding='utf-8')
print('Etapa 6 integrada.')
