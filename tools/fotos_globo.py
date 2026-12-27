"""Fotos do modo Reinos com a Guerra do Anel (ramo de fotos, não juntar). Tira antes.html e index.html."""
import http.server, sys, threading, re
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright
RAIZ = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
class Calado(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(Calado, directory=str(RAIZ)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = "http://127.0.0.1:%d/" % srv.server_address[1]
with sync_playwright() as p:
    nav = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    for arq in ("antes.html", "index.html"):
        pg = nav.new_context(viewport={"width": 412, "height": 915}, device_scale_factor=2, service_workers="block").new_page()
        pg.goto(base + arq + "#mapas-originais", wait_until="load", timeout=180000); pg.wait_for_timeout(2500)
        pg.evaluate("document.getElementById('m3Stage')?.scrollIntoView()")
        for i in range(90):
            if pg.evaluate("!!(window.AtlasRelevo&&window.AtlasRelevo.ok&&window.AtlasMapa3D)"): break
            pg.wait_for_timeout(1000)
        try:
            pg.get_by_role("button", name=re.compile("Reinos")).first.click(); pg.wait_for_timeout(1500)
            pg.get_by_role("button", name=re.compile("Guerra do Anel")).first.click(); pg.wait_for_timeout(1500)
        except Exception as e: print('clique', e)
        pg.evaluate("document.getElementById('m3Stage')?.scrollIntoView()")
        zf = pg.evaluate("AtlasMapa3D.zFit()")
        for nome, c in (("reinos", None), ("reinos-zoom", {"x": 520, "y": 300, "z": zf*2.2, "t": 48, "h": 0})):
            if c:
                for _ in range(6): pg.evaluate("c=>AtlasMapa3D.setCam(c)", c); pg.wait_for_timeout(700)
            pg.wait_for_timeout(1500)
            pg.locator('#m3Stage').screenshot(path=str(OUT / f"{arq[:-5]}-{nome}.png")); print(arq, nome)
        pg.context.close()
    nav.close()
srv.shutdown()
