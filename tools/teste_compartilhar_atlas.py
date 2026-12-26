"""Testa o botão nas dimensões de celular e computador, sem enviar mensagens."""
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = "https://jiomavj-tech.github.io/atlas-terra-media/"
FILE = Path("index.html").resolve().as_uri()

with sync_playwright() as p:
    browser = p.chromium.launch()
    for width in (360, 400, 1280):
        pg = browser.new_page(viewport={"width": width, "height": 800})
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.add_init_script("""(()=>{
            window.shareCalls=[];window.copied=[];window.prompts=[];
            window.prompt=(title, value)=>{window.prompts.push(value);return null};
            Object.defineProperty(navigator,'share',{configurable:true,value:async data=>window.shareCalls.push(data)});
            Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async url=>window.copied.push(url)}});
        })()""")
        pg.goto(FILE)
        pg.wait_for_timeout(1500)
        home = pg.locator("#atlasShareHome")
        assert home.is_visible(), width
        assert home.bounding_box()["width"] >= 48
        home.click()
        assert pg.evaluate("shareCalls.length") == 1
        assert pg.evaluate("shareCalls[0].url") == URL
        assert pg.evaluate("shareCalls[0].title") == "Atlas da Terra-média"
        assert pg.evaluate("document.documentElement.scrollWidth") <= width+1
        pg.evaluate("()=>{Object.defineProperty(navigator,'share',{configurable:true,value:async()=>{throw new DOMException('cancelou','AbortError')}})}")
        home.click()
        pg.wait_for_timeout(100)
        assert pg.evaluate("copied.length+prompts.length") == 0
        pg.evaluate("()=>{Object.defineProperty(navigator,'share',{configurable:true,value:undefined})}")
        home.click()
        pg.wait_for_timeout(100)
        assert pg.evaluate("copied[0]") == URL
        assert pg.locator("#atlasShareFeedback").inner_text() == "Link do Atlas copiado!"
        pg.evaluate("()=>{Object.defineProperty(navigator,'clipboard',{configurable:true,value:undefined})}")
        home.click()
        assert pg.evaluate("prompts[0]") == URL
        pg.evaluate("()=>{const s=document.getElementById('atlasUxSelect');s.value='atlas-portraits';s.dispatchEvent(new Event('change'))}")
        pg.wait_for_timeout(400)
        top = pg.locator("#atlasShareTop")
        assert not home.is_visible()
        assert top.is_visible()
        assert top.bounding_box()["width"] >= 48
        assert top.bounding_box()["x"] + top.bounding_box()["width"] <= width
        assert pg.evaluate("document.documentElement.scrollWidth") <= width+1
        pg.evaluate("()=>{Object.defineProperty(navigator,'share',{configurable:true,value:async data=>window.shareCalls.push(data)})}")
        top.click()
        assert pg.evaluate("shareCalls.at(-1).url") == URL + "#atlas-portraits"  # v12.55: manda a tela aberta
        assert pg.evaluate("AtlasFe.studyCount") == 229
        assert not errors, errors
        print(f"OK — {width}px: botão, compartilhar, cancelar, copiar, fallback e navegação.")
        pg.close()
    browser.close()
