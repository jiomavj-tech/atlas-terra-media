"""Catálogo de pesquisa brasileira, sem copiar textos dos artigos e dissertações."""
from pathlib import Path
from collections import defaultdict
from html import escape
import json,re
from teologia_integrar import getconst,setconst
HERE=Path(__file__).resolve().parent;P=HERE.parents[1]/'index.html'
D=json.loads((HERE/'pesquisas_brasileiras.json').read_text())
s=P.read_text(encoding='utf-8')
a=s.index('<script id="atlas-fe-script">');b=s.index('</script>',a);f=s[a:b]
rows={r[0]:r for r in getconst(f,'DATA')[0]}
S=getconst(f,'SOURCES')[0];X=getconst(f,'EXTRA_SOURCES')[0]
assert len(D)==11 and len({r['id'] for r in D})==11
for d in D:
    assert set(d['ids'])<=rows.keys() and d['url'].startswith('https://') and d['percurso'] and d['criterio']
    key='pesquisa-'+d['id']
    S[key]=[d['autor']+' — '+d['titulo']+' ('+d['tipo']+'; leitura interpretativa em português)',d['url']]
    for study in d['ids']:
        refs=X.setdefault(study,[])
        if key not in refs:refs.append(key)
f=setconst(f,'SOURCES',S);f=setconst(f,'EXTRA_SOURCES',X);s=s[:a]+f+s[b:]
groups=defaultdict(list)
for d in D:groups[d['grupo']].append(d)
esc=lambda x:escape(str(x),quote=True)
start='<!-- ATLAS-PESQUISAS-BR-INICIO -->';end='<!-- ATLAS-PESQUISAS-BR-FIM -->'
parts=[start,'''<style id="atlas-pesquisas-br-css">
#atlasPesquisasBR{margin:14px 0;padding:9px 12px;border:1px solid #596f58;border-radius:9px;overflow-wrap:anywhere;min-width:0}
#atlasPesquisasBR summary{color:#e9c77d;font-weight:700;cursor:pointer;padding:9px 0}
#atlasPesquisasBR input{box-sizing:border-box;width:100%;max-width:100%;min-height:44px;font-size:16px}
#atlasPesquisasBR .apbr-card{border:1px solid #596f58;border-radius:8px;padding:10px;margin:9px 0;background:#182c26}
#atlasPesquisasBR .apbr-card h4{color:#efd18e;margin:0 0 6px;font-size:1.05em}
#atlasPesquisasBR .apbr-card small{line-height:1.4}
#atlasPesquisasBR [hidden]{display:none!important}
#atlasPesquisasBR a,#atlasPesquisasBR button{display:inline-block;max-width:100%;overflow-wrap:anywhere;min-height:40px;padding:7px 9px;margin:4px 3px 4px 0}
#atlasPesquisasBR summary:focus-visible,#atlasPesquisasBR button:focus-visible{outline:3px solid #efd18e;outline-offset:2px}
</style>
<details id="atlasPesquisasBR"><summary>🎓 Pesquisas acadêmicas brasileiras · 11 referências</summary>
<p>Artigos e dissertações em português sobre Tolkien, a fé cristã, filosofia e literatura. São pesquisas de terceiros, não documentos da Igreja. As fichas orientam a leitura e os links levam aos textos disponibilizados pelas instituições; nenhum PDF foi republicado.</p>
<p class="af-warning">Podem conter spoilers. Abra após a leitura da obra. Compare a sustentação das hipóteses com os textos de Tolkien e com fontes doutrinárias, sem confundir o alcance das duas.</p>
<label for="apbrBusca">Buscar por título, autor, instituição ou tema</label><input id="apbrBusca" type="search" placeholder="Ex.: Galadriel, virtudes, UFJF">
<p id="apbrContagem" role="status" aria-live="polite">11 pesquisas</p>''']
for group,items in groups.items():
    parts.append(f'<details class="apbr-grupo"><summary>{esc(group)} · {len(items)}</summary>')
    for d in items:
        buttons=''.join(f'<button type="button" data-apbr-estudo="{esc(id)}">{esc(rows[id][2])}</button>' for id in d['ids'])
        parts.append(f'<article class="apbr-card" data-apbr-id="{esc(d["id"])}"><h4>{esc(d["titulo"])}</h4><small>{esc(d["autor"])} · {esc(d["ano"])} · {esc(d["tipo"])} · {esc(d["instituicao"])}</small><p>{esc(d["nota"])}</p><p><b>Como ler:</b> {esc(d["limite"])}</p><details class="apbr-roteiro"><summary>Roteiro de leitura crítica do Atlas</summary><p><b>Percurso:</b> {esc(d["percurso"])}</p><p><b>Critério de análise:</b> {esc(d["criterio"])}</p></details><a href="{esc(d["url"])}" target="_blank" rel="noopener noreferrer">Consultar publicação na instituição ↗</a><details><summary>Estudos de Fé relacionados ({len(d["ids"])})</summary>{buttons}</details></article>')
    parts.append('</details>')
parts.append('''</details>
<script id="atlas-pesquisas-br-js">
(()=>{'use strict';
const root=document.getElementById('atlasPesquisasBR'),search=document.getElementById('apbrBusca'),out=document.getElementById('apbrContagem');
const cards=[...root.querySelectorAll('.apbr-card')],groups=[...root.querySelectorAll('.apbr-grupo')];
const norm=x=>String(x||'').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().trim();
search.addEventListener('input',()=>{const q=norm(search.value);let count=0;for(const card of cards){card.hidden=!!q&&!norm(card.textContent).includes(q);if(!card.hidden)count++}for(const g of groups){g.hidden=![...g.querySelectorAll('.apbr-card')].some(c=>!c.hidden);if(q&&!g.hidden)g.open=true}out.textContent=count+' de '+cards.length+' pesquisas'});
root.addEventListener('click',e=>{const btn=e.target.closest('[data-apbr-estudo]');if(!btn)return;const links=window.AtlasEstudosLinks,key=links?.chave('fe',btn.dataset.apbrEstudo);if(key)links.abrir(key,true)});
})();
</script>''')
parts.append(end);block='\n'.join(parts)
if start in s:
    assert s.count(start)==s.count(end)==1
    s=re.sub(re.escape(start)+r'.*?'+re.escape(end),lambda _:block,s,count=1,flags=re.S)
else:
    marker='<!-- ATLAS-FONTES-CATOLICAS-FIM -->'
    assert s.count(marker)==1
    s=s.replace(marker,marker+'\n'+block,1)
P.write_text(s,encoding='utf-8')
print(f'{len(D)} pesquisas brasileiras; {sum(len(d["ids"]) for d in D)} ligações temáticas.')
