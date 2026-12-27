"""Busca de estudos: abre o roteiro correto; modo leitura mantém a proteção."""
from pathlib import Path
from functools import partial
import json,http.server,threading
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[2]
class Calado(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
class Servidor(http.server.ThreadingHTTPServer):
    def handle_error(self,*args):pass
srv=Servidor(('127.0.0.1',0),partial(Calado,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
FILE='http://127.0.0.1:%d/index.html'%srv.server_address[1]
dados=json.loads((ROOT/'tools/revisao_noturna/estudos.json').read_text(encoding='utf-8'))
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (360,400):
        ctx=browser.new_context(viewport={'width':width,'height':800},service_workers='block')
        ctx.route('http*://**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1:') else r.abort())
        pg=ctx.new_page();errors=[]
        pg.on('pageerror',lambda e:errors.append(str(e)))
        pg.goto(FILE+'#atlas-home',wait_until='load',timeout=180000)
        inp=pg.locator('#atlasV50HomeSearch')
        for d in dados:
            inp.fill(d['titulo'])
            heading=pg.locator('#atlasBusca h3',has_text='Estudos literários')
            heading.wait_for(state='visible')
            grupo=heading.locator('xpath=following-sibling::div[1]')
            grupo.get_by_role('button',name=d['titulo']+' '+d['trilha'].split(' · ',1)[1],exact=True).click()
            expect(pg.locator('body')).to_have_attribute('data-view','fontes-tolkien')
            card=pg.locator('#ael-'+d['id'])
            expect(card).to_have_attribute('open','')
            expect(card.locator('xpath=..')).to_have_attribute('open','')
            assert card.get_by_text('Exercício:',exact=True).is_visible()
            assert pg.evaluate('document.documentElement.scrollWidth')<=width+1
            pg.locator('#atlasUxBottom button[data-grp="inicio"]').click()
            expect(pg.locator('body')).to_have_attribute('data-view','atlas-home')
            inp.fill('')
        # A busca independe da presença de acento e abre a ficha certa.
        inp.fill('filologia')
        grupo=pg.locator('#atlasBusca h3',has_text='Estudos literários').locator('xpath=following-sibling::div[1]')
        grupo.get_by_role('button',name='A palavra como vestígio de história Filologia e tradução',exact=True).wait_for()
        # Ativar proteção por uma seleção real na galeria.
        pg.locator('#atlasUxBottom button[data-grp="personagens"]').click()
        pg.locator('#atlasLeitura').select_option('hobbit:1')
        pg.locator('#atlasUxBottom button[data-grp="inicio"]').click()
        inp.fill('Aplicabilidade não é alegoria obrigatória')
        pg.locator('#atlasBusca').get_by_text('Modo leitura:',exact=False).wait_for(state='visible')
        assert pg.locator('#atlasBusca h3',has_text='Estudos literários').count()==0
        assert not errors,errors
        print(f'OK — {width}px: busca de todos os {len(dados)} estudos, abertura, navegação e proteção sem spoilers.')
        ctx.close()
    browser.close()
srv.shutdown()
