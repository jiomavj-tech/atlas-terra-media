"""Testa a etapa 3: endereço de cada tela e ficha, e o Voltar do celular.

Uso: python tools/teste_rotas.py   (precisa do Playwright com Chromium)
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ARQ = Path("index.html").resolve().as_uri()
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
    pg.add_init_script("""Object.defineProperty(navigator,'share',{configurable:true,value:async d=>{window.ultimo=d}})""")
    pg.goto(ARQ, wait_until="load", timeout=180000)
    pg.wait_for_timeout(800)
    h = lambda: pg.evaluate("location.hash")
    view = lambda: pg.evaluate("document.body.dataset.view")
    confere(h() == "#atlas-home", f"abre no Início ({h()})")
    pg.click('#atlas-home [data-atlas-open="cronologia"]')
    pg.wait_for_timeout(300)
    confere(h() == "#cronologia" and view() == "cronologia", f"Cronologia tem endereço próprio ({h()})")
    pg.go_back()
    pg.wait_for_timeout(400)
    confere(view() == "atlas-home", f"Voltar leva ao Início ({view()}, {h()})")
    pg.go_forward()
    pg.wait_for_timeout(400)
    confere(view() == "cronologia", f"Avançar volta à Cronologia ({view()})")
    pg.evaluate("document.dispatchEvent(new CustomEvent('atlas:open-person',{detail:{name:'Frodo'}}))")
    pg.wait_for_timeout(400)
    confere(h() == "#pessoa/frodo-bolseiro", f"ficha do Frodo tem endereço ({h()})")
    pg.evaluate("document.querySelector('#atlasShareTop').click()")
    pg.wait_for_timeout(200)
    d = pg.evaluate("window.ultimo") or {}
    confere(d.get("url", "").endswith("#pessoa/frodo-bolseiro") and "Frodo" in d.get("title", ""),
            f"compartilhar manda a ficha aberta ({d.get('url')}, {d.get('title')})")
    pg.go_back()
    pg.wait_for_timeout(400)
    confere(view() == "cronologia", f"Voltar da ficha volta à tela anterior ({view()}, {h()})")
    pg.go_forward()
    pg.wait_for_timeout(500)
    vis = pg.evaluate("!document.getElementById('atlasV50Profile').hidden")
    confere(vis and h() == "#pessoa/frodo-bolseiro", f"Avançar reabre a ficha ({h()}, aberta={vis})")
    pg.click("#atlasV50Profile .atlas-v50-back")
    pg.wait_for_timeout(400)
    confere(h() == "#atlas-portraits", f"'Voltar à galeria' deixa o endereço da galeria ({h()})")
    # link direto de ficha, numa aba nova
    pg2 = nav.new_page(viewport={"width": 400, "height": 800})
    pg2.goto(ARQ + "#pessoa/gandalf", wait_until="load", timeout=180000)
    pg2.wait_for_timeout(1200)
    t = pg2.evaluate("(document.querySelector('#atlasV50Profile h2,#atlasV50Profile h3')||{}).textContent||''")
    confere("Gandalf" in t and not pg2.evaluate("document.getElementById('atlasV50Profile').hidden"),
            f"link #pessoa/gandalf abre a ficha direto ({t!r})")
    pg2.go_back()
    pg2.wait_for_timeout(500)
    confere(pg2.evaluate("document.body.dataset.view") == "atlas-home", "Voltar de um link de ficha leva ao Início do Atlas")
    confere(not erros, f"sem erros de JavaScript {erros[:3]}")
    nav.close()

print("Resultado:", "TUDO OK" if not falhas else f"{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
