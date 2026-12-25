"""Etapa 10 do plano: Teia do Início com todos os personagens e filtro por obra.

Rodar da raiz:  python tools/teia/integrar.py
"""
from pathlib import Path

ARQ = Path('index.html')
h = ARQ.read_text(encoding='utf-8')
if 'class="ahg-filtros"' in h:
    print('Já integrado.')
    raise SystemExit(0)


def uma_vez(velho, novo):
    global h
    assert h.count(velho) == 1, (h.count(velho), velho[:100])
    h = h.replace(velho, novo, 1)


# 1) filtros já no HTML (não empurram nada quando o script carrega)
uma_vez('<div class="ahg-top"><h2>🕸️ Teia da Terra-média</h2><small id="ahgCount"></small></div>',
        '<div class="ahg-top"><h2>🕸️ Teia da Terra-média</h2><small id="ahgCount"></small></div>\n'
        '<div class="ahg-filtros" role="group" aria-label="Mostrar na Teia"><button type="button" data-f="" aria-pressed="true">Tudo</button>'
        '<button type="button" data-f="hobbit" aria-pressed="false">O Hobbit</button><button type="button" data-f="sda" aria-pressed="false">O Senhor dos Anéis</button>'
        '<button type="button" data-f="silm" aria-pressed="false">O Silmarillion</button><button type="button" data-f="jogos" aria-pressed="false">Jogos e séries</button></div>')

CSS = '''<style id="atlas-teia-filtros-css">
#atlasHomeGraph .ahg-filtros{display:flex;gap:6px;overflow-x:auto;padding:8px 12px 0;scrollbar-width:none}
#atlasHomeGraph .ahg-filtros::-webkit-scrollbar{display:none}
#atlasHomeGraph .ahg-filtros button{flex:0 0 auto;min-height:40px;padding:6px 12px;border-radius:20px;border:1px solid #8c784b;background:#18372e;color:#f1e2bb;font-size:13.5px;white-space:nowrap}
#atlasHomeGraph .ahg-filtros button[aria-pressed="true"]{background:#d4b16a;color:#102b25;font-weight:700}
</style>'''
uma_vez('</head>', CSS + '\n</head>')

# 2) a esfera completa os personagens que faltam, ligados pelas conexões já auditadas
COMPLETAR = r'''/* v12.59: põe na esfera os personagens que faltavam, perto dos seus conhecidos, e liga pelas conexões auditadas */
function completar(){const gente=window.atlasP1People||[];if(!gente.length)return;
 const nm=t=>String(t||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim();
 const porNome={};P.forEach((p,i)=>porNome[nm(p.n.name)]=i);
 const porChave={};gente.forEach(g=>porChave[g.key]=g);
 gente.forEach(g=>{const i=porNome[nm(g.name)];if(i!=null){if(!P[i].n.source)P[i].n.source=g.source;return}
  const n={id:'pessoa:'+g.key,name:g.name,category:'Personagem',era:'',description:g.description||'',source:g.source||''};
  P.push({n,v:[0,0,1],deg:0,novo:g});porNome[nm(g.name)]=P.length-1});
 const ja=new Set(data.edges.map(([a,b])=>a<b?a+'-'+b:b+'-'+a));
 gente.forEach(g=>{const a=porNome[nm(g.name)];(g.resolved_connection_keys||[]).forEach(k=>{const o=porChave[k];if(!o)return;const b=porNome[nm(o.name)];if(b==null||a===b)return;const id=a<b?a+'-'+b:b+'-'+a;if(ja.has(id))return;ja.add(id);data.edges.push([a,b,{a:P[a].n.id,b:P[b].n.id,label:'conexão'}])})});
 /* posição: média dos vizinhos já posicionados, com um afastamento fixo; sem vizinhos, espiral */
 const viz=i=>data.edges.filter(([a,b])=>a===i||b===i).map(([a,b])=>a===i?b:a);
 P.forEach((p,i)=>{if(!p.novo)return;const vs=viz(i).filter(j=>!P[j].novo);let v=[0,0,0];vs.forEach(j=>{v[0]+=P[j].v[0];v[1]+=P[j].v[1];v[2]+=P[j].v[2]});
  const a=i*2.39996;if(vs.length){v=[v[0]+Math.cos(a)*0.18*vs.length,v[1]+Math.sin(a)*0.18*vs.length,v[2]]}else{const z=1-2*((i%97)+0.5)/97,r=Math.sqrt(1-z*z);v=[Math.cos(a)*r,z,Math.sin(a)*r]}
  const L=Math.hypot(v[0],v[1],v[2])||1;p.v=[v[0]/L,v[1]/L,v[2]/L]});
 P.forEach(p=>p.deg=0);nb={};data.edges.forEach(([a,b,e])=>{P[a].deg++;P[b].deg++;(nb[a]=nb[a]||[]).push([b,e]);(nb[b]=nb[b]||[]).push([a,e])})}
/* filtro por obra: o que fica de fora aparece apagado, sem nome */
let FILTRO=null;
const FILTROS={hobbit:/hobbit/,sda:/senhor dos aneis|lord of the rings$|sociedade do anel|duas torres|retorno do rei/,silm:/silmarillion|contos inacabados|filhos de hurin|beren|gondolin|primeira era/,jogos:/shadow of|battle for|war in the north|third age|rings of power|lego|gollum|jogo|filme|serie/};
function casa(n,re){const t=(n.source+' '+n.name+' '+n.category+' '+n.era).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();return re.test(t)||n.category==='Universo'}
function fora(i){return !!FILTRO&&!casa(P[i].n,FILTRO)}
document.querySelectorAll('#atlasHomeGraph .ahg-filtros button').forEach(b=>b.addEventListener('click',()=>{FILTRO=FILTROS[b.dataset.f]||null;document.querySelectorAll('#atlasHomeGraph .ahg-filtros button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));sel=null;card.hidden=true;need=true;kick()}));
function load(){'''
# as trocas abaixo valem só dentro do script da esfera do Início
_ini = h.find("const cv=document.getElementById('ahgCanvas')")
_a = h.rfind('<script>', 0, _ini); _b = h.find('</script>', _ini)
esfera = h[_a:_b]


