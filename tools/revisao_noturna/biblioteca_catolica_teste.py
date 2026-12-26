"""Navegação e persistência da bibliografia católica em telas móveis."""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
import runpy
from playwright.sync_api import sync_playwright
D=runpy.run_path('tools/revisao_noturna/biblioteca_catolica_dados.py')
PDF=b'%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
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
   k=pg.locator('#worksKind');g=pg.locator('#worksGroup');q=pg.locator('#worksSearch');d=pg.locator('#worksDetail');lst=pg.locator('#worksList')
   k.select_option('all');assert lst.locator('button').count()==87
   k.select_option('Livro');assert lst.locator('button').count()==48
   k.select_option(D['SEC']);assert lst.locator('button').count()==25
   g.select_option(D['CAT']);assert k.input_value()==D['SEC'] and lst.locator('button').count()==11
   q.fill('Holly Ordway');assert lst.locator('button').count()==2;q.fill('')
   g.select_option(D['COMP']);assert lst.locator('button').count()==3
   for r in D['ROWS']:
    pg.evaluate('id=>AtlasBiblioteca.abrir(id)',r['id'])
    assert d.get_by_role('heading',name=r['title'],exact=True).is_visible()
    assert d.locator(f'a[href="{r["url"]}"]').count()==1
    assert r['editor'] in d.inner_text() and 'Autoria de terceiros' in d.inner_text()
    assert d.locator('#worksPDFFile').is_visible()
    if r.get('digital'):assert d.locator(f'a[href="{r["digital"]}"]').count()==1
   for id,items in D['SAMPLES'].items():
    pg.evaluate('id=>AtlasBiblioteca.abrir(id)',id)
    assert d.get_by_role('heading',name='Amostra editorial autorizada').is_visible()
    for url,label in items:assert d.get_by_role('link',name=label).get_attribute('href')==url
   pg.evaluate("AtlasBiblioteca.abrir('faith_caldas')")
   assert d.get_by_role('link',name='Amostra parcial oficial em português (PDF)').is_visible()
   pg.evaluate("AtlasBiblioteca.abrir('faith_ordway')")
   pg.locator('#worksOwnBook').check()
   pg.locator('#worksReadStatus').select_option('lendo')
   pg.locator('#worksReadPage').fill('17');pg.locator('#worksReadPage').blur()
   pg.locator('#worksPDFFile').set_input_files({'name':'ordway-teste.pdf','mimeType':'application/pdf','buffer':PDF})
   pg.locator('#worksPDFOpen').wait_for()
   pg.reload(wait_until='load',timeout=180000);pg.evaluate("AtlasBiblioteca.abrir('faith_ordway')")
   pg.locator('#worksPDFOpen').wait_for()
   assert pg.locator('#worksOwnBook').is_checked()
   assert pg.locator('#worksReadStatus').input_value()=='lendo'
   assert pg.locator('#worksReadPage').input_value()=='17'
   assert '1 de 25 fichas' in pg.locator('#worksAcervoResumo').inner_text()
   pg.locator('#worksTrilhas summary').click()
   for r in D['ROUTES']:
    pg.locator('#worksTrilhaSelect').select_option(r['id'])
    assert pg.locator('#worksTrilhaDetalhes li').count()==len(r['ids'])
    assert r['intro'] in pg.locator('#worksTrilhaDetalhes').inner_text()
   pg.evaluate("AtlasLeitura.set('hobbit:0');AtlasBiblioteca.abrir('faith_frodo')")
   assert d.get_by_text('Detalhes narrativos ocultos',exact=False).is_visible()
   assert d.get_by_role('heading',name='Sobre a obra',exact=True).count()==0
   pg.evaluate("AtlasLeitura.set('')")
   pg.evaluate("AtlasFe.abrirEstudo('nerd-harry-potter')")
   assert pg.locator('#afReaderText a[href="https://www.kobo.com/br/pt/ebook/harry-potter-e-as-reliquias-da-morte"]').count()==1
   pg.locator('#atlasFeClose').click()
   pg.goto(base+'#atlas-home',wait_until='load',timeout=180000)
   pg.locator('#atlasV50HomeSearch').fill('Holly Ordway')
   pg.locator('#atlasBusca').get_by_role('button',name='Tolkien’s Faith: A Spiritual Biography Sobre Tolkien — fé católica e espiritualidade',exact=True).click()
   assert d.get_by_role('heading',name='Tolkien’s Faith: A Spiritual Biography',exact=True).is_visible()
   assert pg.evaluate('document.documentElement.scrollWidth')<=width+1
   assert not errors,errors
   assert not any('ordway-teste.pdf' in x for x in remote)
   print(f'OK — {width}px: 14 estudos novos, fontes, amostras autorizadas, 3 trilhas, filtros, busca, spoiler, PDF privado e progresso.')
   ctx.close()
  browser.close()
finally:
 server.shutdown();server.server_close()
