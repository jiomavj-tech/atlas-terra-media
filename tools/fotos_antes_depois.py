"""Fotos de antes e depois dos lugares de perto (ramo de fotos, não juntar). Uso: python tools/fotos_antes_depois.py <index> <pasta>"""
import http.server, sys, threading, shutil
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright
RAIZ = Path(__file__).resolve().parent.parent
IDX, OUT = sys.argv[1], Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
VISTAS = {'aelin_uial': (361.6, 468.1, 34.0), 'aeluin': (456.0, 196.0, 34.0), 'aglon': (499.2, 176.0, 35.5), 'amon_ereb': (585.0, 510.5, 34.0), 'amon_rudh': (284.0, 424.6, 37.1), 'balar': (267.0, 692.0, 32.6), 'barad_eithel': (285.0, 188.5, 42.9), 'barad_nimras': (67.5, 519.0, 38.9), 'belegost': (762.3, 277.0, 34.0), 'bocas_sirion': (339.5, 658.5, 31.4), 'brithiach': (331.0, 303.0, 37.1), 'brithombar': (62.5, 395.0, 34.0), 'cabed_en_aras': (316.0, 352.0, 34.0), 'casa_hurin': (168.0, 195.0, 34.0), 'eglarest': (70.5, 482.5, 34.0), 'gondolin': (284.0, 276.6, 23.0), 'haudh_en_ndengin': (400.0, 125.0, 35.5), 'helevorn': (706.0, 215.0, 34.0), 'himring': (537.6, 174.0, 34.0), 'hirilorn': (391.0, 313.0, 34.0), 'ivrin': (200.0, 270.5, 34.0), 'losgar': (58.0, 134.0, 34.0), 'menegroth': (436.0, 376.9, 34.0), 'mithrim': (221.0, 120.0, 30.2), 'nan_dungortheb': (435.0, 271.0, 35.5), 'nan_tathren': (334.4, 588.2, 34.0), 'nargothrond': (210.1, 447.6, 32.6), 'nogrod': (775.8, 364.0, 34.0), 'portas_sirion': (365.0, 512.0, 27.2), 'sarn_athrad': (631.8, 363.0, 37.1), 'taur_nu_fuin': (404.0, 187.0, 34.0), 'thangorodrim': (384.0, 61.0, 24.0), 'tol_galen': (703.1, 598.0, 37.1), 'tol_sirion': (318.2, 223.2, 38.9), 'travessia_teiglin': (276.8, 321.2, 40.8), 'vinyamar': (37.0, 230.0, 32.6)}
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
