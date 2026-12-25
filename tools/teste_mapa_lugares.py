"""Testa a etapa 9: os 12 lugares novos do Mapa 3D. Uso: python tools/teste_mapa_lugares.py"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

NOVOS = ["Pedra de Erech", "Amon Dîn", "Eilenach", "Nardol", "Erelas", "Min-Rimmon", "Calenhad",
         "Halifirien", "Floresta Drúadan", "Cair Andros", "Campo de Cormallen", "Emyn Arnen"]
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
    tem = pg.evaluate("n=>n.filter(x=>document.querySelector('.m3-in[aria-label=\"'+x+'\"]'))", NOVOS)
    confere(len(tem) == len(NOVOS), f"os 12 lugares estão no mapa ({len(tem)}): faltam {sorted(set(NOVOS) - set(tem))}")
    dentro = pg.evaluate("""n=>n.filter(x=>{const e=document.querySelector('.m3-in[aria-label="'+x+'"]');if(!e)return false;
      const p=e.closest('.m3-pin');const l=parseFloat(p.style.left),t=parseFloat(p.style.top);return l>0&&l<984&&t>0&&t<877})""", NOVOS)
    confere(len(dentro) == len(NOVOS), f"todos dentro do desenho do mapa ({len(dentro)})")
    pg.fill("#atlasV50HomeSearch", "cormallen")
    pg.wait_for_timeout(400)
    confere(pg.locator("#atlasBusca button:has-text('Abrir no mapa')").count() >= 1, "a busca do Início acha o Campo de Cormallen")
    pg.click("#atlasBusca button:has-text('Abrir no mapa')")
    pg.wait_for_timeout(1800)
    txt = pg.evaluate("(document.getElementById('atlasMapDescription')||{}).textContent||''")
    confere("Cormallen" in txt and "Fonte:" in txt, f"a ficha do lugar abre com a fonte ({txt[:80]!r})")
    confere(not erros, f"sem erros de JavaScript {erros[:3]}")
    nav.close()
print("Resultado:", "TUDO OK" if not falhas else f"{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
