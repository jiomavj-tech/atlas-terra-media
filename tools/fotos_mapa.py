"""Só diagnóstico (não vai para o app): fotografa os 28 lugares em 3D do mapa, como um celular vê,
servido por http (para a textura dobrada abrir), de média distância e no zoom máximo, mais o mapa de
fora no zoom máximo novo (14x) e vistas extras das correções da 12.58. Fotos em fotos-mapa/."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

SAIDA = Path("fotos-mapa"); SAIDA.mkdir(exist_ok=True)
with sync_playwright() as p:
    nav = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = nav.new_page(viewport={"width": 400, "height": 860}, device_scale_factor=2)
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)[:200]))
    pg.on("console", lambda m: erros.append("console: " + m.text[:200]) if m.type in ("error", "warning") else None)
    pg.goto("http://localhost:8765/index.html#mapas-originais", wait_until="load", timeout=240000)
    pg.wait_for_timeout(3000)
    pg.evaluate("document.getElementById('m3Stage')?.scrollIntoView()")
    for _ in range(60):
        ok = pg.evaluate("!!(window.AtlasRelevo&&window.AtlasRelevo.ok)")
        if ok: break
        pg.evaluate("document.getElementById('m3Relief')?.click()") if _ == 10 else None
        pg.wait_for_timeout(1000)
    info = {"relevo_ok": ok, "zFit": pg.evaluate("AtlasMapa3D.zFit()"),
            "ajuda_visivel_antes": pg.evaluate("!document.getElementById('m3Help').hidden")}
    print(info); sys.stdout.flush()
    dets = pg.evaluate("(window.ATLAS_DETAILS||[]).map(d=>({name:d.name,rect:d.rect}))")
    stage = pg.locator("#m3Stage")
    def foto(nome, cam, espera=2500):
        pg.evaluate("c=>AtlasMapa3D.setCam(c)", cam)
        pg.wait_for_timeout(espera)
        pg.evaluate("AtlasMapa3D.render()")
        pg.wait_for_timeout(1500)
        pg.evaluate("AtlasMapa3D.render()")
        pg.wait_for_timeout(300)
        stage.screenshot(path=str(SAIDA / f"{nome}.jpg"), type="jpeg", quality=82)
    zf = info["zFit"]
    foto("00-mapa-inteiro", {"x": 492, "y": 456, "z": zf * 1.15, "t": 48, "h": 0}, 3000)
    stage.click(position={"x": 30, "y": 400})
    info["ajuda_visivel_depois_do_toque"] = pg.evaluate("!document.getElementById('m3Help').hidden")
    foto("00-fora-max-eriador", {"x": 360, "y": 300, "z": zf * 14, "t": 48, "h": 0})
    foto("00-fora-max-gondor-faróis", {"x": 520, "y": 566, "z": zf * 14, "t": 48, "h": 0})
    foto("00-fora-7x-eriador", {"x": 360, "y": 300, "z": zf * 7, "t": 48, "h": 0})
    foto("00-cair-andros-14x", {"x": 574.5, "y": 543, "z": zf * 14, "t": 48, "h": 0})
    foto("00-cair-andros-30x", {"x": 574.5, "y": 543, "z": zf * 30, "t": 50, "h": 0})
    for i, d in enumerate(dets, 1):
        x0, y0, x1, y1 = d["rect"]; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        slug = f"{i:02d}-" + "".join(ch if ch.isalnum() else "-" for ch in d["name"].lower())[:30]
        foto(slug + "-a-medio", {"x": cx, "y": cy, "z": zf * 30, "t": 52, "h": 0}, 4000)
        foto(slug + "-b-max", {"x": cx, "y": cy, "z": zf * 110, "t": 55, "h": 0}, 4000)
        hi = pg.evaluate("(()=>{const r=window.AtlasRelevo;return r.details().filter(D=>D.loaded).map(D=>D.name)})()")
        foto(slug + "-c-max-de-cima", {"x": cx, "y": cy, "z": zf * 110, "t": 0, "h": 0})
        print("ok", slug, hi); sys.stdout.flush()
    # vistas de perto das novidades
    for nome, x, y, z, t, h in [("x-pantanos-medio", 602.2, 482.4, 30, 52, 0), ("x-pantanos-perto", 600.4, 480.2, 90, 50, 30),
                                ("x-trolls-medio", 376.0, 256.0, 30, 52, 0), ("x-trolls-clareira", 379.6, 251.4, 110, 50, 0),
                                ("x-ultima-ponte", 373.8, 263.6, 110, 50, 0), ("x-osgiliath", 583.3, 578.8, 60, 50, 0),
                                ("x-osgiliath-perto", 583.3, 578.8, 110, 50, 300), ("x-farois", 525.0, 566.0, 14, 48, 0),
                                ("x-farol-perto", 519.0, 569.0, 14, 60, 0), ("x-erebor-max", 0, 0, 110, 55, 0),
                                ("x-erebor-pino", 0, 0, 110, 55, 0), ("x-moria-portas", 0, 0, 110, 55, 0),
                                ("x-novos-nomes-sul", 540.0, 450.0, 7, 48, 0), ("x-novos-nomes-norte", 470.0, 260.0, 4, 48, 0)]:
        if nome == "x-erebor-pino": x, y = pg.evaluate("AtlasMapa3D.P.Erebor")
        if nome == "x-moria-portas": x, y = pg.evaluate("AtlasMapa3D.P.PortasDurin")
        if nome == "x-erebor-max":
            r = [d for d in dets if "Erebor" in d["name"]][0]["rect"]; x, y = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        if nome == "x-pelargir-margem":
            r = [d for d in dets if "Pelargir" in d["name"]][0]["rect"]; x, y = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        foto(nome, {"x": x, "y": y, "z": zf * z, "t": t, "h": h}, 4000)
    info["erros"] = erros[:20]
    (SAIDA / "info.json").write_text(json.dumps(info, ensure_ascii=False, indent=1))
    nav.close()