def na_esfera(velho, novo):
    global esfera
    assert esfera.count(velho) == 1, (esfera.count(velho), velho[:100])
    esfera = esfera.replace(velho, novo, 1)


na_esfera('function load(){\n  if(typeof window.atlasGraphData', COMPLETAR + '\n  if(typeof window.atlasGraphData')
na_esfera("count.textContent=P.length+' elementos • '+data.edges.length+' relações';\n  return true;",
        "completar();count.textContent=P.length+' elementos • '+data.edges.length+' relações';\n  return true;")
na_esfera("for(const [a,b] of data.edges){const A=proj[a],B=proj[b];", "for(const [a,b] of data.edges){if(fora(a)||fora(b))continue;const A=proj[a],B=proj[b];")
na_esfera("const dim=hl&&!hl.has(q.i);\n    ctx.globalAlpha=dim?0.25:", "const dim=hl&&!hl.has(q.i);\n    ctx.globalAlpha=fora(q.i)?0.07:dim?0.25:")
na_esfera("if(!show)continue;\n    const t=p.n.name.length>22", "if(!show||fora(q.i))continue;\n    const t=p.n.name.length>22")

na_esfera("for(const q of proj){if(q.z<-0.15)continue;", "for(const q of proj){if(q.z<-0.15||fora(q.i))continue;")
na_esfera("card.append(h,p,box,open);card.hidden=false}",
          "const fic=document.createElement('button');fic.type='button';fic.textContent='👤 Abrir a ficha';fic.onclick=()=>document.dispatchEvent(new CustomEvent('atlas:open-person',{detail:{name:n.name}}));\n"
          "  const temFicha=n.category==='Personagem'&&(window.atlasP1People||[]).some(g=>g.name===n.name);\n"
          "  card.append(h,p,box);if(temFicha)card.append(fic);if(!String(n.id).startsWith('pessoa:'))card.append(open);card.hidden=false}")
na_esfera('window.AtlasEsfera={choose:i=>choose(i,true),find:name=>P.findIndex(p=>p.n.name===name)', "window.AtlasEsfera={choose:i=>choose(i,true),find:name=>{let i=P.findIndex(p=>p.n.name===name);if(i<0){const t=x=>String(x||'').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().trim();i=P.findIndex(p=>t(p.n.name)===t(name))}return i}")  # busca por nome sem ligar para acento
h = h[:_a] + esfera + h[_b:]
ARQ.write_text(h, encoding='utf-8')
print('Etapa 10 integrada.')
