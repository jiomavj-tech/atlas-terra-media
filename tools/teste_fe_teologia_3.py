"""Validação dos 90 novos ensaios de cultura/filmes e alertas de escopo."""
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
ids={r[0] for r in rows}
assert len(ids)>=207 and ids<=essays.keys()
assert len([i for i in ids if i.startswith('vatican-film-')])==45
assert len([i for i in ids if i.startswith(('nerd-','pop-'))])==45
by={r[0]:r for r in rows}
assert '2002' in by['nerd-chesterton'][5]
assert 'não confirma' in by['nerd-justiceiro'][5]
assert 'motivação única não confirmada' in classes['nerd-nintendo-cruzes']
assert all('não equivale a aprovação integral' in classes[i] for i in ids if i.startswith('vatican-film-'))
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(viewport={'width':400,'height':800},is_mobile=True,has_touch=True)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((ROOT/'index.html').as_uri())
    page.wait_for_function(f'() => window.AtlasFe && AtlasFe.expandedCount >= {len(essays)}')
    for id in sorted(i for i in ids if i.startswith(('vatican-film-','nerd-','pop-'))):
        page.evaluate('(id)=>AtlasFe.abrirEstudo(id)',id)
        reader=page.locator('#afReaderText')
        assert reader.get_attribute('data-study')==id
        for title,_ in essays[id]:
            assert reader.get_by_text(title,exact=True).count()>=1
        assert classes[id] in reader.inner_text()
        if id.startswith('vatican-film-'):
            hrefs=reader.locator('a').evaluate_all('ls=>ls.map(a=>a.href)')
            assert any('inter-mirifica_po.html' in u for u in hrefs)
            assert any('communio_po.html' in u for u in hrefs)
        assert page.evaluate('document.documentElement.scrollWidth')<=410
        page.locator('#afBack').click()
    assert not errors,errors
    browser.close()
print('OK: 90 estudos de cultura/cinema aprofundados, classificação preservada e fontes de discernimento.')

