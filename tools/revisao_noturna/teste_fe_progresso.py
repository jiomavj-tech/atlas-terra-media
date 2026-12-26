"""Marcadores privados de Fé: estado, filtros, retomada e reabertura offline."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from functools import partial
import http.server,threading
root=Path(__file__).resolve().parents[2]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
class Server(http.server.ThreadingHTTPServer):
    def handle_error(self,*a):pass
srv=Server(('127.0.0.1',0),partial(Quiet,directory=str(root)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
base='http://127.0.0.1:%d/'%srv.server_address[1]
with sync_playwright() as p:
    nav=p.chromium.launch()
    for w in (360,400):
        ctx=nav.new_context(viewport={'width':w,'height':800},service_workers='block')
        ctx.route('http*://**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
        pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(base+'index.html',wait_until='load',timeout=180000)
        pg.evaluate("AtlasFe.open('')")
        total=pg.evaluate('AtlasFe.studyCount')
        expect(pg.locator('#afProgressoTexto')).to_contain_text(f'0 de {total}')
        pg.evaluate("AtlasFe.abrirEstudo('criacao')")
        expect(pg.locator('#afMarcaConcluido')).not_to_be_checked()
        pg.locator('#afMarcaConcluido').check()
        pg.locator('#afBack').click()
        expect(pg.locator('#afProgressoTexto')).to_contain_text(f'1 de {total}')
        pg.locator('#afProgressoFiltro').select_option('concluido')
        assert pg.locator('#atlasFeResults button').count()==1
        expect(pg.locator('#atlasFeResults [data-study="criacao"]')).to_be_visible()
        pg.locator('#afProgressoFiltro').select_option('pendente')
        expect(pg.locator('#atlasFeCount')).to_contain_text(f'{total-1} estudos')
        assert pg.locator('#atlasFeResults [data-study="criacao"]').count()==0
        # Abrir diretamente uma ficha já concluída não fica impedido pelo filtro.
        pg.evaluate("AtlasFe.abrirEstudo('criacao')")
        expect(pg.locator('#afMarcaConcluido')).to_be_checked()
        pg.reload(wait_until='load',timeout=180000)
        pg.evaluate("AtlasFe.open('')")
        expect(pg.locator('#afProgressoTexto')).to_contain_text(f'1 de {total}')
        pg.locator('#afRetomarEstudo').click()
        expect(pg.locator('#afReaderText')).to_have_attribute('data-study','criacao')
        expect(pg.locator('#afMarcaConcluido')).to_be_checked()
        pg.locator('#afMarcaConcluido').uncheck()
        pg.locator('#afBack').click()
        expect(pg.locator('#afProgressoTexto')).to_contain_text(f'0 de {total}')
        assert pg.evaluate('document.documentElement.scrollWidth')<=w+1
        assert not errs,errs
        print(f'OK {w}px: marcadores de Fé, filtros, reabertura, retomada e privacidade offline.')
        ctx.close()
    nav.close()
srv.shutdown();srv.server_close()
