"""Validação real da expansão bibliográfica em tamanhos móveis.
Executar da raiz do Atlas após biblioteca.py (Playwright/Chromium).
Os PDFs são bytes artificiais para teste; nenhum texto protegido."""
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import runpy
from playwright.sync_api import sync_playwright
d=runpy.run_path('tools/revisao_noturna/biblioteca_dados.py'); rows=d['ROWS']; routes=d['ROUTES']; refs=d['READING_SOURCES']; opened=d['OPEN_READS']
pdf=b'%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n'
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
    def handle_one_request(self):
        try: super().handle_one_request()
        except (BrokenPipeError,ConnectionResetError): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(Path.cwd())))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/index.html#obras'
try:
 with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (360,400):
      ctx=browser.new_context(viewport={'width':width,'height':800},service_workers='block');pg=ctx.new_page()
      errs=[]; external=[]
      pg.on('pageerror',lambda e:errs.append(str(e)))
      def route(r):
          if r.request.url.startswith(f'http://127.0.0.1:{server.server_port}/'): r.continue_()
          else: external.append(r.request.url);r.abort()
      ctx.route('http*://**/*',route)
      pg.goto(url,wait_until='load',timeout=180000)
      q=pg.locator('#worksSearch');kind=pg.locator('#worksKind');lst=pg.locator('#worksList');det=pg.locator('#worksDetail')
      fil=pg.locator('#worksAcervoFilter')
      kind.select_option('Livro');assert lst.locator('button').count()==48
      for row in rows:
        pg.evaluate('id=>AtlasBiblioteca.abrir(id)',row['id'])
        assert det.get_by_role('heading',name=row['title'],exact=True).is_visible(),row['id']
        assert det.locator(f'a[href="{row["url"]}"]').count()==1,row['id']
        assert row['era'] in det.inner_text()
        assert det.locator('#worksPDFFile').count()==1
      for id,(href,_) in refs.items():
        pg.evaluate('id=>AtlasBiblioteca.abrir(id)',id)
        assert det.locator(f'a[href="{href}"]').count()>=1,id
      for id,links in opened.items():
        pg.evaluate('id=>AtlasBiblioteca.abrir(id)',id)
        assert det.get_by_role('heading',name='Leituras de base disponíveis gratuitamente').is_visible()
        for href,_ in links: assert det.locator(f'a[href="{href}"]').count()>=1,id
      pg.evaluate("AtlasBiblioteca.abrir('treeleafbook')")
      assert det.get_by_role('heading',name='Edições ou textos em comum').is_visible()
      assert det.get_by_role('button',name='Contos do Reino Perigoso',exact=True).is_visible()
      pg.locator('#worksOwnBook').check()
      pg.locator('#worksReadStatus').select_option('concluido')
      assert '1 de 47 fichas' in pg.locator('#worksAcervoResumo').inner_text()
      fil.select_option('tenho')
      assert lst.locator('button').count()==1
      assert 'Árvore e Folha' in lst.inner_text()
      fil.select_option('concluido')
      assert lst.locator('button').count()==1
      fil.select_option('nao-marcado')
      assert lst.locator('button').count()==46
      # Trocar para filmes limpa o filtro de exemplares e mantém as mídias antigas.
      kind.select_option('Filme');assert fil.input_value()=='all'
      assert lst.locator('button').count()==2
      # Abrir ficha reseta os filtros, inclusive o de exemplares.
      pg.evaluate("AtlasBiblioteca.abrir('bombadilbook')");assert fil.input_value()=='all'
      pg.locator('#worksTrilhas summary').click()
      for r in routes:
        pg.locator('#worksTrilhaSelect').select_option(r['id'])
        assert pg.locator('#worksTrilhaDetalhes li').count()==len(r['ids'])
      pg.locator('#worksTrilhaSelect').select_option('fe')
      assert '1 de 6 fichas' in pg.locator('#worksTrilhaDetalhes').inner_text()
      pg.locator('#worksTrilhaDetalhes button').first.click()
      assert det.get_by_role('heading',name='Árvore e Folha',exact=True).is_visible()
      # Uma mesma ficha retém acervo, progresso e PDF separadamente.
      pg.locator('#worksPDFFile').set_input_files({'name':'noturno-test.pdf','mimeType':'application/pdf','buffer':pdf})
      pg.locator('#worksPDFOpen').wait_for()
      pg.evaluate("AtlasBiblioteca.abrir('hobbit')")
      pg.evaluate("AtlasBiblioteca.abrir('treeleafbook')")
      pg.locator('#worksPDFOpen').wait_for()
      assert 'noturno-test.pdf' in pg.locator('#worksPDFStatus').inner_text()
      assert pg.locator('#worksOwnBook').is_checked()
      pg.reload(wait_until='load',timeout=180000)
      pg.evaluate("AtlasBiblioteca.abrir('treeleafbook')")
      pg.locator('#worksPDFOpen').wait_for()
      assert pg.locator('#worksOwnBook').is_checked()
      assert pg.locator('#worksReadStatus').input_value()=='concluido'
      # O modo leitura global já existente passa a recolher também as sinopses e conexões da biblioteca.
      pg.evaluate("AtlasLeitura.set('hobbit:0');AtlasBiblioteca.abrir('lotr')")
      assert det.get_by_text('Detalhes narrativos ocultos',exact=False).is_visible()
      assert det.get_by_role('heading',name='Sobre a obra',exact=True).count()==0
      assert det.get_by_role('heading',name='Outras obras relacionadas',exact=True).count()==0
      assert 'Romance publicado em três volumes' not in det.inner_text()
      assert det.locator('#worksPDFFile').is_visible()
      det.get_by_role('button',name='Mostrar detalhes e conexões mesmo assim').click()
      assert det.get_by_role('heading',name='Sobre a obra',exact=True).is_visible()
      pg.evaluate("AtlasBiblioteca.abrir('hobbit')")
      assert det.get_by_text('Detalhes narrativos ocultos',exact=False).is_visible()
      pg.evaluate("AtlasLeitura.set('');AtlasBiblioteca.abrir('treeleafbook')")
      pg.locator('#worksPDFOpen').wait_for()
      pg.once('dialog',lambda d:d.accept()); pg.get_by_role('button',name='Remover cópia local').click()
      pg.locator('#worksPDFStatus').filter(has_text='Nenhum PDF guardado neste aparelho.').wait_for()
      assert pg.locator('#worksOwnBook').is_checked() # A retirada do PDF não apaga acervo.
      # Estado local corrompido não quebra a abertura e pode ser recuperado por nova gravação.
      pg.evaluate("localStorage.setItem('atlasBibliotecaAcervoV1','{invalid')")
      pg.evaluate("AtlasBiblioteca.abrir('gilesbook')");assert not pg.locator('#worksOwnBook').is_checked()
      pg.locator('#worksOwnBook').check();assert '1 de 47 fichas' in pg.locator('#worksAcervoResumo').inner_text()
      assert pg.evaluate('document.documentElement.scrollWidth')<=width+1
      assert not errs,errs
      assert 'noturno-test.pdf' not in str(external)
      print(f'OK — {width}px: 48 fichas (18 novas), 6 trilhas, fontes, acervo e leitura persistentes, spoiler e PDF isolado.')
      ctx.close()
    browser.close()
finally:
 server.shutdown();server.server_close()
