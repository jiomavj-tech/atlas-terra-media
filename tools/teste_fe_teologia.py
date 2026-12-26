"""Teste móvel de referências oficiais e ensaios teológicos preservados."""
from pathlib import Path
import json
import re
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent.parent
html=(ROOT/'index.html').read_text()
seg=html[html.index('<script id="atlas-fe-script">'):]
def const(name):
    return json.JSONDecoder().raw_decode(seg[re.search(r'const '+name+r'\s*=\s*',seg).end():])[0]
rows=const('DATA')
essays=const('ESSAYS')
classes=const('CLASSIFICATION')
refs=const('FUNDAMENTOS_OFICIAIS')
assert len(rows)>=207 and len({r[0] for r in rows})==len(rows)
ids={r[0] for r in rows}
new=json.loads((ROOT/'tools/revisao_noturna/teologia_ensaios.json').read_text())
assert new.keys()<=essays.keys()<=ids
assert ids<=classes.keys()
assert all(r[0] in refs for r in rows if 'CIC' in r[7])
assert all(url.startswith('https://') for ls in refs.values() for _,url in ls)
assert all(len(x)>=2 for x in new.values())
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (360,400):
        page=browser.new_page(viewport={'width':width,'height':800},is_mobile=True,has_touch=True)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto((ROOT/'index.html').as_uri())
        page.wait_for_function('() => window.AtlasFe && AtlasFe.expandedCount >= '+str(len(essays)))
        page.evaluate("AtlasFe.open('')")
        for id in (ids if width==400 else ['eru','fe','varda','lembas','mandos','vatican-film-01','pop-compadecida']):
            page.evaluate('(id)=>AtlasFe.abrirEstudo(id)',id)
            reader=page.locator('#afReaderText')
            assert reader.get_attribute('data-study')==id
            assert classes[id] in reader.inner_text()
            for title,url in refs.get(id,[]):
                matches=reader.locator('.af-fundamentos-oficiais a').filter(has_text=title)
                assert matches.count()==1 and matches.get_attribute('href')==url, (id,title)
            if id in essays:
                for title,_ in essays[id]:
                    assert reader.get_by_text(title,exact=True).count()>=1,(id,title)
            assert page.evaluate('document.documentElement.scrollWidth')<=width+10
            page.locator('#afBack').click()
        page.close()
    assert not errors,errors
    browser.close()
print(f'OK: {len(rows)} fichas, {len(essays)} ensaios, {len(refs)} fichas com referências, interface 360/400 px.')

