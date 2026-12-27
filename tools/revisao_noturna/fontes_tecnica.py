"""Complemento de doutrina social: técnica a serviço da pessoa, sem transcrições."""
from pathlib import Path
import json,subprocess,sys
from teologia_integrar import getconst,setconst
B=Path(__file__).resolve().parent;P=B.parents[1]/'index.html'
D=json.loads((B/'fontes_tecnica.json').read_text());F=B/'fontes_catolicas.json'
rows=json.loads(F.read_text());prev={r['id']:r for r in rows}
assert len(D)==3
for r in D:
 item={k:v for k,v in r.items() if k!='ids'}
 if item['id'] not in prev:rows.append(item)
 else:assert prev[item['id']]==item
assert len(rows)==len({r['id'] for r in rows})==32
F.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
subprocess.run([sys.executable,str(B/'fontes_catolicas.py')],check=True,cwd=P.parent)
s=P.read_text(encoding='utf-8');a=s.index('<script id="atlas-fe-script">');b=s.index('</script>',a);f=s[a:b]
ids={r[0] for r in getconst(f,'DATA')[0]};S=getconst(f,'SOURCES')[0];X=getconst(f,'EXTRA_SOURCES')[0]
for r in D:
 assert set(r['ids'])<=ids and r['url'].startswith('https://www.vatican.va/')
 k='cat-ref-'+r['id'];S[k]=[r['titulo']+' — consulta católica complementar ('+r['natureza']+'; '+r['idioma']+'), não evidência de leitura do autor',r['url']]
 for study in r['ids']:
  refs=X.setdefault(study,[])
  if k not in refs:refs.append(k)
f=setconst(f,'SOURCES',S);f=setconst(f,'EXTRA_SOURCES',X);P.write_text(s[:a]+f+s[b:],encoding='utf-8')
subprocess.run([sys.executable,str(B/'cursos_ppr.py')],check=True,cwd=P.parent)
print(f'{len(rows)} documentos, {len(S)} referências gerais; {sum(len(r["ids"]) for r in D)} novas relações.')
