"""Testa a abertura do Atlas como o celular vê (etapas 1, 2 e 4 do plano).

1. Carregamento lento: rede de 4G e processador 4x mais lento. Tira fotos da
   tela em 1, 3 e 6 segundos e confere, em cada foto, que o botão de
   compartilhar está no tamanho certo, que o "Explore" vem antes da Teia e
   que nada passa da largura da tela. No fim confere que o Início não pulou.
2. Cópia guardada: abre uma vez com internet, depois abre sem internet.
   Sem internet, o retrato de uma ficha também abre (etapa 5: retratos em imagens/).
3. Versão nova: publica uma versão de mentira no servidor de teste; o Atlas
   tem que abrir a versão guardada na hora, baixar a nova por trás, mostrar
   "pronta" e trocar com um toque.

Uso:
    pip install playwright && python -m playwright install chromium
    python tools/teste_abertura.py
Fotos em saida-testes/. Código 0 se tudo passou; 1 se algo falhou.
"""
import functools
import http.server
import shutil
import sys
import tempfile
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "saida-testes"
SAIDA.mkdir(exist_ok=True)
falhas = []


def confere(cond, msg):
    print(("OK   " if cond else "FALHA") + " — " + msg)
    if not cond:
        falhas.append(msg)


class Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "max-age=600")  # como o GitHub Pages
        super().end_headers()


