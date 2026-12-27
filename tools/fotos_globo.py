"""Fotos dos modos do mapa (ramo de fotos, não juntar). Uso: python tools/fotos_globo.py <index> <pasta>"""
import http.server, sys, threading
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright
RAIZ = Path(__file__).resolve().parent.parent
IDX, OUT = sys.argv[1], Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
class Calado(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(Calado, directory=str(RAIZ)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = "http://127.0.0.1:%d/%s" % (srv.server_address[1], IDX)
with sync_playwright() as p:
    nav = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = nav.new_context(viewport={"width": 400, "height": 860}, service_workers="block").new_page()
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)[:300]))
    pg.goto(url + "#mapas-originais", wait_until="load", timeout=180000); pg.wait_for_timeout(2500)
    pg.evaluate("document.getElementById('m3Stage')?.scrollIntoView()")
    for i in range(90):
        if pg.evaluate("!!(window.AtlasRelevo&&window.AtlasRelevo.ok)"): break
        pg.wait_for_timeout(1000)
    pg.screenshot(path=str(OUT / "m0-inclinada.png"))
    for k, nome in enumerate(["De cima", "Reinos", "Dia a dia", "Beleriand"]):
        try:
            b = pg.locator("button", has_text=nome).first
            b.scroll_into_view_if_needed(); b.click(); pg.wait_for_timeout(7000)
            pg.screenshot(path=str(OUT / f"m{k+1}-{nome.replace(' ', '_')}.png"))
            pg.screenshot(path=str(OUT / f"m{k+1}-{nome.replace(' ', '_')}-pagina.png"), full_page=True)
        except Exception as e:
            erros.append(nome + ': ' + str(e)[:200])
    (OUT / "erros.txt").write_text("\n".join(erros) or "nenhum")
    nav.close()
srv.shutdown()
