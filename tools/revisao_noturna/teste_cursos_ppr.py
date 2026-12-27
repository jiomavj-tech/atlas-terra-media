"""Índice de aulas, exercícios originais, links e proteção de leitura."""
from pathlib import Path
import runpy
from playwright.sync_api import sync_playwright,expect
B=Path(__file__).resolve().parent;P=B.parents[1]/'index.html'
D=runpy.run_path(str(B/'cursos_ppr_dados.py'))
with sync_playwright() as p:
 browser=p.chromium.launch()
 for width in (360,400):
  ctx=browser.new_context(viewport={'width':width,'height':800},service_workers='block')
  ctx.route('http*://**/*',lambda r:r.abort())
  pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto(P.as_uri()+'#atlasFontes',wait_until='load',timeout=180000)
  root=pg.locator('#atlasCursosPPR');expect(root.locator(':scope > summary')).to_be_visible()
  assert root.get_attribute('open') is None
  root.locator(':scope > summary').click()
  assert root.locator('article').count()==18
  assert root.locator('.appr-curso').count()==2
  q=root.locator('#apprBusca');q.fill('númenor')
  card=root.locator('[data-appr-id="imm-04"]');expect(card).to_be_visible()
  q.fill('impossível localizáá');expect(root.locator('#apprContagem')).to_have_text('0 de 18 aulas')
  q.fill('') 
  for c,title,url in D['COURSES']:
   assert root.locator('a[href="'+url+'"]').count()==1
  for r in D['ROWS']:
   card=root.locator('[data-appr-id="'+r['id']+'"]')
   group=card.locator('xpath=..')
   if group.get_attribute('open') is None:group.locator(':scope > summary').click()
   expect(card.locator('h4')).to_have_text(f'{r["numero"]:02d}. {r["titulo"]}')
   assert card.locator('a[href="'+r['url']+'"]').count()==1
   expect(card).to_contain_text('Acesso livre na origem' if r['livre'] else 'Conteúdo exclusivo para alunos')
   card.locator('details summary').click()
   expect(card).to_contain_text(r['atividade'])
   assert card.locator('button').count()==len(r['ids'])
   for id in r['ids']:
    pg.evaluate('id=>AtlasFe.abrirEstudo(id)',id)
    a=pg.locator('#afReaderText a').filter(has_text='Padre Paulo Ricardo — '+r['titulo']+' · '+r['tema'])
    expect(a).to_be_visible();expect(a).to_have_attribute('href',r['url'])
    pg.locator('#atlasFeClose').click()
   card.locator('[data-appr-estudo="'+r['ids'][0]+'"]').click()
   expect(pg.locator('#afReaderText')).to_have_attribute('data-study',r['ids'][0])
   pg.locator('#atlasFeClose').click()
   card.locator('details summary').click()
  pg.evaluate("AtlasLeitura.set('hobbit:1')")
  card=root.locator('[data-appr-id="imm-04"]');card.locator('details summary').click()
  dialogs=[]
  def no(d):dialogs.append(d.message);d.dismiss()
  pg.on('dialog',no);card.locator('[data-appr-estudo="numenor"]').click()
  expect(pg.locator('#atlasFeDialog')).not_to_be_visible()
  assert dialogs and 'acontecimentos' in dialogs[-1]
  assert pg.evaluate('document.documentElement.scrollWidth')<=width+1
  assert not errs,errs
  print(f'OK — {width}px: 18 aulas, 54 ligações, acesso oficial, exercícios, busca, navegação e proteção.')
  ctx.close()
 browser.close()
