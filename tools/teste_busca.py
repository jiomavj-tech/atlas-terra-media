"""Testa a etapa 6: busca única no Início. Uso: python tools/teste_busca.py"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

falhas = []


def confere(c, m):
    print(("OK   " if c else "FALHA") + " — " + m)
    if not c:
        falhas.append(m)


with sync_playwright() as p:
    nav = p.chromium.launch()
    pg = nav.new_page(viewport={"width": 400, "height": 800})
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)[:200]))
    pg.goto(Path("index.html").resolve().as_uri(), wait_until="load", timeout=180000)
    pg.wait_for_timeout(800)
    view = lambda: pg.evaluate("document.body.dataset.view")
    titulos = lambda: pg.evaluate("[...document.querySelectorAll('#atlasBusca h3')].map(h=>h.textContent)")
    pg.fill("#atlasV50HomeSearch", "gand")
    pg.wait_for_timeout(400)
    confere(view() == "atlas-home", f"digitar não pula mais para a galeria ({view()})")
    confere(any("Personagens" in t for t in titulos()), f"acha personagens: {titulos()}")
    pg.click("#atlasBusca button:has-text('Gandalf')")
    pg.wait_for_timeout(500)
    confere(pg.evaluate("location.hash") == "#pessoa/gandalf", f"tocar no Gandalf abre a ficha ({pg.evaluate('location.hash')})")
    pg.go_back()
    pg.wait_for_timeout(500)
    pg.fill("#atlasV50HomeSearch", "")
    pg.fill("#atlasV50HomeSearch", "valfenda")
    pg.wait_for_timeout(400)
    confere(any("Lugares" in t for t in titulos()), f"acha lugares do mapa: {titulos()}")
    pg.fill("#atlasV50HomeSearch", "elen")
    pg.wait_for_timeout(400)
    pal = pg.evaluate("[...document.querySelectorAll('#atlasBusca .ab-palavra')].map(d=>d.textContent)")
    confere(len(pal) > 0, f"acha palavras élficas: {pal[:2]}")
    pg.fill("#atlasV50HomeSearch", "senhor dos")
    pg.wait_for_timeout(400)
    confere(any("Obras" in t for t in titulos()), f"acha obras da Teia: {titulos()}")
    pg.fill("#atlasV50HomeSearch", "valfenda")
    pg.wait_for_timeout(400)
    pg.click("#atlasBusca button:has-text('Abrir no mapa')")  # o botão do lugar, não um personagem de Valfenda
    pg.wait_for_timeout(1500)
    confere(view() == "mapas-originais", f"tocar num lugar abre o mapa ({view()})")
    confere(not erros, f"sem erros de JavaScript {erros[:3]}")
    nav.close()

print("Resultado:", "TUDO OK" if not falhas else f"{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
