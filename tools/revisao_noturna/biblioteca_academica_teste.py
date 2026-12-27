"""Valida segundo lote sem alterar os testes da primeira fase."""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
import runpy
from playwright.sync_api import sync_playwright
D=runpy.run_path('tools/revisao_noturna/biblioteca_academica_dados.py')
ROWS=D['ROWS'];ACA=D['ACA'];SEC=D['SEC'];ROUTES=D['ROUTES'];OPEN=D['OPEN']
SRC=Path('index.html').read_text(encoding='utf-8')
EXTRA=(14 if 'const BIBLIO_CATOLICA_NOTURNA=' in SRC else 0)+(7 if 'const BIBLIO_BRASILEIRA=' in SRC else 0)+(4 if 'const BIBLIO_PPR=' in SRC else 0)
PDF=b'%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def handle_one_request(self):
  try:super().handle_one_request()
  except (BrokenPipeError,ConnectionResetError):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path.cwd())))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/index.html'
try:
 with sync_playwright() as p:
  browser=p.chromium.launch()
  for width in (360,400):
   ctx=browser.new_context(viewport={'width':width,'height':800},service_workers='block')
   pg=ctx.new_page();errors=[];remote=[]
   pg.on('pageerror',lambda e:errors.append(str(e)))
   def route(r):
    if r.request.url.startswith(f'http://127.0.0.1:{server.server_port}/'):r.continue_()
    else:remote.append(r.request.url);r.abort()
   ctx.route('http*://**/*',route)
   pg.goto(base+'#obras',wait_until='load',timeout=180000)
   kind=pg.locator('#worksKind');group=pg.locator('#worksGroup');q=pg.locator('#worksSearch');detail=pg.locator('#worksDetail');lst=pg.locator('#worksList');filtro=pg.locator('#worksAcervoFilter')
   kind.select_option('all');assert lst.locator('button').count()==73+EXTRA
   assert '55 fichas de obras' in pg.locator('#worksAcervoResumo').inner_text()
   assert f'{11+EXTRA} estudos de terceiros' in pg.locator('#worksAcervoResumo').inner_text()
   kind.select_option('Livro');assert lst.locator('button').count()==48
   kind.select_option(ACA);assert lst.locator('button').count()==9
   kind.select_option(SEC);assert lst.locator('button').count()==11+EXTRA
   q.fill('Humphrey Carpenter');assert lst.locator('button').count()==2;q.fill('')
   group.select_option(D['FIL']);assert kind.input_value()==ACA and lst.locator('button').count()==5
   kind.select_option('Livro');assert group.input_value()=='all'
   for row in ROWS:
    pg.evaluate('id=>AtlasBiblioteca.abrir(id)',row['id'])
    assert detail.get_by_role('heading',name=row['title'],exact=True).is_visible(),row['id']
    assert detail.locator(f'a[href="{row["url"]}"]').count()==1,row['id']
    assert row['editor'] in detail.inner_text(),row['id']
    assert detail.locator('#worksPDFFile').is_visible()
    assert detail.locator('#worksOwnBook').is_visible()
    if row['type']==SEC:
     assert 'Autoria de terceiros' in detail.inner_text(),row['id']
    else:
     assert 'Trabalho de Tolkien como autor, editor, tradutor ou artista' in detail.inner_text(),row['id']
   for id,items in OPEN.items():
    pg.evaluate('id=>AtlasBiblioteca.abrir(id)',id)
    assert detail.get_by_role('heading',name='Leituras de base disponíveis gratuitamente').is_visible()
    for href,_ in items:assert detail.locator(f'a[href="{href}"]').count()==1
   pg.evaluate("AtlasBiblioteca.abrir('academ_ancrene')");pg.locator('#worksOwnBook').check()
   assert '1 de 9 fichas' in pg.locator('#worksAcervoResumo').inner_text()
   filtro.select_option('tenho');assert kind.input_value()==ACA and lst.locator('button').count()==1
   pg.evaluate("AtlasBiblioteca.abrir('study_fonstad')");pg.locator('#worksOwnBook').check()
   pg.locator('#worksReadStatus').select_option('lendo')
   assert f'1 de {11+EXTRA} fichas' in pg.locator('#worksAcervoResumo').inner_text()
   filtro.select_option('lendo');assert kind.input_value()==SEC and lst.locator('button').count()==1
   assert 'Fonstad' in lst.inner_text()
   pg.locator('#worksPDFFile').set_input_files({'name':'fonstad-teste.pdf','mimeType':'application/pdf','buffer':PDF})
   pg.locator('#worksPDFOpen').wait_for()
   pg.reload(wait_until='load',timeout=180000)
   pg.evaluate("AtlasBiblioteca.abrir('study_fonstad')")
   pg.locator('#worksPDFOpen').wait_for()
   assert pg.locator('#worksOwnBook').is_checked()
   assert pg.locator('#worksReadStatus').input_value()=='lendo'
   pg.once('dialog',lambda d:d.accept());pg.get_by_role('button',name='Remover cópia local').click()
   pg.locator('#worksPDFStatus').filter(has_text='Nenhum PDF guardado neste aparelho.').wait_for()
   assert pg.locator('#worksOwnBook').is_checked()
   pg.locator('#worksTrilhas summary').click()
   for r in ROUTES:
    pg.locator('#worksTrilhaSelect').select_option(r['id'])
    assert pg.locator('#worksTrilhaDetalhes li').count()==len(r['ids'])
   pg.locator('#worksTrilhaSelect').select_option('arteoriginal')
   pg.locator('#worksTrilhaDetalhes').get_by_role('button',name='Pictures by J. R. R. Tolkien',exact=True).click()
   assert detail.get_by_role('heading',name='Pictures by J. R. R. Tolkien',exact=True).is_visible()
   pg.evaluate("AtlasLeitura.set('hobbit:0');AtlasBiblioteca.abrir('study_fonstad')")
   assert detail.get_by_text('Detalhes narrativos ocultos',exact=False).is_visible()
   assert detail.get_by_role('heading',name='Sobre a obra',exact=True).count()==0
   assert detail.locator('#worksPDFFile').is_visible()
   pg.evaluate("AtlasLeitura.set('')")
   pg.goto(base+'#atlas-home',wait_until='load',timeout=180000)
   pg.locator('#atlasV50HomeSearch').fill('Karen Wynn Fonstad')
   pg.locator('#atlasBusca').get_by_role('button',name='O Atlas da Terra-média (Karen Wynn Fonstad) Sobre Tolkien — arte e mapas',exact=True).wait_for()
   pg.locator('#atlasBusca').get_by_role('button',name='O Atlas da Terra-média (Karen Wynn Fonstad) Sobre Tolkien — arte e mapas',exact=True).click()
   assert detail.get_by_role('heading',name='O Atlas da Terra-média (Karen Wynn Fonstad)',exact=True).is_visible()
   assert pg.evaluate('document.documentElement.scrollWidth')<=width+1
   assert not errors,errors
   assert not any('fonstad-teste.pdf' in x for x in remote)
   print(f'OK — {width}px: 48 fichas anteriores, 9 trabalhos de Tolkien, 11 estudos de terceiros, 3 novas trilhas, busca, filtros, links, progresso, posse e PDF local.')
   ctx.close()
  browser.close()
finally:
 server.shutdown();server.server_close()
