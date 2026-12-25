"""Testa a etapa 12: fichas e estudos de Fé ligados. Uso: python tools/teste_fe_ligada.py"""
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
    pg.wait_for_timeout(600)
    n = pg.evaluate("AtlasFe.estudosDe('Gandalf').length")
    confere(n > 0, f"a Fé acha estudos que citam Gandalf ({n})")
    pg.evaluate("document.dispatchEvent(new CustomEvent('atlas:open-person',{detail:{name:'Gandalf'}}))")
    pg.wait_for_timeout(500)
    box = pg.locator("#atlasV50Profile .atlas-fe-ligada")
    confere(box.count() == 1, "ficha do Gandalf mostra 'Estudos de Fé sobre Gandalf'")
    box.locator("button").first.click()
    pg.wait_for_timeout(500)
    confere(pg.evaluate("document.getElementById('atlasFeDialog').open"), "tocar abre o estudo na Fé")
    chips = pg.locator("#afReaderText .atlas-fe-ligada button")
    nomes = chips.all_inner_texts()
    confere(any("Gandalf" in x for x in nomes), f"o estudo mostra as fichas dos personagens citados ({nomes})")
    pg.locator("#afReaderText .atlas-fe-ligada button", has_text="Gandalf").first.click()
    pg.wait_for_timeout(500)
    confere(not pg.evaluate("document.getElementById('atlasFeDialog').open") and pg.evaluate("location.hash") == "#pessoa/gandalf",
            f"tocar no nome fecha a Fé e abre a ficha ({pg.evaluate('location.hash')})")
    total = pg.evaluate("(window.atlasP1People||[]).filter(p=>AtlasFe.estudosDe(p.name).length).length")
    print(f"      personagens com pelo menos um estudo ligado: {total}")
    confere(pg.evaluate("AtlasFe.studyCount") == 207, "a Fé continua com 207 estudos")
    confere(not erros, f"sem erros de JavaScript {erros[:3]}")
    nav.close()
print("Resultado:", "TUDO OK" if not falhas else f"{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
