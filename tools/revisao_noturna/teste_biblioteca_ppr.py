"""Bibliografia de apoio do curso em telas móveis, sem rede."""
from pathlib import Path
import runpy
from playwright.sync_api import sync_playwright,expect
D=runpy.run_path('tools/revisao_noturna/biblioteca_ppr_dados.py')
URL=Path('index.html').resolve().as_uri()
with sync_playwright() as p:
 browser=p.chromium.launch()
 for width in (360,400):
  ctx=browser.new_context(viewport={'width':width,'height':800},service_workers='block')
  ctx.route('http*://**/*',lambda r:r.abort())
  pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto(URL+'#obras',wait_until='load',timeout=180000)
  detail=pg.locator('#worksDetail');lst=pg.locator('#worksList')
  pg.locator('#worksGroup').select_option(D['GROUP']);assert lst.locator('button').count()==4
  for r in D['ROWS']:
   pg.evaluate('id=>AtlasBiblioteca.abrir(id)',r['id'])
   expect(detail.get_by_role('heading',name=r['title'],exact=True)).to_be_visible()
   assert detail.locator(f'a[href="{r["url"]}"]').count()==1
   assert r['editor'] in detail.inner_text()
   assert r.get('typeNote','Autoria de terceiros') in detail.inner_text()
   if r.get('digital'):assert detail.locator(f'a[href="{r["digital"]}"]').count()==1
   expect(detail.locator('.atlas-bib-xref summary')).to_be_visible()
   assert detail.locator('#worksPDFFile').is_visible()
  pg.evaluate("AtlasBiblioteca.abrir('ppr_annotated')")
  expect(detail.get_by_role('heading',name='Edições ou textos em comum')).to_be_visible()
  detail.get_by_role('button',name='O Hobbit',exact=True).click()
  expect(detail.locator('h3')).to_have_text('O Hobbit')
  detail.get_by_role('button',name='The Annotated Hobbit',exact=True).click()
  expect(detail.locator('h3')).to_have_text('The Annotated Hobbit')
  pg.evaluate("AtlasBiblioteca.abrir('faith_pearce')")
  assert detail.locator('a[href="'+D['SOURCES']['faith_pearce'][0]+'"]').count()==1
  pg.locator('#worksTrilhas summary').click()
  pg.locator('#worksTrilhaSelect').select_option(D['ROUTE']['id'])
  assert pg.locator('#worksTrilhaDetalhes li').count()==len(D['ROUTE']['ids'])
  pg.evaluate("AtlasFe.abrirEstudo('lingua-mito')")
  fe=pg.locator('#afReaderText');fe.locator('.atlas-bib-xref summary').click()
  fe.locator('.atlas-bib-xref').get_by_role('link',name=D['ROWS'][3]['title'],exact=True).click()
  pg.wait_for_function("location.hash==='#'+AtlasEstudosLinks.chave('livro','ppr_quenya')")
  expect(detail.locator('h3')).to_have_text(D['ROWS'][3]['title'])
  pg.evaluate("AtlasLeitura.set('hobbit:1');AtlasBiblioteca.abrir('ppr_annotated')")
  expect(detail).to_contain_text('Detalhes narrativos ocultos')
  assert detail.locator('.atlas-bib-xref').count()==0
  pg.evaluate("AtlasLeitura.set('')")
  pg.goto(URL+'#atlas-home',wait_until='load',timeout=180000)
  pg.locator('#atlasV50HomeSearch').fill('Michael D. C. Drout')
  pg.locator('#atlasBusca').get_by_role('button',name=D['ROWS'][0]['title']+' '+D['GROUP'],exact=True).click()
  expect(detail.locator('h3')).to_have_text(D['ROWS'][0]['title'])
  assert pg.evaluate('document.documentElement.scrollWidth')<=width+1 and not errors,errors
  print(f'OK {width}px: referências PPR, edições sobrepostas, links, trilha, busca e proteção.')
  ctx.close()
 browser.close()
