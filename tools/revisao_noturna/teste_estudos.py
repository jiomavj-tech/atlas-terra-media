"""Laboratório literário: carga offline, todas as trilhas, navegação e progresso."""
from pathlib import Path
import json,http.server,threading
from functools import partial
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
dados = json.loads((ROOT/"tools/revisao_noturna/estudos.json").read_text(encoding="utf-8"))
assert len(dados) >= 21
class Calado(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class Servidor(http.server.ThreadingHTTPServer):
    def handle_error(self,*a): pass
srv=Servidor(('127.0.0.1',0),partial(Calado,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
BASE='http://127.0.0.1:%d/'%srv.server_address[1]
FILE=BASE+'index.html' 
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (360,400):
        context = browser.new_context(viewport={"width":width,"height":800},service_workers="block")
        context.route("http*://**/*",lambda r:r.continue_() if r.request.url.startswith(BASE) else r.abort())
        page = context.new_page()
        erros = []
        page.on("pageerror",lambda e:erros.append(str(e)))
        page.goto(FILE+"#fontes-tolkien",wait_until="load",timeout=180000)
        estudo = page.locator("#atlasEstudosLiterarios")
        estudo.wait_for(state="visible")
        assert estudo.locator(".ael-trilha").count() == 1+len({d["trilha"] for d in dados}) # método + trilhas
        assert estudo.locator(".ael-estudo").count() == len(dados)
        assert f"0 de {len(dados)}" in page.locator("#atlasEstudosProgresso").inner_text()
        for d in dados:
            card = estudo.locator("#ael-"+d["id"])
            # Abrir a trilha e estudo via os próprios controles de toque.
            trilha = card.locator("xpath=..")
            if trilha.get_attribute("open") is None:
                trilha.locator("summary").first.click()
            card.locator(":scope > summary").click()
            assert card.get_by_text("Exercício:",exact=True).is_visible()
            assert card.get_by_text("Autoavaliação:",exact=True).is_visible()
            assert card.locator("[data-ael-estudo]").is_visible()
            for f in d["fontes"]:
                link = card.locator('a[href="'+f["url"]+'"]')
                assert link.count()==1 and link.is_visible()
                assert link.get_attribute("target") == "_blank"
            assert page.evaluate("document.documentElement.scrollWidth") <= width+1
            if d["id"]=="leitura-atenta":
                card.get_by_role("checkbox").check()
                assert f"1 de {len(dados)}" in page.locator("#atlasEstudosProgresso").inner_text()
            card.locator(":scope > summary").click()
        page.reload(wait_until="load",timeout=180000)
        estudo.wait_for(state="visible")
        assert f"1 de {len(dados)}" in page.locator("#atlasEstudosProgresso").inner_text()
        card = estudo.locator("#ael-leitura-atenta")
        card.locator("xpath=..").locator("summary").first.click()
        card.locator(":scope > summary").click()
        assert card.get_by_role("checkbox").is_checked()
        card.get_by_role("checkbox").uncheck()
        assert f"0 de {len(dados)}" in page.locator("#atlasEstudosProgresso").inner_text()
        # O catálogo antigo de referências continua pesquisável.
        page.locator("#sourceSearch").fill("Bilbo")
        assert int(page.locator("#sourceGrid article").count()) > 0
        assert "Bilbo" in page.locator("#sourceGrid").inner_text()
        assert not erros,erros
        print(f"OK — {width}px: {len(dados)} estudos, referências, avanço local, busca antiga e navegação offline")
        context.close()
    browser.close()