def servir(pasta):
    srv = http.server.ThreadingHTTPServer(("localhost", 0), functools.partial(Silencioso, directory=str(pasta)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://localhost:{srv.server_address[1]}/"


def estado(pg, largura):
    return pg.evaluate("""w => {
      const r = s => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return b.width ? {y: Math.round(b.top + scrollY), w: Math.round(b.width)} : null };
      return {share: r('#atlasShareHome'), heroi: r('#atlas-home .atlas-v50-hero'), versao: r('#atlasAtualizar'),
              teia: r('#atlasHomeGraph'), largura: document.documentElement.scrollWidth, w};
    }""", largura)


def teste_carregamento(nav, url):
    print("\n[1] Carregamento lento (4G, processador 4x mais lento), tela de 400 px")
    ctx = nav.new_context(viewport={"width": 400, "height": 800}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    cdp = ctx.new_cdp_session(pg)
    cdp.send("Network.enable")
    cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 150,
             "downloadThroughput": 9_000_000 / 8, "uploadThroughput": 1_500_000 / 8})
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    t0 = time.time()
    pg.goto(url, wait_until="commit")
    amostras = []
    for seg in (1, 3, 6):
        espera = t0 + seg - time.time()
        if espera > 0:
            time.sleep(espera)
        try:
            pg.screenshot(path=str(SAIDA / f"carregamento-{seg}s.png"), timeout=15000)
            e = estado(pg, 400)
        except Exception as err:  # a página pode estar ocupada demais para responder
            print(f"      {seg}s: página ocupada ({str(err)[:60]})")
            continue
        amostras.append((seg, e))
        print(f"      {seg}s: {e}")
        if e["share"]:
            confere(e["share"]["w"] <= 60, f"{seg}s: botão de compartilhar com {e['share']['w']} px (máx. 60)")
        if e["heroi"] and e["teia"]:
            confere(e["heroi"]["y"] < e["teia"]["y"], f"{seg}s: Explore acima da Teia")
        confere(e["largura"] <= 401, f"{seg}s: nada passa da largura da tela ({e['largura']} px)")
    pg.wait_for_load_state("load", timeout=240000)
    print(f"      página toda carregada em {time.time() - t0:.1f} s (com rede e processador limitados)")
    pg.wait_for_timeout(1500)
    pg.screenshot(path=str(SAIDA / "carregamento-final.png"))
    fim = estado(pg, 400)
    print(f"      final: {fim}")
    for seg, e in amostras:
        for parte in ("heroi", "versao", "teia"):
            if e[parte] and fim[parte]:
                confere(abs(e[parte]["y"] - fim[parte]["y"]) <= 12,
                        f"{seg}s → fim: '{parte}' não pulou ({e[parte]['y']} → {fim[parte]['y']} px)")
    ctx.close()


def retrato_ok(pg, url, slug):
    """abre a ficha pelo link e diz se o retrato carregou de verdade"""
    pg.goto(url + "?ficha=" + slug + "#pessoa/" + slug, wait_until="domcontentloaded", timeout=120000)
    try:
        pg.wait_for_function("s=>{const i=document.querySelector('#atlasV50Profile img');return !!(i&&i.alt.toLowerCase().includes(s)&&i.complete&&i.naturalWidth>0)}", arg=slug, timeout=60000)
        return True
    except Exception:
        return False


def teste_copia_e_versao(nav, pasta, url):
    print("\n[2] Cópia guardada e [3] versão nova por trás")
    ctx = nav.new_context(viewport={"width": 400, "height": 800})
    pg = ctx.new_page()
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)[:200]))
    pg.goto(url, wait_until="load", timeout=240000)
    pg.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.ready.then(()=>true)", timeout=120000)
    pg.reload(wait_until="load", timeout=240000)
    confere(pg.evaluate("!!navigator.serviceWorker.controller"), "o sw.js controla a página depois da primeira visita")
    v0 = pg.evaluate("window.ATLAS_VERSAO")

    ctx.set_offline(True)
    t = time.time()
    pg.reload(wait_until="domcontentloaded", timeout=120000)
    seg = time.time() - t
    confere(pg.evaluate("window.ATLAS_VERSAO") == v0, f"sem internet abre a cópia guardada (v{v0}, {seg:.1f} s)")
    confere(retrato_ok(pg, url, "gandalf"), "sem internet o retrato do Gandalf aparece (guardado no celular)")
    ctx.set_offline(False)

    # publica uma "versão nova" no servidor de teste
    nova = "99.0-teste"
    idx = pasta / "index.html"
    texto = idx.read_text(encoding="utf-8").replace(f"window.ATLAS_VERSAO='{v0}'", f"window.ATLAS_VERSAO='{nova}'", 1)
    # a versão nova traz um retrato com nome novo: tem que chegar ao celular antes do aviso "pronta"
    import re
    m = re.search(r'"key":"Legolas"[^{}]*?"image":"(imagens/retratos/[^"]+)"', texto)
    retrato_novo = None
    if m:
        retrato_novo = m.group(1).replace(".webp", "-v2.webp")
        shutil.copy(pasta / m.group(1), pasta / retrato_novo)
        texto = texto.replace(m.group(1), retrato_novo, 1)
    idx.write_text(texto, encoding="utf-8")
    (pasta / "versao.json").write_text('{"versao":"%s"}\n' % nova)
    pg.reload(wait_until="domcontentloaded", timeout=120000)
    confere(pg.evaluate("window.ATLAS_VERSAO") == v0, "com versão nova no servidor, abre na hora a versão guardada")
    try:
        pg.wait_for_selector("#atlasNovaVersao", timeout=150000)
        txt = pg.inner_text("#atlasNovaVersao")
    except Exception:
        txt = ""
    pg.screenshot(path=str(SAIDA / "versao-nova-pronta.png"))
    confere("pronta" in txt, f"aviso de versão nova pronta: {txt!r}")
    if "pronta" in txt:
        with pg.expect_navigation(wait_until="domcontentloaded", timeout=120000):
            pg.click("#atlasNovaVersao button")
        confere(pg.evaluate("window.ATLAS_VERSAO") == nova, "um toque em 'Abrir agora' abre a versão nova")
        if retrato_novo:
            ctx.set_offline(True)
            confere(retrato_ok(pg, url, "legolas"), "sem internet, o retrato novo da versão nova já está no celular")
            ctx.set_offline(False)
            pg.goto(url, wait_until="load", timeout=240000)
    confere(not erros, f"sem erros de JavaScript: {erros[:3]}")

    # medidor: 5 toques no número da versão
    pg.wait_for_load_state("load", timeout=240000)
    for _ in range(5):
        pg.click("#atlasVersaoNum")
    med = pg.inner_text("#atlasMedidor") if pg.is_visible("#atlasMedidor") else ""
    print("      medidor:", med.replace("\n", " | ")[:300])
    confere("primeira tela" in med and "cópia guardada" in med, "medidor mostra o tempo de abertura e de onde veio")
    ctx.close()


def main():
    pasta = Path(tempfile.mkdtemp(prefix="atlas-servidor-"))
    for nome in ("index.html", "sw.js", "versao.json", "manifest.webmanifest",
                 "icon-192.png", "icon-512.png", "icon-maskable-512.png", "apple-touch-icon.png"):
        shutil.copy(RAIZ / nome, pasta / nome)
    if (RAIZ / "imagens").exists():
        shutil.copytree(RAIZ / "imagens", pasta / "imagens")
    srv, url = servir(pasta)
    with sync_playwright() as p:
        nav = p.chromium.launch()
        try:
            teste_carregamento(nav, url)
            teste_copia_e_versao(nav, pasta, url)
        finally:
            nav.close()
    srv.shutdown()
    print("\nResultado:", "TUDO OK" if not falhas else f"{len(falhas)} falha(s)")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
