"""Mede quanto o celular trabalha para abrir o Atlas (sem contar a internet).

Abre o index.html do disco com o processador 4x mais lento, 3 vezes, e mostra
a média de: primeira tela, página montada (DOMContentLoaded) e tudo pronto.
Só informa; não falha. Uso: python tools/medir_abertura.py [index.html]
"""
import statistics
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

arq = Path(sys.argv[1] if len(sys.argv) > 1 else "index.html").resolve()
res = []
with sync_playwright() as p:
    nav = p.chromium.launch()
    for i in range(3):
        ctx = nav.new_context(viewport={"width": 400, "height": 800})
        pg = ctx.new_page()
        ctx.new_cdp_session(pg).send("Emulation.setCPUThrottlingRate", {"rate": 4})
        pg.goto(arq.as_uri(), wait_until="load", timeout=240000)
        m = pg.evaluate("""() => {const n=performance.getEntriesByType('navigation')[0];
          const p=performance.getEntriesByType('paint').find(x=>x.name==='first-contentful-paint');
          return {tela: p?p.startTime:null, montada: n.domContentLoadedEventEnd, tudo: n.loadEventEnd}}""")
        res.append(m)
        print(f"  rodada {i+1}: primeira tela {m['tela']/1000:.1f} s · montada {m['montada']/1000:.1f} s · tudo {m['tudo']/1000:.1f} s")
        ctx.close()
    nav.close()
med = {k: statistics.mean(r[k] for r in res if r[k] is not None) / 1000 for k in ("tela", "montada", "tudo")}
print(f"MÉDIA ({arq.stat().st_size/1e6:.1f} MB, processador 4x mais lento): primeira tela {med['tela']:.1f} s · montada {med['montada']:.1f} s · tudo {med['tudo']:.1f} s")
