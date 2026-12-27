"""Fotos de antes e depois dos lugares de perto (ramo de fotos, não juntar). Uso: python tools/fotos_antes_depois.py <index> <pasta>"""
import http.server, sys, threading, shutil
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright
RAIZ = Path(__file__).resolve().parent.parent
IDX, OUT = sys.argv[1], Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
VISTAS = {'narg_portas': (221.5, 443.7, 90.0, 50, 90), 'tol_sirion': (318.4, 222.0, 60.0, 50, 0), 'himring': (537.6, 174.0, 50.0, 50, 0), 'vinyamar': (37.0, 229.0, 60.0, 50, 0), 'amon_rudh': (284.0, 424.0, 55.0, 50, 0), 'hirilorn': (391.0, 312.0, 70.0, 50, 0)}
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
    for nome, v in VISTAS.items():
        x, y, zm = v[:3]; t = v[3] if len(v) > 3 else 46; hd = v[4] if len(v) > 4 else 20
        c = {"x": x, "y": y, "z": zf*zm, "t": t, "h": hd}
        for _ in range(8):
            pg.evaluate("c=>AtlasBeleriand.setCam(c)", c); pg.wait_for_timeout(900)
        pg.screenshot(path=str(OUT / f"{nome}.png"))
        print(nome)
