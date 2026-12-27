"""Fotos dos lugares de perto do mapa 3D da Terra-média (ramo de fotos, não juntar). Uso: python tools/fotos_tm.py <index> <pasta> [nomes]"""
import http.server, sys, threading, json
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright
RAIZ = Path(__file__).resolve().parent.parent
IDX, OUT = sys.argv[1], Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
ZM = 1400.0
SO = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else (set(open('tm_so.txt').read().split()) if Path('tm_so.txt').exists() else None)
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
        if pg.evaluate("!!(window.AtlasRelevo&&window.AtlasRelevo.ok&&window.AtlasMapa3D)"): break
        pg.wait_for_timeout(1000)
    pg.wait_for_timeout(2000)
    dets = pg.evaluate("(AtlasRelevo.details?AtlasRelevo.details():[]).map(d=>({x0:d.x0,y0:d.y0,x1:d.x1,y1:d.y1,n:d.name||d.id||d.nome||''}))")
    (OUT / "lugares.json").write_text(json.dumps(dets, ensure_ascii=False))
    zf = pg.evaluate("AtlasMapa3D.zFit()")
    for i, d in enumerate(dets):
        nome = (str(d.get('n') or i)).replace(' ', '_').replace('/', '_')
        if SO and nome not in SO: continue
        x, y = (d['x0']+d['x1'])/2, (d['y0']+d['y1'])/2
        span = max(d['x1']-d['x0'], d['y1']-d['y0'])
        c = {"x": x, "y": y+span*0.08, "z": zf*ZM/max(span, 8), "t": 46, "h": 20}
        for _ in range(8):
            pg.evaluate("c=>AtlasMapa3D.setCam(c)", c); pg.wait_for_timeout(900)
        pg.screenshot(path=str(OUT / f"{i:02d}-{nome}.png"))
        print(i, nome)
    import os
    if os.path.exists('tm_vistas.json'):
        for nome, x, y, zm, t, hd in json.load(open('tm_vistas.json')):
            c = {"x": x, "y": y, "z": zf*zm, "t": t, "h": hd}
            for _ in range(8):
                pg.evaluate("c=>AtlasMapa3D.setCam(c)", c); pg.wait_for_timeout(900)
            pg.screenshot(path=str(OUT / f"v-{nome}.png")); print(nome)
    nav.close()
srv.shutdown()
