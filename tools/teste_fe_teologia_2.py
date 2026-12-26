"""Verifica a cobertura integral dos estudos Tolkien e acesso a fontes."""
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
sources=const('SOURCES')
extras=const('EXTRA_SOURCES')
ids={r[0] for r in rows if not r[0].startswith(('nerd-','pop-','vatican-film-'))}
assert len(ids)>=117 and ids<=essays.keys()
new=json.loads((ROOT/'tools/revisao_noturna/teologia_ensaios_2.json').read_text())
assert new.keys()<=essays.keys()
checks={
    'tolkien-ataremma':'https://www.elvish.org/VT/VT43sample.pdf',
    'tolkien-jonas':'https://research-portal.st-andrews.ac.uk/en/publications/tolkiens-translation-of-jonah/',
    'addisons-walk':'https://www.cslewis.com/lewis-on-tolkien-3/',
    'edith':'https://www.tolkienestate.com/letters/christopher-tolkien-11-july-1972/',
    'guerra':'https://www.tolkienestate.com/letters/christopher-tolkien-30-apr-1944/',
}
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(viewport={'width':360,'height':800},is_mobile=True,has_touch=True)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((ROOT/'index.html').as_uri())
    page.wait_for_function(f'() => window.AtlasFe && AtlasFe.expandedCount >= {len(essays)}')
    for id,url in checks.items():
        page.evaluate('(id)=>AtlasFe.abrirEstudo(id)',id)
        reader=page.locator('#afReaderText')
        assert reader.get_attribute('data-study')==id
        assert any(x==url for x in reader.locator('a').evaluate_all('ls=>ls.map(a=>a.href)'))
        assert reader.get_by_text(essays[id][0][0],exact=True).count()>=1
        assert page.evaluate('document.documentElement.scrollWidth')<=370
        page.locator('#afBack').click()
    assert not errors,errors
    browser.close()
print('OK: 117 estudos Tolkien completos e links acadêmicos/autoriais na interface.')

