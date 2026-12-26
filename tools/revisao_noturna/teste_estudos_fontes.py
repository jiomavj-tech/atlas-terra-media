"""Verifica os links diretos das 12 referências antigas e abertura real dos destinos."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
FILE=(Path(__file__).resolve().parents[2]/'index.html').as_uri()
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (360,400):
        ctx=browser.new_context(viewport={'width':width,'height':800})
        ctx.route('http*://**/*',lambda r:r.abort())
        pg=ctx.new_page();errors=[]
        pg.on('pageerror',lambda e:errors.append(str(e)))
        pg.goto(FILE+'#fontes-tolkien',wait_until='load',timeout=180000)
        grid=pg.locator('#sourceGrid')
        grid.wait_for()
        assert grid.locator('article').count()==12
        assert grid.locator('a[href^="https://tolkiengateway.net/wiki/"]').count()==13
        assert grid.locator('a[href^="https://www.google.com/search"]').count()==12
        assert pg.evaluate('document.documentElement.scrollWidth')<=width+1
        pg.locator('#sourceSearch').fill('Bilbo')
        card=grid.locator('article',has=pg.get_by_role('heading',name='A jornada de Bilbo',exact=True))
        assert card.locator('a[href="https://tolkiengateway.net/wiki/Quest_of_erebor"]').is_visible()
        card.get_by_role('button',name='Abrir Teia (spoilers)',exact=True).click()
        expect(pg.locator('body')).to_have_attribute('data-view','teia-viva',timeout=15000)
        pg.goto(FILE+'#fontes-tolkien',wait_until='load',timeout=180000)
        pg.locator('#sourceSearch').fill('Cronologia das Eras')
        grid.get_by_role('button',name='Abrir História (spoilers)').click()
        expect(pg.locator('body')).to_have_attribute('data-view','cronologia',timeout=15000)
        assert not errors,errors
        print(f'OK — {width}px: fontes antigas com links temáticos, busca, Teia e História')
        ctx.close()
    browser.close()
