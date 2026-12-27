"""Expande o acervo de fontes católicas e contextualiza as ligações nos estudos."""
from pathlib import Path
import json,subprocess,sys
from teologia_integrar import getconst,setconst
HERE=Path(__file__).resolve().parent;P=HERE.parents[1]/'index.html'
D=json.loads((HERE/'fontes_catolicas_ampliadas.json').read_text())
F=HERE/'fontes_catolicas.json';rows=json.loads(F.read_text())
prev={r['id']:r for r in rows}
for d in D:
    item={k:v for k,v in d.items() if k!='ids'}
    if item['id'] not in prev: rows.append(item)
    else: assert prev[item['id']]==item
assert len(rows) in (29,32) and len({r['id'] for r in rows})==len(rows)
F.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Atualiza o gerador existente: contagem visível e seis grupos sem simplificar a fonte.
g=HERE/'fontes_catolicas.py';s=g.read_text()
s=s.replace("==18\ngroups","==29\ngroups")
s=s.replace("Dezoito referências institucionais ou de textos clássicos", "29 referências institucionais ou de textos clássicos")
s=s.replace("Referências verificadas em 25/12/2026.","Referências verificadas em 25 e 26/12/2026.")
g.write_text(s)
subprocess.run([sys.executable,str(g)],check=True,cwd=P.parent)
s=P.read_text(encoding='utf-8')
a=s.index('<script id="atlas-fe-script">');b=s.index('</script>',a);f=s[a:b]
ids={r[0] for r in getconst(f,'DATA')[0]}
S=getconst(f,'SOURCES')[0];X=getconst(f,'EXTRA_SOURCES')[0]
for d in D:
    assert set(d['ids'])<=ids
    key='cat-ref-'+d['id']
    S[key]=[d['titulo']+' — consulta católica complementar ('+d['natureza']+'; '+d['idioma']+'), não evidência de leitura do autor',d['url']]
    for study in d['ids']:
        refs=X.setdefault(study,[])
        if key not in refs: refs.append(key)
f=setconst(f,'SOURCES',S);f=setconst(f,'EXTRA_SOURCES',X)
s=s[:a]+f+s[b:];P.write_text(s,encoding='utf-8')
t=HERE/'teste_fontes_catolicas.py';s=t.read_text().replace("==5\n        assert box", "==len({x['grupo'] for x in rows})\n        assert box");t.write_text(s)
print(f'{len(rows)} documentos; {sum(len(d["ids"]) for d in D)} novas ligações explicitamente contextualizadas.')
