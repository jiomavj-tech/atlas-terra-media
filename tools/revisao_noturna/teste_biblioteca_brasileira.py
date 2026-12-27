"""Testa as fichas em português, acesso oficial, navegação e estado privado."""
from pathlib import Path
import runpy
from playwright.sync_api import sync_playwright,expect
D=runpy.run_path('tools/revisao_noturna/biblioteca_brasileira_dados.py')
URL=Path('index.html').resolve().as_uri()
with sync_playwright() as p:
 browser=p.chromium.launch()
 for width in (360,400):
  ctx=browser.new_context(viewport={'width':width,'height':800},service_workers='block')
  ctx.route('http*://**/*',lambda r:r.abort())
  pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto(URL+'#obras',wait_until='load',timeout=180000)
  detail=pg.locator('#worksDetail');lst=pg.locator('#worksList')
  pg.locator('#worksGroup').select_option(D['GROUP'])
  assert lst.locator('button').count()==7
  for r in D['ROWS']:
   pg.evaluate('id=>AtlasBiblioteca.abrir(id)',r['id'])
   expect(detail.get_by_role('heading',name=r['title'],exact=True)).to_be_visible()
   assert detail.locator(f'a[href="{r["url"]}"]').count()==1
   assert r['editor'] in detail.inner_text() and 'Autoria de terceiros' in detail.inner_text()
   if r.get('digital'):assert detail.locator(f'a[href="{r["digital"]}"]').count()==1
   assert detail.locator('#worksPDFFile').is_visible()
   expect(detail.locator('.atlas-bib-xref summary')).to_be_visible()
  pg.locator('#worksTrilhas summary').click()
  pg.locator('#worksTrilhaSelect').select_option(D['ROUTE']['id'])
  assert pg.locator('#worksTrilhaDetalhes li').count()==len(D['ROUTE']['ids'])
  pg.evaluate("AtlasFe.abrirEstudo('sam')")
  fe=pg.locator('#afReaderText')
  fe.locator('.atlas-bib-xref summary').click()
  fe.locator('.atlas-bib-xref').get_by_role('link',name=D['ROWS'][0]['title'],exact=True).click()
  pg.wait_for_function("location.hash==='#'+AtlasEstudosLinks.chave('livro','br_amizade')")
  expect(detail.locator('h3')).to_have_text(D['ROWS'][0]['title'])
  detail.locator('.atlas-bib-xref summary').click()
  assert detail.locator('.atlas-bib-xref a').count()>=3
  pg.locator('#worksOwnBook').check()
  pg.locator('#worksReadStatus').select_option('lendo')
  pg.reload(wait_until='load',timeout=180000)
  expect(pg.locator('#worksOwnBook')).to_be_checked()
  expect(pg.locator('#worksReadStatus')).to_have_value('lendo')
  pg.evaluate("AtlasLeitura.set('hobbit:1');AtlasBiblioteca.abrir('br_amizade')")
  expect(detail).to_contain_text('Detalhes narrativos ocultos')
  assert detail.locator('.atlas-bib-xref').count()==0
  pg.evaluate("AtlasLeitura.set('')")
  pg.goto(URL+'#atlas-home',wait_until='load',timeout=180000)
  pg.locator('#atlasV50HomeSearch').fill('Ronald Kyrmse')
  pg.locator('#atlasBusca').get_by_role('button',name='Explicando Tolkien Sobre Tolkien — livros e estudos em português',exact=True).click()
  expect(detail.locator('h3')).to_have_text('Explicando Tolkien')
  assert pg.evaluate('document.documentElement.scrollWidth')<=width+1
  assert not errors,errors
  print(f'OK {width}px: sete fichas, links editoriais, trilha, conexão reversa, acervo privado, spoiler e busca.')
  ctx.close()
 browser.close()
