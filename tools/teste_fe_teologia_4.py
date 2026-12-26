"""Validação dos novos estudos e da preservação do catálogo anterior."""
from pathlib import Path
import json,re
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
text=(ROOT/'index.html').read_text()
seg=text[text.index('<script id="atlas-fe-script">'):]
def const(n):
    return json.JSONDecoder().raw_decode(seg[re.search(r'const '+n+r'\s*=\s*',seg).end():])[0]
rows=const('DATA')
essays=const('ESSAYS')
classes=const('CLASSIFICATION')
sources=const('SOURCES')
extras=const('EXTRA_SOURCES')
funds=const('FUNDAMENTOS_OFICIAIS')
new=json.loads((ROOT/'tools/revisao_noturna/teologia_novas_fichas.json').read_text())
ids={r[0] for r in rows}
new_ids={n['id'] for n in new}
assert len(new)==22 and len(new_ids)==22 and len(ids)>=229 and new_ids<=ids
assert len(ids)==len(rows) and ids<=essays.keys() and ids<=classes.keys()
assert len([i for i in ids if i.startswith('vatican-film-')])==45
assert len([i for i in ids if i.startswith(('nerd-','pop-'))])==45
for n in new:
    assert n['classification']==classes[n['id']]
    assert n['essay']==essays[n['id']]
    assert all(url.startswith('https://') for _,url in n['sources'])
    if 'CIC' in n['basis']:assert n['id'] in funds
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (360,400):
        page=browser.new_page(viewport={'width':width,'height':800},is_mobile=True,has_touch=True)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((ROOT/'index.html').as_uri())
        page.wait_for_function(f'() => window.AtlasFe && AtlasFe.studyCount === {len(rows)} && AtlasFe.expandedCount === {len(essays)}')
        page.evaluate("AtlasFe.open('')")
        for n in new:
            # Pesquisa real, ficha aberta e fontes verificadas no DOM.
            page.locator('#atlasFeFilter').select_option(label='Todas')
            page.locator('#atlasFeSearch').fill(n['title'])
            target=page.locator('[data-study="'+n['id']+'"]')
            assert target.count()==1,n['id']
            target.click()
            reader=page.locator('#afReaderText')
            assert reader.get_attribute('data-study')==n['id']
            assert n['classification'] in reader.inner_text()
            assert reader.get_by_text(n['essay'][0][0],exact=True).count()>=1
            hrefs=reader.locator('a').evaluate_all('ls=>ls.map(a=>a.href)')
            assert all(url in hrefs for _,url in n['sources']),(n['id'],hrefs)
            assert page.evaluate('document.documentElement.scrollWidth')<=width+10
            page.locator('#afBack').click()
        page.close()
    assert not errors,errors
    browser.close()
print(f'OK: {len(rows)} fichas, 22 pesquisas novas com fontes e três seções, largura 360/400 px.')

