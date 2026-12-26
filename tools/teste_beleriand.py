"""Testa Beleriand em 3D (12.95). Uso: python tools/teste_beleriand.py [pasta para fotos]

Nos dados: os três arquivos de Beleriand em imagens/relevo/ com a impressão digital certa no nome, os lugares com
ficha e capítulo, o botão no mapa e o motor virado fábrica sem mudar a Terra-média. No navegador (servido por http):
o relevo da Terra-média continua ligando, Beleriand abre pelo botão, mostra os nomes e a ficha, fecha e a
Terra-média volta a desenhar, sem erros."""
import hashlib, http.server, json, re, sys, threading
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright
RAIZ = Path(__file__).resolve().parent.parent
FOTOS = Path(sys.argv[1]) if len(sys.argv) > 1 else None
falhas = []
def confere(c, m):
    print(("OK   " if c else "FALHA") + " — " + m)
    if not c: falhas.append(m)
s = (RAIZ / "index.html").read_text(encoding="utf-8")
m = re.search(r"window\.ATLAS_BELERIAND=(\{.*?\});</script>", s)
confere(bool(m), "os dados de Beleriand estão no index.html")
D = json.loads(m.group(1)) if m else {"arquivos": {}, "lugares": [], "caps": {}}
for nome, fn in D["arquivos"].items():
    f = RAIZ / "imagens" / "relevo" / fn
    ok = f.exists() and hashlib.sha256(f.read_bytes()).hexdigest()[:10] in fn and fn.startswith("beleriand-")
    confere(ok, f"arquivo de Beleriand ({nome}) com a impressão digital no nome: {fn}")
L = D["lugares"]
confere(len(L) >= 60, f"pelo menos 60 lugares em Beleriand ({len(L)})")
confere(all(0 < p["u"] < 1 and 0 < p["v"] < 1 and p["txt"] and p["caps"] and all(str(c) in D["caps"] for c in p["caps"]) for p in L),
        "todo lugar tem posição dentro do mapa, ficha e capítulo de O Silmarillion")
for k in ["Gondolin", "Doriath", "Menegroth", "Nargothrond", "Thangorodrim", "Angband", "TolSirion", "Ossiriand", "Hithlum", "Brethil"]:
    confere(any(p["k"] == k for p in L), f"{k} está no mapa")
confere('id="m3BtnBeleriand"' in s, "botão Beleriand no mapa 3D")
confere("window.AtlasRelevoFab=" in s and "return FAB(HM,LM,TEX,TREES,{MW:984,MH:877,me:true})" in s, "o motor monta um segundo mapa e a Terra-média continua igual")
sw = (RAIZ / "sw.js").read_text(encoding="utf-8")
confere(all(re.search(r"imagens\/(?:retratos|relevo)\/[A-Za-z0-9._-]+\.(?:webp|png)", "imagens/relevo/" + fn) for fn in D["arquivos"].values()) and "relevo" in sw,
        "o sw.js guarda os arquivos de Beleriand para uso sem internet")
