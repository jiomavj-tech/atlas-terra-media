"""Contos Inacabados: 4 partes, 14 capítulos, 20 fichas, links e nomes literários."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
FILE=(Path(__file__).resolve().parents[2]/'index.html').as_uri()
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (360,400):
        ctx=browser.new_context(viewport={'width':width,'height':800})
        ctx.route('http*://**/*',lambda r:r.abort())
        pg=ctx.new_page();errors=[]
        pg.on('pageerror',lambda e:errors.append(str(e)))
        pg.goto(FILE+'#fontes-tolkien',wait_until='load',timeout=180000)
        pg.get_by_role('tab',name='Contos Inacabados',exact=True).click()
        expect(pg.locator('body')).to_have_attribute('data-view','atlas-contos-inacabados',timeout=15000)
        sec=pg.locator('#atlas-contos-inacabados')
        grid=sec.locator('#ciGrid')
        grid.wait_for()
        assert grid.locator('article').count()==20
        assert grid.locator('a',has_text='Consulta do capítulo').count()==20
        assert len(set(grid.locator('a',has_text='Consulta do capítulo').evaluate_all("(els)=>els.map(e=>e.href)")))==14
        assert grid.locator('.ci-referencias a').count()==24
        assert sec.locator('a[href^="https://www.tolkienestate.com/writing/christopher-tolkien-unfinished-tales"]').count()==1
        pg.locator('#ciSearch').fill('Cirith Ninniach')
        expect(grid.locator('article')).to_have_count(1)
        assert grid.get_by_role('heading',name='O caminho por Cirith Ninniach').is_visible()
        assert grid.locator('a[href^="https://www.eldamo.org/"]').count()==1
        pg.locator('#ciSearch').fill('Túrin e a família')
        # Não dirigir 'Morwen' ao personagem homônimo de jogo.
        expect(grid.locator('button[title="Abrir ficha de Morwen Eledhwen"]')).to_have_count(1)
        assert grid.locator('button[title*="Third Age"]').count()==0
        pg.locator('#ciSearch').fill('Celebrimbor e Eregion')
        assert grid.get_by_text('Celebrimbor · ',exact=True).count()==1
        assert grid.get_by_role('button',name='Celebrimbor').count()==0
        pg.locator('#ciSearch').fill('')
        pg.locator('#ciEra').select_option('Segunda Era')
        expect(grid.locator('article')).to_have_count(7)
        pg.locator('#ciStatus').select_option('Versões divergentes')
        expect(grid.locator('article')).to_have_count(2)
        assert pg.evaluate('document.documentElement.scrollWidth')<=width+1
        # Endereço direto quando recarregado deve abrir realmente a seção.
        pg.goto(FILE+'#atlas-contos-inacabados',wait_until='load',timeout=180000)
        expect(pg.locator('body')).to_have_attribute('data-view','atlas-contos-inacabados',timeout=15000)
        sec.wait_for(state='visible')
        assert not errors,errors
        print(f"OK — {width}px: 20 fichas, 14 capítulos, links diretos, aliases, filtros e aba própria")
        ctx.close()
    browser.close()
