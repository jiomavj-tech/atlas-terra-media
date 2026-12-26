"""Trilhas temáticas: cobertura completa, abertura do leitor e retorno no Android."""
from pathlib import Path
import json,re
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent.parent
data=json.loads((ROOT/'tools/revisao_noturna/teologia_trilhas.json').read_text())
text=(ROOT/'index.html').read_text()
seg=text[text.index('<script id="atlas-fe-script">'):]
rows=json.JSONDecoder().raw_decode(seg[re.search(r'const DATA\s*=\s*',seg).end():])[0]
ids={r[0] for r in rows}
assert {i for t in data for i in t['ids']}==ids
assert len({t['id'] for t in data})==len(data)
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (360,400):
        page=browser.new_page(viewport={'width':width,'height':800},is_mobile=True,has_touch=True)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((ROOT/'index.html').as_uri())
        page.wait_for_function('() => window.AtlasFeTrilhas && AtlasFeTrilhas.coverage === '+str(len(ids)))
        page.evaluate("AtlasFe.open('')")
        details=page.locator('#atlasFeTrailPanel')
        assert details.get_attribute('open') is None
        page.locator('#atlasFeTrailPanel summary').click()
        assert details.evaluate('(e)=>e.open')
        first=data[0]
        page.locator('#atlasFeTrailSelect').select_option(first['id'])
        button=page.locator('#atlasFeTrailSteps [data-fe-trail-study="'+first['ids'][0]+'"]')
        button.click()
        page.locator('#afMarcaConcluido').check()
        page.locator('#afBack').click()
        assert '✓ Concluído' in button.inner_text()
        assert '1 concluídos' in page.locator('#atlasFeTrailCount').inner_text()
        button.click()
        page.locator('#afMarcaConcluido').uncheck()
        page.locator('#afBack').click()
        assert '✓ Concluído' not in button.inner_text()
        assert '0 concluídos' in page.locator('#atlasFeTrailCount').inner_text()
        for t in data:
            page.locator('#atlasFeTrailSelect').select_option(t['id'])
            shown=page.locator('#atlasFeTrailSteps [data-fe-trail-study]').evaluate_all("aa=>aa.map(a=>a.dataset.feTrailStudy)")
            assert shown==t['ids'],t['id']
            assert page.locator('#atlasFeTrailDescription h3').inner_text()==t['title']
            hrefs=page.locator('#atlasFeTrailReferences a').evaluate_all('aa=>aa.map(a=>a.href)')
            assert hrefs==[url for _,url in t['references']]
            if width==400 or t['id'] in ('introducao','maria','cinema-religiao'):
                for id in [t['ids'][0],t['ids'][-1]]:
                    page.locator('#atlasFeTrailSteps [data-fe-trail-study="'+id+'"]').click()
                    assert page.locator('#afReaderText').get_attribute('data-study')==id,(t['id'],id)
                    page.locator('#afBack').click()
                    assert details.evaluate('(e)=>e.open')
                    assert page.locator('#atlasFeTrailSelect').input_value()==t['id']
            assert page.evaluate('document.documentElement.scrollWidth')<=width+10
        page.close()
    assert not errors,errors
    browser.close()
print(f'OK: {len(data)} trilhas, cobertura de {len(ids)} fichas, sequência, fontes e retorno em 360/400 px.')

