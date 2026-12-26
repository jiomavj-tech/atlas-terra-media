"""Referências de correspondência, links legítimos e rótulos explícitos."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from teologia_integrar import getconst
P=Path(__file__).resolve().parents[2]/'index.html'
s=P.read_text(encoding='utf-8')
a=s.index('<script id="atlas-fe-script">');b=s.index('</script>',a);seg=s[a:b]
ids={'carta131','carta212','carta246','teo-carta1971','carta142','carta213','carta320','carta186','carta250','carta156','carta144','carta43'}
ausentes={'carta142','carta213','carta320','carta186','carta250','carta156','carta144'}
rows={r[0]:r for r in getconst(seg,'DATA')[0]}
url='https://books.apple.com/br/book/as-cartas-de-j-r-r-tolkien/id6469051440'
assert len(rows)==229
assert all('cartas-edicao-br-2023' in getconst(seg,'EXTRA_SOURCES')[0][i] for i in ids)
assert all('não inclui esta carta específica' in rows[i][5] for i in ausentes)
assert getconst(s,'BIBLIO_DATAS')[0]['lettersbook'][0]==url
with sync_playwright() as p:
 browser=p.chromium.launch()
 for width in (360,400):
  ctx=browser.new_context(viewport={'width':width,'height':800},service_workers='block')
  ctx.route('http*://**/*',lambda r:r.abort())
  page=ctx.new_page();errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
  page.goto(P.as_uri(),wait_until='load',timeout=180000)
  for id in sorted(ids):
   page.evaluate('id=>AtlasFe.abrirEstudo(id)',id)
   reader=page.locator('#afReaderText')
   expect(reader).to_have_attribute('data-study',id)
   expect(reader.locator(f'a[href="{url}"]')).to_be_visible()
   expect(reader.locator(f'a[href="{url}"]')).to_contain_text('comercial')
   if id in ausentes:expect(reader).to_contain_text('não inclui esta carta específica')
   if id=='carta43':expect(reader).to_contain_text('não reproduz todo o conselho eucarístico')
  page.locator('#atlasFeClose').click()
  page.evaluate("AtlasBiblioteca.abrir('lettersbook')")
  expect(page.locator('#worksDetail').locator(f'a[href="{url}"]')).to_be_visible()
  assert page.evaluate('document.documentElement.scrollWidth')<=width+1
  assert not errs,errs
  ctx.close()
  print(f'OK — {width}px: 12 cartas, edição brasileira comercial, contexto de excertos e catálogo, offline.')
 browser.close()
