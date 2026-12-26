"""Terceiro lote bibliográfico, idempotente; execute após biblioteca_academica.py."""
from pathlib import Path
import json,re,runpy,sys,unicodedata
root=Path('tools/revisao_noturna');d=runpy.run_path(str(root/'biblioteca_catolica_dados.py'))
rows=d['ROWS'];routes=d['ROUTES'];sources=d['SOURCES'];samples=d['SAMPLES']
assert len(rows)==14 and sum(r['group']==d['CAT'] for r in rows)==11
p=Path('index.html');s=p.read_text(encoding='utf-8')
if 'const BIBLIO_CATOLICA_NOTURNA=' in s:
 print('Bibliografia de fé e teologia já integrada.');sys.exit(0)
b=s.index('<section class="works" id="obras">');e=s.index('</script>',b)+len('</script>');f=s[b:e]
names=('BIBLIO_V2','BIBLIO_NOTURNA','BIBLIO_ACADEMICA_NOTURNA')
prior={n:re.search(r'const '+n+r'=(.*?);\n',f).group(1) for n in names}
old=[r for t in prior.values() for r in json.loads(t)];assert len(old)==67
def norm(x):return unicodedata.normalize('NFKC',x).replace('’',"'").casefold()
assert len({r['id'] for r in rows})==len(rows)
assert not ({r['id'] for r in old}&{r['id'] for r in rows})
assert not ({norm(r['original']) for r in old}&{norm(r['original']) for r in rows})
assert len({norm(r['original']) for r in rows})==len(rows)
known={r['id'] for r in old+rows}|{'historybook'}
assert all(set(r['ids'])<=known and r['intro'] for r in routes)
assert all(r['type']==d['SEC'] and r['url'].startswith('https://') and 'libfile_' not in str(r) and 'chatgpt.com/library' not in str(r) for r in rows)
assert set(samples)|set(sources)<={r['id'] for r in rows}
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def one(a,z):
 global f
 assert f.count(a)==1,(a[:200],f.count(a))
 f=f.replace(a,z,1)
one('const byKey=new Map(catalog.map(x=>[x.id,x]));',
 'const BIBLIO_CATOLICA_NOTURNA='+js(rows)+';\nconst BIBLIO_CATOLICA_AMOSTRAS='+js(samples)+';\n'+
 'TRILHAS_BIBLIO.push(...'+js(routes)+');\nObject.assign(LEITURA_FONTES,'+js(sources)+');\n'+
 'for(const r of BIBLIO_CATOLICA_NOTURNA){if(!catalog.some(w=>w.id===r.id))catalog.push(r)}\n'+
 'const byKey=new Map(catalog.map(x=>[x.id,x]));')
one("const gallery=BIBLIO_GALERIAS[w.id];",
 """const sample=BIBLIO_CATOLICA_AMOSTRAS[w.id];if(sample){panel.append(el('h4','Amostra editorial autorizada'),el('p','Amostra parcial para consulta na origem, não o texto integral nem licença para redistribuição. Pode conter spoilers.'));for(const [url,label] of sample){const p=el('p');p.append(linkLivro(url,label));panel.append(p)}}
 const gallery=BIBLIO_GALERIAS[w.id];""")
# Mark main publisher-hosted sample as partial rather than ambiguous catalog.
one("linkLivro(w.url,'Consultar edição / fonte oficial')","linkLivro(w.url,w.id==='faith_caldas'?'Amostra parcial oficial em português (PDF)':'Consultar edição / fonte oficial')")
for n,v in prior.items():assert re.search(r'const '+n+r'=(.*?);\n',f).group(1)==v
p.write_text(s[:b]+f+s[e:],encoding='utf-8')
print('14 estudos novos (11 sobre fé católica e 3 comparativos), 82 fichas bibliográficas; 68 anteriores intactas, 3 trilhas novas.')
