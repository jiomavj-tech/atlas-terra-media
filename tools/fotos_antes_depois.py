"""Fotos de antes e depois dos lugares de perto (ramo de fotos, não juntar). Uso: python tools/fotos_antes_depois.py <index> <pasta>"""
import http.server, sys, threading, shutil
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright
RAIZ = Path(__file__).resolve().parent.parent
IDX, OUT = sys.argv[1], Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
VISTAS = {'aelin_uial': (361.6, 466.6, 80.0, 50, 0), 'aeluin': (456.0, 194.5, 80.0, 50, 0), 'aglon': (499.2, 174.5, 80.0, 50, 0), 'amon_ereb': (585.0, 509.0, 80.0, 50, 0), 'amon_rudh': (284.0, 423.1, 80.0, 50, 0), 'arossiach': (508.5, 323.5, 80.0, 50, 0), 'balar': (269.6, 693.1, 80.0, 50, 0), 'barad_eithel': (285.0, 187.0, 80.0, 50, 0), 'barad_nimras': (67.5, 517.5, 80.0, 50, 0), 'belegost': (760.5, 275.5, 80.0, 50, 0), 'bocas_sirion': (335.8, 661.1, 80.0, 50, 0), 'brithiach': (331.0, 301.5, 80.0, 50, 0), 'brithombar': (59.8, 397.3, 80.0, 50, 0), 'cabed_en_aras': (308.4, 351.9, 80.0, 50, 0), 'casa_hurin': (168.0, 193.5, 80.0, 50, 0), 'eglarest': (66.8, 478.1, 80.0, 50, 0), 'estolad': (566.0, 453.5, 80.0, 50, 0), 'gondolin': (269.5, 260.6, 80.0, 50, 0), 'haudh_en_ndengin': (400.0, 123.5, 80.0, 50, 0), 'helevorn': (706.0, 201.9, 80.0, 50, 0), 'himring': (537.6, 172.5, 80.0, 50, 0), 'hirilorn': (391.0, 311.5, 80.0, 50, 0), 'ivrin': (200.0, 269.0, 80.0, 50, 0), 'losgar': (58.0, 132.5, 80.0, 50, 0), 'menegroth': (435.3, 375.4, 80.0, 50, 0), 'mithrim': (221.0, 118.5, 80.0, 50, 0), 'nan_dungortheb': (435.0, 269.5, 80.0, 50, 0), 'nan_elmoth': (531.0, 385.5, 80.0, 50, 0), 'nan_tathren': (334.4, 586.7, 80.0, 50, 0), 'nargothrond': (219.3, 446.1, 80.0, 50, 0), 'nogrod': (774.0, 362.5, 80.0, 50, 0), 'portas_sirion': (365.0, 511.0, 80.0, 50, 0), 'sarn_athrad': (631.8, 361.5, 80.0, 50, 0), 'taur_nu_fuin': (404.0, 185.5, 80.0, 50, 0), 'thangorodrim': (384.0, 56.2, 80.0, 50, 0), 'tol_galen': (703.1, 596.5, 80.0, 50, 0), 'tol_sirion': (318.2, 221.7, 80.0, 50, 0), 'travessia_teiglin': (276.8, 319.7, 80.0, 50, 0), 'vinyamar': (37.0, 228.5, 80.0, 50, 0)}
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
