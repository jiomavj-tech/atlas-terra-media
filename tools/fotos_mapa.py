"""Só diagnóstico (não vai para o app): fotografa cada um dos 28 lugares em 3D do mapa,
como um celular vê (400 px, tela de alta densidade), de média distância e no zoom máximo,
e o mapa geral no zoom máximo fora dos lugares. Fotos em fotos-mapa/."""
import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

SAIDA = Path("fotos-mapa"); SAIDA.mkdir(exist_ok=True)
with sync_playwright() as p:
    nav = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = nav.new_page(viewport={"width": 400, "height": 860}, device_scale_factor=2)
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)[:200]))
    pg.goto(Path("index.html").resolve().as_uri() + "#mapas-originais", wait_until="load", timeout=240000)
    pg.wait_for_timeout(3000)
    pg.evaluate("document.getElementById('m3Stage')?.scrollIntoView()")
    for _ in range(60):
        ok = pg.evaluate("!!(window.AtlasRelevo&&window.AtlasRelevo.ok)")
        if ok: break
        pg.evaluate("document.getElementById('m3Relief')?.click()") if _ == 10 else None
        pg.wait_for_timeout(1000)
    info = {"relevo_ok": ok, "webgl": pg.evaluate("(()=>{const c=document.createElement('canvas');const g=c.getContext('webgl');return g?g.getParameter(g.VERSION)+' / '+(g.getParameter(g.MAX_TEXTURE_SIZE)):'sem webgl'})()"),
            "zFit": pg.evaluate("AtlasMapa3D.zFit()"), "stage": pg.evaluate("(()=>{const r=document.getElementById('m3Stage').getBoundingClientRect();return [r.width,r.height]})()")}
    print(info); sys.stdout.flush()
    dets = pg.evaluate("""(()=>{const out=[];for(const s of document.querySelectorAll('script[id^="atlas-detail-"]'))out.push(s.id);
      return (window.ATLAS_DETAILS||[]).map(d=>({name:d.name,rect:d.rect}))})()""")
    stage = pg.locator("#m3Stage")
    def foto(nome, cam, espera=2500):
        pg.evaluate("c=>AtlasMapa3D.setCam(c)", cam)
        pg.wait_for_timeout(espera)
        pg.evaluate("AtlasMapa3D.render()")
        pg.wait_for_timeout(300)
        stage.screenshot(path=str(SAIDA / f"{nome}.jpg"), type="jpeg", quality=82)
    zf = info["zFit"]
    # mapa geral: visão inteira e zoom máximo fora dos lugares (perto de Bri e de Gondor)
    foto("00-mapa-inteiro", {"x": 492, "y": 456, "z": zf * 1.15, "t": 48, "h": 0}, 3000)
    foto("00-fora-max-eriador", {"x": 360, "y": 300, "z": zf * 7, "t": 48, "h": 0})
    foto("00-fora-max-gondor-faróis", {"x": 520, "y": 566, "z": zf * 7, "t": 48, "h": 0})
    for i, d in enumerate(dets, 1):
        x0, y0, x1, y1 = d["rect"]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        slug = f"{i:02d}-" + "".join(ch if ch.isalnum() else "-" for ch in d["name"].lower())[:30]
        foto(slug + "-a-medio", {"x": cx, "y": cy, "z": zf * 30, "t": 52, "h": 0}, 4000)
        foto(slug + "-b-max", {"x": cx, "y": cy, "z": zf * 110, "t": 55, "h": 0})
        foto(slug + "-c-max-de-cima", {"x": cx, "y": cy, "z": zf * 110, "t": 0, "h": 0})
        print("ok", slug); sys.stdout.flush()
    info["erros"] = erros[:10]
    (SAIDA / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=1))
    nav.close()
