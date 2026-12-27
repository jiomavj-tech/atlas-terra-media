"""Pesquisa brasileira: busca, links, fontes nas fichas e proteção."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
P=Path(__file__).resolve().parents[2]/'index.html'
D=json.loads(Path(__file__).with_name('pesquisas_brasileiras.json').read_text())
with sync_playwright() as p:
 b=p.chromium.launch()
 for w in (360,400):
  ctx=b.new_context(viewport={'width':w,'height':800},service_workers='block')
  ctx.route('http*://**/*',lambda r:r.abort())
  pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto(P.as_uri()+'#atlasFontes',wait_until='load',timeout=180000)
  root=pg.locator('#atlasPesquisasBR')
  expect(root.locator(':scope > summary')).to_be_visible()
  root.locator(':scope > summary').click()
  assert root.locator('.apbr-card').count()==11
  q=root.locator('#apbrBusca')
  q.fill('Thais de Matos Barbosa')
  card=root.locator('[data-apbr-id="br-galadriel"]')
  expect(card).to_be_visible()
  expect(root.locator('#apbrContagem')).to_have_text('1 de 11 pesquisas')
  q.fill('zzzz inexistente');expect(root.locator('#apbrContagem')).to_have_text('0 de 11 pesquisas')
  q.fill('')
  for d in D:
   card=root.locator('[data-apbr-id="'+d['id']+'"]')
   group=card.locator('xpath=..')
   if group.get_attribute('open') is None:group.locator(':scope > summary').click()
   expect(card.locator('h4')).to_have_text(d['titulo'])
   assert card.locator('a[href="'+d['url']+'"]').count()==1
   crit=card.locator('.apbr-roteiro');assert crit.get_attribute('open') is None
   crit.locator('summary').click();expect(crit).to_contain_text(d['percurso']);expect(crit).to_contain_text(d['criterio'])
   crit.locator('summary').click();assert crit.get_attribute('open') is None
   inner=card.locator('details:not(.apbr-roteiro)');inner.locator('summary').click()
   for id in d['ids']:
    pg.evaluate('id=>AtlasFe.abrirEstudo(id)',id)
    expect(pg.locator('#afReaderText a[href="'+d['url']+'"]')).to_be_visible()
    pg.locator('#atlasFeClose').click()
   card.locator('[data-apbr-estudo="'+d['ids'][0]+'"]').click()
   expect(pg.locator('#afReaderText')).to_have_attribute('data-study',d['ids'][0])
   pg.locator('#atlasFeClose').click()
   inner.locator('summary').click()
  pg.evaluate("AtlasLeitura.set('hobbit:1')")
  q.fill('Thais de Matos Barbosa')
  card=root.locator('[data-apbr-id="br-galadriel"]')
  card.locator('details:not(.apbr-roteiro) > summary').click()
  dialogs=[]
  def no(dialog):dialogs.append(dialog.message);dialog.dismiss()
  pg.on('dialog',no)
  card.locator('[data-apbr-estudo="galadriel"]').click()
  expect(pg.locator('#atlasFeDialog')).not_to_be_visible()
  assert dialogs and 'acontecimentos' in dialogs[-1]
  assert pg.evaluate('document.documentElement.scrollWidth')<=w+1
  assert not errs,errs
  ctx.close()
  print(f'OK — {w}px: pesquisa, 11 publicações, 54 ligações, navegação e proteção.')
 b.close()
