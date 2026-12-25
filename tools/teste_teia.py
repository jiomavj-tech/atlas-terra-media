"""Testa a etapa 10: Teia do Início com todos os personagens e filtro por obra."""
import re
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
    pg.wait_for_timeout(2500)
    txt = pg.inner_text("#ahgCount")
    n = int(re.search(r"(\d+) elementos", txt).group(1)) if re.search(r"(\d+) elementos", txt) else 0
    gente = pg.evaluate("(window.atlasP1People||[]).length")
    faltam = pg.evaluate("(window.atlasP1People||[]).filter(g=>AtlasEsfera.find(g.name)<0).map(g=>g.name)")
    confere(not faltam, f"todos os {gente} personagens estão na esfera ({txt}; faltando: {faltam[:5]})")
    confere(n >= 190, f"a esfera tem pelo menos 190 elementos ({n})")
    pg.click("#atlasHomeGraph .ahg-filtros button[data-f='hobbit']")
    confere(pg.get_attribute("#atlasHomeGraph .ahg-filtros button[data-f='hobbit']", "aria-pressed") == "true", "filtro O Hobbit fica marcado")
    i = pg.evaluate("AtlasEsfera.find('Bilbo Bolseiro')")
    confere(i >= 0, f"Bilbo está na esfera ({i})")
    pg.evaluate(f"AtlasEsfera.choose({i})")
    pg.wait_for_timeout(600)
    btn = pg.locator("#ahgCard button", has_text="Abrir a ficha")
    confere(btn.count() == 1, "o cartão do personagem tem 'Abrir a ficha'")
    if btn.count():
        btn.click()
        pg.wait_for_timeout(500)
        confere(pg.evaluate("location.hash") == "#pessoa/bilbo-bolseiro", f"abre a ficha do Bilbo ({pg.evaluate('location.hash')})")
    confere(not erros, f"sem erros de JavaScript {erros[:3]}")
    nav.close()
print("Resultado:", "TUDO OK" if not falhas else f"{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
