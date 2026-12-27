"""Abre a aba de fontes por navegação e endereço direto, 360/400 px, sem rede externa."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from functools import partial
import json,http.server,threading
root=Path(__file__).resolve().parents[2]
rows=json.loads((root/'tools/revisao_noturna/fontes_catolicas.json').read_text())
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
class Servidor(http.server.ThreadingHTTPServer):
    def handle_error(self,*a):pass
srv=Servidor(('127.0.0.1',0),partial(Quiet,directory=str(root)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
base='http://127.0.0.1:%d/'%srv.server_address[1]
with sync_playwright() as p:
    nav=p.chromium.launch()
    for w in (360,400):
        ctx=nav.new_context(viewport={'width':w,'height':800},service_workers='block')
        ctx.route('http*://**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
        pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.goto(base+'index.html#fontes-tolkien',wait_until='load',timeout=180000)
        pg.locator('#atlasNavTabs').get_by_text('Fontes católicas',exact=True).click()
        expect(pg.locator('body')).to_have_attribute('data-view','atlasFontes')
        box=pg.locator('#atlasFontesCatolicas');expect(box).to_be_visible()
        assert box.locator('.af-cat-grupo').count()==len({x['grupo'] for x in rows})
        assert box.locator('article[data-fonte-catolica]').count()==len(rows)
        for x in rows:
            card=box.locator('[data-fonte-catolica="'+x['id']+'"]')
            group=card.locator('xpath=..')
            if group.get_attribute('open') is None:group.locator('summary').click()
            expect(card).to_be_visible()
            expect(card.locator('h4')).to_have_text(x['titulo'])
            assert card.locator('a[href="'+x['url']+'"]').count()==1
            if x.get('pdf'):assert card.locator('a[href="'+x['pdf']+'"]').count()==1
            assert pg.evaluate('document.documentElement.scrollWidth')<=w+1
        pg.locator('#atlasFontesVerificadas h3').wait_for()
        pg.goto(base+'index.html#atlasFontes',wait_until='load',timeout=180000)
        expect(pg.locator('body')).to_have_attribute('data-view','atlasFontes')
        expect(pg.locator('#atlasNavTabs').get_by_text('Fontes católicas',exact=True)).to_be_visible()
        assert not errs,errs
        ctx.close()
        print(f'OK {w}px: {len(rows)} fontes católicas, documentos oficiais, links, aba e endereço direto preservados.')
    nav.close()
srv.shutdown();srv.server_close()
