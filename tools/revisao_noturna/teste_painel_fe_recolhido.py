"""Cabeçalho compacto e explicação acessível ao toque no leitor de Fé."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
P=Path(__file__).resolve().parents[2]/'index.html'
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (360,400):
        ctx=browser.new_context(viewport={'width':width,'height':800},is_mobile=True,has_touch=True,service_workers='block')
        ctx.route('http*://**/*',lambda r:r.abort())
        page=ctx.new_page();errs=[]
        page.on('pageerror',lambda err:errs.append(str(err)))
        page.goto(P.as_uri(),wait_until='load',timeout=180000)
        page.evaluate("AtlasFe.open('')")
        details=page.locator('#atlasFeAbout')
        line=page.locator('#atlasFeIntro')
        full=details.locator('p')
        expect(line).to_contain_text('Estudos independentes sobre Tolkien')
        expect(line).to_contain_text('Os estudos contêm spoilers.')
        expect(full).not_to_be_visible()
        details.locator('summary').tap()
        expect(full).to_be_visible()
        expect(full).to_contain_text('Cultura nerd')
        expect(full).to_contain_text('Padre Paulo Ricardo')
        expect(full).to_contain_text('Vaticano em 1995')
        details.locator('summary').tap()
        expect(full).not_to_be_visible()
        details.locator('summary').tap()
        page.evaluate("AtlasFe.abrirEstudo('eru')")
        expect(page.locator('#afReaderText')).to_have_attribute('data-study','eru')
        expect(full).not_to_be_visible()
        details.locator('summary').tap()
        expect(full).to_be_visible()
        page.locator('#atlasFeClose').click()
        page.evaluate("AtlasFe.open('')")
        expect(full).not_to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth')<=width+1
        assert not errs,errs
        ctx.close()
        print(f'OK — {width}px: cabeçalho compacto, expandir/recolher ao toque, abertura de ficha e reabertura sem repetição.')
    browser.close()
