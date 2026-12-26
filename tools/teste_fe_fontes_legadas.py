"""Verifica a prioridade das fontes primárias e a preservação da consulta secundária."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'tools/revisao_noturna'))
from teologia_fontes_legadas import PRIMARY, MORE, WHERE, ROWS, CLASS, main, getconst
s=(ROOT/'index.html').read_text()
a=s.index('<script id="atlas-fe-script">'); b=s.index('</script>',a); seg=s[a:b]
data={n:getconst(seg,n)[0] for n in ['DATA','SOURCES','ONDE','EXTRA_SOURCES','CLASSIFICATION','FUNDAMENTOS_OFICIAIS','ESSAYS']}
rows={r[0]:r for r in data['DATA']}
assert len(rows)>=229 and set(rows)<=set(data['ESSAYS'])
for key,(id,src) in PRIMARY.items():
 assert rows[id][9]==key
 assert data['SOURCES'][key]==src
 old=key+'-consulta-anterior'
 assert old in data['EXTRA_SOURCES'][id]
 assert any(w in data['SOURCES'][old][1] for w in ('wikipedia.org','wikiquote.org'))
 for k in data['EXTRA_SOURCES'][id]:
  assert data['SOURCES'][k][1]!=src[1]
for id,refs in MORE.items():
 for key,src in refs.items():
  assert data['SOURCES'][key]==src and key in data['EXTRA_SOURCES'][id]
for id,where in WHERE.items():assert data['ONDE'][id]==where
for id,changes in ROWS.items():
 for ix,value in changes.items():assert rows[id][ix]==value
for id,label in CLASS.items():assert data['CLASSIFICATION'][id]==label
assert any('2282' in ref[0] and '2283' in ref[0] for ref in data['FUNDAMENTOS_OFICIAIS']['nerd-constantine'])
with TemporaryDirectory() as t:
 path=Path(t)/'index.html'; path.write_text(s); main(path); assert path.read_text()==s
print('OK: fontes culturais prioritárias, consultas secundárias, catálogos oficiais e idempotência.')
if '--browser' in sys.argv:
 from playwright.sync_api import sync_playwright
 with sync_playwright() as p:
  browser=p.chromium.launch()
  page=browser.new_page(viewport={'width':400,'height':800},is_mobile=True,has_touch=True)
  page.goto((ROOT/'index.html').as_uri())
  page.wait_for_function('() => window.AtlasFe && AtlasFe.studyCount >= 229')
  for key,(id,src) in PRIMARY.items():
   page.evaluate('(id)=>AtlasFe.abrirEstudo(id)',id)
   reader=page.locator('#afReaderText')
   assert reader.get_attribute('data-study')==id
   links=reader.locator('a').evaluate_all('ls=>ls.map(a=>a.href)')
   assert src[1] in links and data['SOURCES'][key+'-consulta-anterior'][1] in links
   page.locator('#afBack').click()
  page.evaluate('()=>AtlasFe.abrirEstudo("nerd-harry-potter")')
  assert WHERE['nerd-harry-potter'][1] in page.locator('#afReaderText a').evaluate_all('ls=>ls.map(a=>a.href)')
  browser.close()
 print('OK: fontes vinculadas ao leitor em Android simulado.')
