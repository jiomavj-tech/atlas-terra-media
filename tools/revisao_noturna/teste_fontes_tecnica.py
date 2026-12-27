"""Prova documentos do Magistério, aula relacionada e fontes de cada ficha."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright,expect
B=Path(__file__).resolve().parent;URL=(B.parents[1]/'index.html').as_uri()
D=json.loads((B/'fontes_tecnica.json').read_text())
with sync_playwright() as p:
 browser=p.chromium.launch()
 for w in (360,400):
  ctx=browser.new_context(viewport={'width':w,'height':800},service_workers='block');ctx.route('http*://**/*',lambda r:r.abort())
  pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto(URL+'#atlasFontes',wait_until='load',timeout=180000)
  box=pg.locator('#atlasFontesCatolicas')
  assert box.locator('article').count()==32
  for r in D:
   card=box.locator('[data-fonte-catolica="'+r['id']+'"]');group=card.locator('xpath=..')
   if group.get_attribute('open') is None:group.locator('summary').click()
   expect(card.locator('h4')).to_have_text(r['titulo'])
   assert card.locator('a[href="'+r['url']+'"]').count()==1
   if r.get('pdf'):assert card.locator('a[href="'+r['pdf']+'"]').count()==1
   for id in r['ids']:
    pg.evaluate('id=>AtlasFe.abrirEstudo(id)',id)
    a=pg.locator('#afReaderText a').filter(has_text=r['titulo']+' — consulta católica complementar')
    expect(a).to_be_visible();expect(a).to_have_attribute('href',r['url'])
    pg.locator('#atlasFeClose').click()
  courses=pg.locator('#atlasCursosPPR')
  courses.locator(':scope > summary').click()
  card=courses.locator('[data-appr-id="imm-06"]');card.locator('xpath=..').locator(':scope > summary').click()
  a=card.get_by_role('link',name='Documento original discutido: radiomensagem de Natal de 1953 (Santa Sé, espanhol) ↗')
  expect(a).to_be_visible();expect(a).to_have_attribute('href',D[0]['url'])
  assert pg.evaluate('document.documentElement.scrollWidth')<=w+1
  assert not errors,errors
  print(f'OK {w}px: três documentos oficiais, 18 relações, fonte direta da aula de Pio XII.')
  ctx.close()
 browser.close()
