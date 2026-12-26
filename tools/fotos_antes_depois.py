"""Fotos de antes e depois dos lugares de perto (ramo de fotos, não juntar). Uso: python tools/fotos_antes_depois.py <index> <pasta>"""
import http.server, sys, threading, shutil
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright
RAIZ = Path(__file__).resolve().parent.parent
IDX, OUT = sys.argv[1], Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
VISTAS = {'tol-galen': (703, 600, 36), 'sarn-athrad': (631.8, 364, 34), 'barad-eithel': (285, 190, 40), 'barad-nimras': (69, 519, 34), 'travessia-teiglin': (275, 323, 36), 'himring': (537.6, 174, 40), 'amon-rudh': (284, 425, 40), 'eglarest': (68.5, 478, 32), 'brithombar': (61, 399, 32),
          'cabed-en-aras': (312, 352, 30), 'ivrin': (200, 271, 30), 'portas-sirion': (364.7, 512, 30), 'tol-sirion': (318.2, 223, 40),
          'vinyamar': (37, 230, 34), 'hirilorn': (391, 313, 40)}
class Calado(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(Calado, directory=str(RAIZ)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = "http://127.0.0.1:%d/%s" % (srv.server_address[1], IDX)
with sync_playwright() as p:
    nav = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = nav.new_context(viewport={"width": 400, "height": 860}, service_workers="block").new_page()
    pg.goto(url + "#mapas-originais", wait_until="load", timeout=180000); pg.wait_for_timeout(2500)
    pg.evaluate("document.getElementById('m3Stage')?.scrollIntoView()")
    for i in range(60):
        if pg.evaluate("!!(window.AtlasRelevo&&window.AtlasRelevo.ok)"): break
        pg.wait_for_timeout(1000)
    pg.locator("#m3BtnBeleriand").click()
    for i in range(90):
        if pg.evaluate("!!(window.AtlasBeleriand&&window.AtlasBeleriand.ok)"): break
        pg.wait_for_timeout(1000)
    pg.wait_for_timeout(1500); zf = pg.evaluate("AtlasBeleriand.zFit()")
    for nome, (x, y, zm) in VISTAS.items():
        c = {"x": x, "y": y, "z": zf*zm, "t": 46, "h": 20}
        for _ in range(8):
            pg.evaluate("c=>AtlasBeleriand.setCam(c)", c); pg.wait_for_timeout(900)
        pg.screenshot(path=str(OUT / f"{nome}.png"))
        print(nome)
