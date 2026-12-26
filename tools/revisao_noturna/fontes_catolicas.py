"""Acervo doutrinário verificado e acesso à seção anteriormente sem aba."""
from pathlib import Path
from collections import defaultdict
from html import escape
import json,re
root=Path(__file__).parent
p=Path('index.html');s=p.read_text()
rows=json.loads((root/'fontes_catolicas.json').read_text())
assert len(rows)==len({x['id'] for x in rows})==18
groups=defaultdict(list)
for item in rows:
    assert all(item[k] for k in ('titulo','autor','natureza','idioma','leitura','ponte','url'))
    assert item['url'].startswith('https://')
    groups[item['grupo']].append(item)
mark='<!-- ATLAS-FONTES-CATOLICAS-INICIO -->';fim='<!-- ATLAS-FONTES-CATOLICAS-FIM -->'
parts=[mark,'''<style id="atlas-fontes-catolicas-css">
#atlasFontesCatolicas{margin-block:14px;overflow-wrap:anywhere}
#atlasFontesCatolicas details{min-width:0;box-sizing:border-box}
#atlasFontesCatolicas summary{padding-block:8px}
#atlasFontesCatolicas .af-cat-card{margin-block:9px;padding:12px;background:#182c26;border:1px solid #596f58;border-radius:9px}
#atlasFontesCatolicas .af-cat-card h4{color:#f4d18b;margin:2px 0 8px;font-size:1.02em}
#atlasFontesCatolicas .af-cat-card small{display:block;line-height:1.45}
#atlasFontesCatolicas a{display:inline-block;padding-block:8px;text-decoration:underline}
#atlasFontesCatolicas a:focus-visible,#atlasFontesCatolicas summary:focus-visible{outline:2px solid #f4d18b;outline-offset:2px}
</style>
<div id="atlasFontesCatolicas" aria-labelledby="atlasFontesCatolicasTitulo">
<h3 id="atlasFontesCatolicasTitulo">✝ Biblioteca de fontes católicas</h3>
<p>Dezoito referências institucionais ou de textos clássicos, com indicação precisa de leitura. As fichas e propostas estão disponíveis offline; os textos integrais são consultados nos sites que os disponibilizam legalmente.</p>
<p class="af-warning"><b>Como usar:</b> aqui o Magistério e a Escritura fundamentam a doutrina; Padres e Doutores oferecem teologia clássica. A obra de Tolkien é literatura, não uma fonte magisterial. As pontes com o legendário são propostas de estudo do Atlas, não provas de que o autor tenha lido cada documento. Documentos posteriores à vida de Tolkien são comparações retrospectivas.</p>
''']
for grp,items in groups.items():
    parts.append(f'<details class="af-cat-grupo"><summary>{escape(grp)} · {len(items)}</summary>')
    for x in items:
        eid=escape(x['id'],quote=True)
        href=escape(x['url'],quote=True)
        pdf=f' · <a href="{escape(x["pdf"],quote=True)}" target="_blank" rel="noopener noreferrer">PDF da Santa Sé ↗</a>' if x.get('pdf') else ''
        parts.append(f'''<article class="af-cat-card" data-fonte-catolica="{eid}">
<h4>{escape(x['titulo'])}</h4><small>{escape(x['autor'])} · {escape(x['natureza'])} · {escape(x['idioma'])}</small>
<p><b>Por onde começar:</b> {escape(x['leitura'])}</p>
<p><b>Ponte de estudo:</b> {escape(x['ponte'])}</p>
<p><a href="{href}" target="_blank" rel="noopener noreferrer">Consultar fonte ↗</a>{pdf}</p></article>''')
    parts.append('</details>')
parts.append('''<small>Referências verificadas em 25/12/2026. Resumos originais; nenhum texto integral de edição protegida incorporado. Os links externos podem requerer conexão.</small></div>
<script id="atlas-fontes-catolicas-nav">(()=>{'use strict';
const sel=document.getElementById('atlasUxSelect'),id='atlasFontes';
if(!sel||!document.getElementById(id))return;
if(![...sel.options].some(x=>x.value===id)){const o=document.createElement('option');o.value=id;o.textContent='Fontes católicas';sel.add(o)}
function openIfHash(){if(location.hash==='#'+id&&document.body.dataset.view!==id){sel.value=id;sel.dispatchEvent(new Event('change',{bubbles:true}))}}
openIfHash();window.addEventListener('hashchange',openIfHash);
})();</script>''')
parts.append(fim)
block='\n'.join(parts)
if mark in s:
    assert s.count(mark)==s.count(fim)==1
    s=re.sub(re.escape(mark)+r'.*?'+re.escape(fim),lambda m:block,s,count=1,flags=re.S)
else:
    # Section is introduced after old navigation was initialized.
    a=s.index('<section id="atlasFontes"');
    marker='<div class="af-grid">'
    i=s.index(marker,a);assert i<s.index('</section>',a)
    s=s[:i]+block+'\n'+s[i:]
    # Add option through late script above, and visible tab in modern navigation.
    nav=re.search(r"(\['fontes','📖','Fontes',\[.*?)(\]\])(?=\n)",s)
    assert nav and "fontes-tolkien" in nav.group(1)
    s=s[:nav.start()]+nav.group(1)+",['atlasFontes','Fontes católicas']"+nav.group(2)+s[nav.end():]
p.write_text(s)
print('Biblioteca doutrinária:',len(rows),'fontes,',len(groups),'grupos, aba acessível.')
