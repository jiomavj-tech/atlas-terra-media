"""Fotos do globo de Arda (ramo de fotos, não juntar). Uso: python tools/fotos_globo.py <index> <pasta>"""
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
    pg.goto(url + "#mapas-originais", wait_until="load", timeout=180000); pg.wait_for_timeout(2500)
    pg.evaluate("document.getElementById('m3Stage')?.scrollIntoView()")
    for i in range(90):
        if pg.evaluate("!!(window.AtlasRelevo&&window.AtlasRelevo.ok)"): break
        pg.wait_for_timeout(1000)
    pg.locator("#m3BtnArda").click(); pg.wait_for_timeout(9000)
    pg.screenshot(path=str(OUT / "g0.png"))
    box = pg.evaluate("(()=>{const c=[...document.querySelectorAll('canvas')].filter(e=>e.offsetWidth>200&&e.offsetParent).pop();const r=c.getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
    cx, cy = box[0]+box[2]/2, box[1]+box[3]/2
    for k, (dx, dy) in enumerate([(120, 0), (120, 0), (0, 90), (-200, -60)]):
        pg.mouse.move(cx, cy); pg.mouse.down(); pg.mouse.move(cx+dx, cy+dy, steps=12); pg.mouse.up(); pg.wait_for_timeout(2500)
        pg.screenshot(path=str(OUT / f"g{k+1}.png"))
    nav.close()
srv.shutdown()
