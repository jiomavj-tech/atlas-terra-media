"""Novos roteiros: todos os livros, rotas públicas e conexão inversa."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright,expect
P=Path(__file__).resolve().parents[2]/'index.html'
D=json.loads(Path(__file__).with_name('roteiros_complementares.json').read_text())
LINKS=json.loads(Path(__file__).with_name('estudos_biblioteca.json').read_text())['estudo']
with sync_playwright() as p:
 browser=p.chromium.launch()
 for width in (360,400):
  ctx=browser.new_context(viewport={'width':width,'height':800},service_workers='block')
  ctx.route('http*://**/*',lambda r:r.abort())
  pg=ctx.new_page();errs=[]
  pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto(P.as_uri()+'#fontes-tolkien',wait_until='load',timeout=180000)
  for d in D:
   pg.evaluate('id=>AtlasEstudosLiterarios.abrir(id)',d['id'])
   card=pg.locator('#ael-'+d['id'])
   expect(card).to_have_attribute('open','')
   assert pg.evaluate('id=>Boolean(AtlasEstudosLinks.chave("estudo",id))',d['id'])
   expect(card.locator('.atlas-study-share button')).to_be_visible()
   x=card.locator('.atlas-bib-xref')
   x.locator('summary').click()
   expected=LINKS[d['id']]
   assert set(d['books'])<=set(expected)
   assert x.get_by_role('link').count()==len(expected)
   assert set(x.get_by_role('link').evaluate_all('(els)=>els.map(a=>a.getAttribute("href"))'))==set(pg.evaluate('ids=>ids.map(id=>"#"+AtlasEstudosLinks.chave("livro",id))',expected))
   pg.evaluate('id=>AtlasBiblioteca.abrir(id)',d['books'][0])
   det=pg.locator('#worksDetail .atlas-bib-xref')
   det.locator('summary').click()
   det.get_by_role('link',name=d['titulo'],exact=False).click()
   expect(card).to_have_attribute('open','')
  assert pg.evaluate('document.documentElement.scrollWidth')<=width+1
  assert not errs,errs
  ctx.close()
  print(f'OK — {width}px: 8 novos roteiros, ligações reversas e endereços públicos.')
 browser.close()
