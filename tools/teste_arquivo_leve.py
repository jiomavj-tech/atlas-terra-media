"""Testa a etapa 5: retratos fora do index.html, em imagens/retratos/.
Confere que nenhum retrato ficou embutido, que cada arquivo existe com os bytes certos
(o nome leva o começo da impressão digital SHA-256) e que o retrato aparece na ficha.
O teste sem internet fica em tools/teste_abertura.py. Uso: python tools/teste_arquivo_leve.py"""
import hashlib
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

falhas = []


def confere(c, m):
    print(("OK   " if c else "FALHA") + " — " + m)
    if not c:
        falhas.append(m)


s = Path("index.html").read_text(encoding="utf-8")
confere('"image":"data:image' not in s, "nenhum retrato embutido no index.html")
refs = re.findall(r'"image":"(imagens/retratos/[^"]+)"', s)
confere(len(refs) == 190, f"os 190 personagens apontam para um arquivo de retrato ({len(refs)})")
ruins = []
for r in refs:
    f = Path(r)
    dig = re.search(r"-([0-9a-f]{10})\.(webp|png)$", r)
    if not f.exists() or not dig or hashlib.sha256(f.read_bytes()).hexdigest()[:10] != dig.group(1):
        ruins.append(r)
confere(not ruins, f"cada arquivo existe e bate com a impressão digital do nome {ruins[:3]}")
confere(len(s.encode()) < 14_000_000, f"index.html abaixo de 14 MB ({len(s.encode()) / 1e6:.1f} MB)")

with sync_playwright() as p:
    nav = p.chromium.launch()
    pg = nav.new_page(viewport={"width": 400, "height": 800})
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)[:200]))
    pg.goto(Path("index.html").resolve().as_uri() + "#pessoa/frodo-bolseiro", wait_until="load", timeout=180000)
    try:
        pg.wait_for_function("(()=>{const i=document.querySelector('#atlasV50Profile img');return i&&i.complete&&i.naturalWidth>0})()", timeout=30000)
        ok = True
    except Exception:
        ok = False
    confere(ok, "o retrato do Frodo aparece na ficha")
    pg.evaluate("document.querySelector('#atlasV50Profile .atlas-v50-back,#atlasV50Profile button')?.click()")
    pg.wait_for_timeout(300)
    vistas = pg.evaluate("""(async()=>{const imgs=[...document.querySelectorAll('#atlasV50Gallery img')].slice(0,12);
      for(const i of imgs){i.loading='eager'}await new Promise(r=>setTimeout(r,1500));
      return imgs.filter(i=>i.complete&&i.naturalWidth>0).length+'/'+imgs.length})()""")
    confere(vistas.split('/')[0] == vistas.split('/')[1] and vistas != "0/0", f"os retratos da galeria aparecem ({vistas})")
    confere(not erros, f"sem erros de JavaScript {erros[:3]}")
    nav.close()
print("Resultado:", "TUDO OK" if not falhas else f"{len(falhas)} falha(s)")
sys.exit(1 if falhas else 0)
