"""Conecta referências bibliográficas da plataforma de ensino, sem livros em cópia."""
import json,re,runpy,subprocess,sys,unicodedata
from pathlib import Path
P=Path('index.html'); B=Path('tools/revisao_noturna'); D=runpy.run_path(str(B/'biblioteca_ppr_dados.py'))
s=P.read_text();rows=D['ROWS'];names=['BIBLIO_V2','BIBLIO_NOTURNA','BIBLIO_ACADEMICA_NOTURNA','BIBLIO_CATOLICA_NOTURNA','BIBLIO_BRASILEIRA']
old=[r for n in names for r in json.loads(re.search('const '+n+r'=(\[.*?\]);',s,re.S)[1])]
norm=lambda x:unicodedata.normalize('NFKC',x).casefold()
assert len(rows)==4 and len({r['id'] for r in rows})==4
assert not ({r['id'] for r in old}&{r['id'] for r in rows})
assert not ({norm(r['original']) for r in old}&{norm(r['original']) for r in rows})
assert all(r['url'].startswith('https://') and r['type']==D['SEC'] for r in rows)
assert set(D['ROUTE']['ids'])<={r['id'] for r in old+rows}
js=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
if 'const BIBLIO_PPR=' not in s:
 anchor='const byKey=new Map(catalog.map(x=>[x.id,x]));'
 assert s.count(anchor)==1
 overlap={'hobbit':['A edição anotada de Douglas A. Anderson contém o romance O Hobbit acompanhado de aparato editorial; não é outra narrativa.',['ppr_annotated']],'ppr_annotated':['O mesmo romance de Tolkien, com notas, comparação editorial e ilustrações.',['hobbit','historyhobbit']]}
 prev=json.loads(re.search(r'const BIBLIO_SOBREPOSICAO=(\{.*?\});',s,re.S)[1])
 assert not set(overlap)&set(prev)
 s=s.replace(anchor,'const BIBLIO_PPR='+js(rows)+';\nTRILHAS_BIBLIO.push('+js(D['ROUTE'])+');\nObject.assign(LEITURA_FONTES,'+js(D['SOURCES'])+');\nObject.assign(BIBLIO_SOBREPOSICAO,'+js(overlap)+');\nfor(const r of BIBLIO_PPR){if(!catalog.some(w=>w.id===r.id))catalog.push(r)}\n'+anchor,1)
 plain="if(w.type===TIPO_ESTUDO)panel.append(el('p','Autoria de terceiros. Estudo sobre Tolkien, não texto literário original seu.'));"
 assert s.count(plain)==1
 s=s.replace(plain,"if(w.type===TIPO_ESTUDO)panel.append(el('p',w.typeNote||'Autoria de terceiros. Estudo sobre Tolkien, não texto literário original seu.'));",1)
 P.write_text(s)
linksfile=B/'estudos_biblioteca.json';links=json.loads(linksfile.read_text())
for group,entries in D['LINKS'].items():
 for key,ids in entries.items():
  assert key in links[group]
  links[group][key]=list(dict.fromkeys(links[group][key]+ids))
linksfile.write_text(json.dumps(links,ensure_ascii=False,indent=2)+'\n')
subprocess.run([sys.executable,str(B/'estudos_biblioteca.py')],check=True)
print('4 referências novas, 93 fichas bibliográficas e nova trilha; sem duplicar romance ou tradução.')
