"""O nome da área é claro e continua filtrando os estudos de filologia."""
from pathlib import Path
import json,re
from playwright.sync_api import sync_playwright,expect
P=Path(__file__).resolve().parents[2]/'index.html'
s=P.read_text(encoding='utf-8')
f=s[s.index('<script id="atlas-fe-script">'):]
data=json.JSONDecoder().raw_decode(f[re.search(r'const DATA\s*=\s*',f).end():])[0]
n=sum(row[1]=='Filologia' for row in data)
assert n==14
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width in (360,400):
        ctx=browser.new_context(viewport={'width':width,'height':800},is_mobile=True,has_touch=True,service_workers='block')
        ctx.route('http*://**/*',lambda r:r.abort())
        page=ctx.new_page()
        errs=[]
        page.on('pageerror',lambda err:errs.append(str(err)))
        page.goto(P.as_uri(),wait_until='load',timeout=180000)
        page.evaluate("AtlasFe.open('')")
        sel=page.locator('#atlasFeFilter')
        expect(sel.locator('option[value="Filologia"]')).to_have_text('Línguas e textos (Filologia)')
        sel.select_option(label='Línguas e textos (Filologia)')
        expect(page.locator('#atlasFeCount')).to_have_text(f'{n} estudos de {len(data)}')
        assert not errs,errs
        ctx.close()
        print(f'OK — {width}px: rótulo claro, {n} registros corretos, offline.')
    browser.close()
