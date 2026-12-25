"""Testa a etapa 8: modo "até onde já li" (O Hobbit). Uso: python tools/teste_sem_spoiler.py"""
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
    pg.goto(Path("index.html").resolve().as_uri() + "#atlas-portraits", wait_until="load", timeout=180000)
    pg.wait_for_timeout(800)
    confere(pg.locator("#atlasLeitura").count() == 1, "Pessoas tem o seletor 'Até onde já li'")
    pg.select_option("#atlasLeitura", "hobbit:5")
    pg.fill("#atlasV50Search", "Smaug")
    pg.dispatch_event("#atlasV50Search", "input")
    pg.wait_for_timeout(400)
    vis = pg.evaluate("[...document.querySelectorAll('#atlasV50Gallery .atlas-v50-card')].filter(c=>getComputedStyle(c).display!=='none' && (c.querySelector('strong')||c).textContent.trim()==='Smaug').length")
    confere(vis == 1, f"no cap. 5, Smaug (citado no cap. 1) aparece na galeria ({vis})")
    pg.fill("#atlasV50Search", "Bard")
    pg.dispatch_event("#atlasV50Search", "input")
    pg.wait_for_timeout(400)
    vis = pg.evaluate("[...document.querySelectorAll('#atlasV50Gallery .atlas-v50-card')].filter(c=>getComputedStyle(c).display!=='none' && (c.querySelector('strong')||c).textContent.includes('Bard')).length")
    confere(vis == 0, f"no cap. 5, Bard (cap. 14) fica escondido ({vis})")
    pg.evaluate("document.dispatchEvent(new CustomEvent('atlas:open-person',{detail:{name:'Thorin Escudo de Carvalho'}}))")
    pg.wait_for_timeout(500)
    confere(pg.locator("#atlasV50Profile .atlas-spoiler-veu").count() == 1, "ficha do Thorin cobre o resumo (morte no cap. 18)")
    pg.click("#atlasV50Profile .atlas-spoiler-veu button")
    confere(pg.locator("#atlasV50Profile .atlas-spoiler-veu").count() == 0, "'Mostrar mesmo assim' revela o resumo")
    pg.goto(Path("index.html").resolve().as_uri() + "#atlas-home", wait_until="load", timeout=180000)
    pg.wait_for_timeout(600)
    pg.fill("#atlasV50HomeSearch", "bard")
    pg.wait_for_timeout(400)
    confere(not pg.locator("#atlasBusca button", has_text="Bard, o Arqueiro").count(), "a busca do Início também esconde Bard no cap. 5 (escolha guardada)")
    pg.evaluate("localStorage.removeItem('atlasLeitura')")
    confere(not erros, f"sem erros de JavaScript {erros[:3]}")
    nav.close()
print("Resultado:", "TUDO OK" if not falhas else f"{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
