"""Só diagnóstico (não vai para o app): fotografa vistas do mapa 3D listadas em tools/fotos_vistas.json,
como um celular vê, servido por http. Fotos em fotos-mapa/."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

SAIDA = Path("fotos-mapa"); SAIDA.mkdir(exist_ok=True)
VISTAS = json.loads(Path("tools/fotos_vistas.json").read_text())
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
    zf = pg.evaluate("AtlasMapa3D.zFit()")
    stage = pg.locator("#m3Stage")
    stage.click(position={"x": 30, "y": 400})
    for v in VISTAS:
        if v.get("globo"):
            pg.evaluate("window.AtlasArdaGo&&window.AtlasArdaGo.fromME()"); pg.wait_for_timeout(6000)
            if v.get("arda"): pg.evaluate("a=>window.AtlasArda.set(a[0],a[1],a[2])", v["arda"]); pg.wait_for_timeout(2500)
            if v.get("girar"): pg.evaluate("(()=>{const b=[...document.querySelectorAll('#arList button')].find(b=>b.textContent===%s);b&&b.click()})()" % json.dumps(v["girar"])); pg.wait_for_timeout(4000)
            pg.locator("#m3Stage").screenshot(path=str(SAIDA / (v["n"] + ".jpg")), type="jpeg", quality=82); print("ok", v["n"]); sys.stdout.flush()
            continue
        if "nomes" in v: pg.evaluate("on=>{const b=document.getElementById('m3Nomes');if(b&&(b.getAttribute('aria-pressed')==='true')!==on)b.click()}", v["nomes"])
        x, y = v["x"], v["y"]
        if isinstance(x, str): x, y = pg.evaluate("AtlasMapa3D.P." + x)
        pg.evaluate("c=>AtlasMapa3D.setCam(c)", {"x": x, "y": y, "z": zf * v["z"], "t": v.get("t", 52), "h": v.get("h", 0)})
        pg.wait_for_timeout(4000)
        pg.evaluate("AtlasMapa3D.render()"); pg.wait_for_timeout(1500); pg.evaluate("AtlasMapa3D.render()"); pg.wait_for_timeout(300)
        stage.screenshot(path=str(SAIDA / (v["n"] + ".jpg")), type="jpeg", quality=82)
        print("ok", v["n"]); sys.stdout.flush()
    (SAIDA / "info.json").write_text(json.dumps({"zFit": zf, "erros": erros[:20]}, ensure_ascii=False, indent=1))
    nav.close()
