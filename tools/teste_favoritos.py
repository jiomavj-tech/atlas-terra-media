"""Testa a etapa 7: favoritos e "continuar de onde parei". Uso: python tools/teste_favoritos.py"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

falhas = []


def confere(c, m):
    print(("OK   " if c else "FALHA") + " — " + m)
    if not c:
        falhas.append(m)


URL = Path("index.html").resolve().as_uri()
with sync_playwright() as p:
    nav = p.chromium.launch()
    ctx = nav.new_context(viewport={"width": 400, "height": 800})
    pg = ctx.new_page()
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)[:200]))
    pg.goto(URL, wait_until="load", timeout=180000)
    pg.wait_for_timeout(600)
    confere(pg.evaluate("document.getElementById('atlasFavoritosInicio').hidden"), "sem favoritos, o bloco do Início fica escondido")
    pg.evaluate("document.dispatchEvent(new CustomEvent('atlas:open-person',{detail:{name:'Frodo'}}))")
    pg.wait_for_timeout(400)
    b = pg.locator("#atlasV50Profile .atlas-fav-btn")
    confere(b.count() == 1 and "Favoritar" in b.inner_text(), "ficha tem o botão ☆ Favoritar")
    b.click()
    confere(b.get_attribute("aria-pressed") == "true", f"tocar marca como favorito ({b.inner_text()!r})")
    pg.goto(URL + "#atlas-home", wait_until="load", timeout=180000)
    pg.wait_for_timeout(600)
    txt = pg.inner_text("#atlasFavoritosInicio")
    confere("Continuar: Frodo Bolseiro" in txt and "Seus favoritos" in txt, f"Início mostra continuar e favoritos ({txt!r})")
    pg.click("#atlasFavoritosInicio .af-lista button")
    pg.wait_for_timeout(400)
    confere(pg.evaluate("location.hash") == "#pessoa/frodo-bolseiro", "tocar no favorito abre a ficha")
    pg.click("#atlasV50Profile .atlas-fav-btn")
    pg.wait_for_timeout(200)
    confere(pg.evaluate("JSON.parse(localStorage.getItem('atlasFavoritos')).length") == 0, "tocar de novo tira dos favoritos")
    confere(not erros, f"sem erros de JavaScript {erros[:3]}")
    nav.close()
print("Resultado:", "TUDO OK" if not falhas else f"{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
