"""Testa as 54 fichas, fontes e limites de evidência pelo diálogo real, offline."""
from pathlib import Path
from collections import Counter
import json
import os
from playwright.sync_api import sync_playwright

records=json.loads(Path('tools/linguas_adaptacoes.json').read_text())
expected={r['nome']:r for r in records}
assert len(records)==len(expected)==54
assert all(r['nota'] and r['fontes'] and all(url.startswith('https://') for _,url in r['fontes']) for r in records)
assert Counter(r['categoria'] for r in records)=={'cultura':31,'incerto':11,'fala':2,'sotaque':2,'alias':2,'registro':2,'grafia':1,'lingua':1,'canto':1,'producao':1}
with sync_playwright() as p:
    opts={'executable_path':os.environ['ATLAS_CHROMIUM']} if os.environ.get('ATLAS_CHROMIUM') else {}
    browser=p.chromium.launch(**opts)
    for width in (360,400):
        page=browser.new_page(viewport={'width':width,'height':800})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('http*://**/*',lambda r:r.abort())
        page.goto(Path('index.html').resolve().as_uri())
        page.locator('#atlasLinguasInicio').click()
        dia=page.locator('#atlasLinguas')
        dia.locator('#alTabs').get_by_role('button',name='Personagens',exact=True).click()
        dia.locator('#alPessoasEscopo').select_option('adapt')
        result=dia.locator('#alResultado')
        assert '54 de 190 personagens' in result.inner_text()
        seen=set()
        for pg in range(3):
            cards=result.locator('article.al-entry')
            assert cards.count()==(20 if pg<2 else 14)
            for i in range(cards.count()):
                card=cards.nth(i)
                name=card.locator('h3').inner_text()
                item=expected[name]
                assert name not in seen
                seen.add(name)
                visible=card.inner_text()
                assert item['linguas'] in visible and item['nota'] in visible and item['certeza'] in visible,(name,visible)
                links=card.locator('a').evaluate_all('(e)=>e.map(a=>[a.textContent,a.href])')
                assert links==item['fontes'], (name,links)
                assert 'não auditado' not in visible
            if pg<2: result.get_by_role('button',name='Próxima ›').click()
        assert seen==set(expected)
        for name,value in [('Disa','canto em cena atestado'),('Adar','Quenya'),('Arondir','língua explicitamente identificada'),('Eärien','preparação de produção'),('Seregost','registro não individual')]:
            dia.locator('#alBusca').fill(name)
            assert value in result.inner_text(),name
        dia.locator('#alBusca').fill('')
        dia.locator('#alPessoasEscopo').select_option('livros')
        assert '136 de 190 personagens' in result.inner_text()
        dia.locator('#alBusca').fill('Finrod')
        assert 'Documentado + origem' in result.inner_text()
        assert 'Adaptação —' not in result.inner_text()
        assert page.evaluate("document.querySelector('#atlasLinguas').scrollWidth<=document.querySelector('#atlasLinguas').clientWidth+1")
        assert not errors,errors
        page.close()
        print(f'OK — {width}px offline: 54/54 fichas e links; 136 literárias preservadas; busca e paginação.')
    browser.close()
