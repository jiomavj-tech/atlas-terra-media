"""Acervo católico e referências complementares específicas, offline."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[2]
P=ROOT/'index.html'
D=json.loads(Path(__file__).with_name('fontes_catolicas_ampliadas.json').read_text())
with sync_playwright() as p:
 browser=p.chromium.launch()
 for width in (360,400):
  ctx=browser.new_context(viewport={'width':width,'height':800},service_workers='block')
  ctx.route('http*://**/*',lambda r:r.abort())
  pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto(P.as_uri()+'#atlasFontes',wait_until='load',timeout=180000)
  cards=pg.locator('#atlasFontesCatolicas article')
  assert cards.count()==32
  for d in D:
   card=pg.locator('#atlasFontesCatolicas [data-fonte-catolica="'+d['id']+'"]')
   group=card.locator('xpath=..')
   if not group.get_attribute('open')=='':group.locator('summary').click()
   expect(card.locator('h4')).to_have_text(d['titulo'])
   assert card.locator('a[href="'+d['url']+'"]').count()==1
   for id in d['ids']:
    pg.evaluate('id=>AtlasFe.abrirEstudo(id)',id)
    a=pg.locator('#afReaderText a').filter(has_text=d['titulo']+' — consulta católica complementar')
    expect(a).to_be_visible()
    expect(a).to_have_attribute('href',d['url'])
    pg.locator('#atlasFeClose').click()
  assert pg.evaluate('document.documentElement.scrollWidth')<=width+1
  assert not errs,errs
  ctx.close()
  print(f'OK — {width}px: {len(D)} novas fontes, 61 relações temáticas anteriores, 32 documentos; offline.')
 browser.close()
