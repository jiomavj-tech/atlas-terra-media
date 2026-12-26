"""Conexões internas de livros, Fé e roteiros; sem internet nem dados privados."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
URL=Path('index.html').resolve().as_uri()
with sync_playwright() as p:
 browser=p.chromium.launch()
 for width in (360,400):
  ctx=browser.new_context(viewport={'width':width,'height':800},service_workers='block')
  ctx.route('http*://**/*',lambda r:r.abort())
  pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto(URL+'#atlas-home',wait_until='load',timeout=180000)
  assert pg.evaluate('AtlasBibliotecaConexoes.contagem()')=={'fe':77,'estudo':12,'ligacoes':175}
  pg.evaluate("AtlasFe.abrirEstudo('teo-niggle')")
  fe=pg.locator('#afReaderText')
  expect(fe.locator('.atlas-bib-xref summary')).to_have_text('📚 Obras para aprofundar (2)')
  fe.locator('.atlas-bib-xref summary').click()
  fe.locator('.atlas-bib-xref').get_by_role('link',name='Árvore e Folha',exact=True).click()
  pg.wait_for_function("location.hash==='#'+AtlasEstudosLinks.chave('livro','treeleafbook')")
  expect(pg.locator('#atlasFeDialog')).not_to_be_visible()
  book=pg.locator('#worksDetail')
  expect(book.locator('h3')).to_have_text('Árvore e Folha')
  book.locator('.atlas-bib-xref summary').click()
  expect(book.locator('.atlas-bib-xref')).to_contain_text('Folha de Cisco')
  book.locator('.atlas-bib-xref').get_by_role('link',name='Folha de Cisco',exact=False).click()
  pg.wait_for_function("location.hash==='#'+AtlasEstudosLinks.chave('fe','teo-niggle')")
  expect(fe).to_have_attribute('data-study','teo-niggle')
  pg.go_back();expect(book.locator('h3')).to_be_visible()
  expect(pg.locator('#atlasFeDialog')).not_to_be_visible()
  pg.evaluate("AtlasEstudosLiterarios.abrir('aplicabilidade')")
  card=pg.locator('#ael-aplicabilidade')
  card.locator('.atlas-bib-xref summary').click()
  card.locator('.atlas-bib-xref').get_by_role('link',name='As Cartas de J. R. R. Tolkien',exact=True).click()
  pg.wait_for_function("location.hash==='#'+AtlasEstudosLinks.chave('livro','lettersbook')")
  expect(book.locator('h3')).to_have_text('As Cartas de J. R. R. Tolkien')
  book.locator('.atlas-bib-xref summary').click()
  book.locator('.atlas-bib-xref').get_by_role('link',name='Aplicabilidade não é alegoria obrigatória',exact=False).click()
  expect(card).to_have_attribute('open','')
  pg.wait_for_function("location.hash==='#'+AtlasEstudosLinks.chave('estudo','aplicabilidade')")
  pg.evaluate("AtlasLeitura.set('hobbit:1');AtlasBiblioteca.abrir('treeleafbook')")
  expect(book).to_contain_text('Detalhes narrativos ocultos')
  assert book.locator('.atlas-bib-xref').count()==0
  pg.evaluate("AtlasLeitura.set('')")
  expect(book.locator('.atlas-bib-xref summary')).to_be_visible()
  assert pg.evaluate('document.documentElement.scrollWidth')<=width+1
  assert not errs,errs
  print(f'OK — {width}px: 175 ligações bibliográficas, navegação reversa, proteção de leitura e offline.')
  ctx.close()
 browser.close()