class Calado(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), partial(Calado, directory=str(RAIZ)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = "http://127.0.0.1:%d/index.html" % srv.server_address[1]
with sync_playwright() as p:
    nav = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    ctx = nav.new_context(viewport={"width": 400, "height": 860}, service_workers="block")
    pg = ctx.new_page(); erros = []; falta = []
    pg.on("pageerror", lambda e: erros.append(str(e)[:200]))
    pg.on("console", lambda m: erros.append(m.text[:200]) if m.type == "error" and "Failed to load resource" not in m.text else None)
    pg.on("response", lambda r: falta.append(r.url.rsplit("/", 1)[-1]) if r.status >= 400 and "/imagens/" in r.url else None)
    pg.goto(url + "#mapas-originais", wait_until="load", timeout=180000)
    pg.wait_for_timeout(2500)
    pg.evaluate("document.getElementById('m3Stage')?.scrollIntoView()")
    ok = False
    for i in range(60):
        ok = pg.evaluate("!!(window.AtlasRelevo&&window.AtlasRelevo.ok)")
        if ok: break
        pg.wait_for_timeout(1000)
    confere(ok, "o relevo da Terra-média continua ligando")
    pg.locator("#m3BtnBeleriand").click()
    bok = False
    for i in range(90):
        bok = pg.evaluate("!!(window.AtlasBeleriand&&window.AtlasBeleriand.ok)")
        if bok: break
        pg.wait_for_timeout(1000)
    confere(bok, "Beleriand abre em 3D pelo botão")
    if bok:
        pg.wait_for_timeout(1500)
        vis = pg.evaluate("[...document.querySelectorAll('#blrPins .blr-pin')].filter(e=>e.style.display!=='none').map(e=>e.textContent)")
        confere(len(vis) >= 8 and "Doriath" in vis, f"nomes aparecem na vista de longe ({len(vis)}: {vis[:8]})")
        if FOTOS: FOTOS.mkdir(parents=True, exist_ok=True); pg.screenshot(path=str(FOTOS / "beleriand-longe.png"))
        pg.evaluate("AtlasBeleriand.card('Gondolin')"); pg.wait_for_timeout(300)
        txt = pg.evaluate("document.getElementById('blrCard').innerText")
        confere("Gondolin" in txt and "Silmarillion" in txt and "cap." in txt, "a ficha abre com o capítulo de O Silmarillion")
        pg.evaluate("document.querySelector('#blrCard .blr-go').click()"); pg.wait_for_timeout(1600)
        pg.evaluate("document.querySelector('#blrCard .blr-cx').click()")
        if FOTOS: pg.screenshot(path=str(FOTOS / "beleriand-gondolin.png"))
        zf = pg.evaluate("AtlasBeleriand.zFit()")
        for nome, c in [("thangorodrim", {"x": 384, "y": 95, "z": zf * 3.2, "t": 52, "h": 0}), ("doriath", {"x": 440, "y": 360, "z": zf * 2.6, "t": 50, "h": 20}),
                        ("hithlum", {"x": 220, "y": 160, "z": zf * 2.4, "t": 50, "h": -25}), ("ossiriand", {"x": 680, "y": 470, "z": zf * 2.4, "t": 50, "h": 0})]:
            pg.evaluate("c=>AtlasBeleriand.setCam(c)", c); pg.wait_for_timeout(700); pg.evaluate("c=>AtlasBeleriand.setCam(c)", c)
            if FOTOS: pg.screenshot(path=str(FOTOS / f"beleriand-{nome}.png"))
        g = [p for p in D.get("perto", []) if p["nome"] == "Gondolin"]
        if g:
            r = g[0]["rect"]; c = {"x": (r[0] + r[2]) / 2 + 2, "y": (r[1] + r[3]) / 2 + 9, "z": zf * 30, "t": 48, "h": 0}
            for _ in range(10):
                pg.evaluate("c=>AtlasBeleriand.setCam(c)", c); pg.wait_for_timeout(800)
                if pg.evaluate("AtlasBeleriand.detalhes().some(d=>d.loaded)"): break
            pg.evaluate("c=>AtlasBeleriand.setCam(c)", c); pg.wait_for_timeout(600); pg.evaluate("c=>AtlasBeleriand.setCam(c)", c)
            confere(pg.evaluate("AtlasBeleriand.detalhes().some(d=>d.loaded)"), "Gondolin de perto carrega o relevo próprio")
            if FOTOS: pg.screenshot(path=str(FOTOS / "beleriand-gondolin-perto.png"))
            c2 = dict(c, z=zf * 12, t=40, h=25); pg.evaluate("c=>AtlasBeleriand.setCam(c)", c2); pg.wait_for_timeout(700); pg.evaluate("c=>AtlasBeleriand.setCam(c)", c2)
            if FOTOS: pg.screenshot(path=str(FOTOS / "beleriand-tumladen.png"))
        for q in D.get("perto", []):
            if q["nome"] == "Gondolin": continue
            r = q["rect"]; c = {"x": (r[0] + r[2]) / 2, "y": (r[1] + r[3]) / 2 + 22, "z": zf * 9, "t": 40, "h": 0}
            for _ in range(10):
                pg.evaluate("c=>AtlasBeleriand.setCam(c)", c); pg.wait_for_timeout(800)
                if pg.evaluate("n=>AtlasBeleriand.detalhes().some(d=>d.loaded&&d.name===n)", q["nome"]): break
            confere(pg.evaluate("n=>AtlasBeleriand.detalhes().some(d=>d.loaded&&d.name===n)", q["nome"]), f"{q['nome']} de perto carrega o relevo próprio")
            pg.evaluate("c=>AtlasBeleriand.setCam(c)", c)
            if FOTOS: pg.screenshot(path=str(FOTOS / f"beleriand-perto-{q['nome'].lower()}.png"))
            if FOTOS and q.get("c"):
                c3 = {"x": q["c"][0], "y": q["c"][1] + 3, "z": zf * 40, "t": 46, "h": 20}
                pg.evaluate("c=>AtlasBeleriand.setCam(c)", c3); pg.wait_for_timeout(900); pg.evaluate("c=>AtlasBeleriand.setCam(c)", c3); pg.wait_for_timeout(400)
                pg.screenshot(path=str(FOTOS / f"beleriand-bemperto-{q['nome'].lower()}.png"))
        pg.evaluate("AtlasBeleriand.rota('beren')"); pg.wait_for_timeout(1300); pg.evaluate("AtlasBeleriand.passo(6)"); pg.wait_for_timeout(1300)
        txt = pg.evaluate("document.getElementById('blrCard').innerText"); d = pg.evaluate("(document.querySelector('#blrSvg .blr-rota-feita')||{getAttribute:()=>''}).getAttribute('d')")
        confere("Beren e Lúthien" in txt and "7 de 9" in txt and d.count("L") > 20, "a rota de Beren e Lúthien aparece no mapa, passo a passo")
        if FOTOS: pg.screenshot(path=str(FOTOS / "beleriand-rota-beren.png"))
        pg.evaluate("AtlasBeleriand.rota('tuor')"); pg.wait_for_timeout(1300); pg.evaluate("AtlasBeleriand.passo(4)"); pg.wait_for_timeout(1300)
        if FOTOS: pg.screenshot(path=str(FOTOS / "beleriand-rota-tuor.png"))
        pg.evaluate("document.getElementById('blrClose').click()"); pg.wait_for_timeout(500)
        confere(pg.evaluate("document.getElementById('blrBox').hidden"), "Beleriand fecha e volta à Terra-média")
        pg.evaluate("AtlasMapa3D.render()")
        confere(pg.evaluate("!!AtlasRelevo.ok"), "a Terra-média continua desenhando depois de Beleriand")
    confere(not falta, f"nenhuma imagem faltando no servidor {falta[:3]}")
    confere(not erros, f"sem erros de JavaScript {erros[:3]}")
    nav.close()
srv.shutdown()
print("Resultado:", "TUDO OK" if not falhas else f"{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
