"""Testa a 12.102: os botões "Explorar ... no mapa" da linha do tempo abrem o mapa. Uso: python tools/teste_historia_mapa.py"""
import http.server, sys, threading
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright
RAIZ = Path(__file__).resolve().parent.parent
falhas = []
def confere(c, m):
    print(("OK   " if c else "FALHA") + " — " + m)
    if not c: falhas.append(m)
s = (RAIZ / "index.html").read_text(encoding="utf-8")
confere('<script id="atlas-historia-mapa">' in s, "a linha do tempo tem o destino de cada botão no mapa")
class Calado(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(Calado, directory=str(RAIZ)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = "http://127.0.0.1:%d/index.html" % srv.server_address[1]
with sync_playwright() as p:
    nav = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    ctx = nav.new_context(viewport={"width": 400, "height": 860}, service_workers="block")
    pg = ctx.new_page(); erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)[:200]))
    pg.goto(url + "#cronologia", wait_until="load", timeout=180000); pg.wait_for_timeout(2500)
    bts = pg.evaluate("[...document.querySelectorAll('#timeItems .time-item button')].map(b=>b.textContent)")
    confere(len(bts) >= 15, f"botões na linha do tempo ({len(bts)})")
    def clica(titulo):
        pg.evaluate("t=>{const a=[...document.querySelectorAll('#timeItems .time-item')].find(x=>x.querySelector('h3').textContent===t);a.querySelector('button').click()}", titulo)
    clica("A Sociedade do Anel parte de Valfenda"); pg.wait_for_timeout(3000)
    confere(pg.evaluate("document.body.dataset.view") == "mapas-originais", "Valfenda: o botão abre o mapa")
    ok = False
    for _ in range(40):
        pg.wait_for_timeout(1000)
        z = pg.evaluate("window.AtlasMapa3D?AtlasMapa3D.cam():null")
        if z and abs(z["x"] - 420) < 40 and abs(z["y"] - 254) < 40: ok = True; break
    confere(ok, f"Valfenda: a câmera vai até Valfenda ({z})")
    pg.goto(url + "#cronologia", wait_until="load", timeout=180000); pg.wait_for_timeout(2500)
    clica("Beren e Lúthien")
    ok = False
    for _ in range(60):
        pg.wait_for_timeout(1000)
        if pg.evaluate("!!(window.AtlasBeleriand&&AtlasBeleriand.ok&&document.getElementById('blrCard')&&!document.getElementById('blrCard').hidden&&document.getElementById('blrCard').innerText.includes('Beren e Lúthien'))"): ok = True; break
    confere(ok, "Beren: o botão abre Beleriand com a rota de Beren e Lúthien")
    confere(not erros, f"sem erros de JavaScript {erros[:3]}")
    nav.close()
srv.shutdown()
print("Resultado:", "TUDO OK" if not falhas else f"{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
