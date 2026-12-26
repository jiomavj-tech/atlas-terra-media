"""Biblioteca completa, progresso e PDF particular (sem rede) em 360/400 px."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

FILE=Path('index.html').resolve().as_uri()
records=json.loads(Path('tools/biblioteca/principais.json').read_text())+json.loads(Path('tools/biblioteca/history.json').read_text())
assert len(records)==29 and len({r['id'] for r in records})==29
# Documento artificial, somente para verificar bytes locais; nenhum livro de Tolkien.
pdf=b'%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n'
with sync_playwright() as p:
 browser=p.chromium.launch()
 for width in (360,400):
  context=browser.new_context(viewport={'width':width,'height':800})
  external=[]
  context.route('http*://**/*',lambda r:(external.append(r.request.url),r.abort()))
  pg=context.new_page();errors=[]
  pg.on('pageerror',lambda e:errors.append(str(e)))
  pg.goto(FILE+'#obras',wait_until='load',timeout=180000)
  search=pg.locator('#worksSearch');kind=pg.locator('#worksKind');group=pg.locator('#worksGroup');lst=pg.locator('#worksList');detail=pg.locator('#worksDetail')
  kind.select_option('Livro')
  assert lst.locator('button').count()==48
  group.select_option('A História da Terra-média')
  assert lst.locator('button').count()==13 # 12 títulos e índice
  lst.get_by_role('button',name='A História da Terra-média',exact=False).first.click()
  assert detail.get_by_text('0 de 12 volumes marcados como lidos neste aparelho.').count()==1
  for rec in records:
   group.select_option('all')
   search.fill(rec['title'] if rec['id']!='unfinished' else 'Contos Inacabados')
   assert lst.locator('button').count()>=1,rec['id']
   # Busca ignora acentos; alguns títulos podem ter mais de uma ocorrência.
   title=rec['title']
   if rec['id']=='unfinished':title='Contos Inacabados'
   btn=lst.get_by_role('button',name=title,exact=False).first
   btn.click()
   assert detail.locator('a[href="'+rec['url']+'"]').count()>=1,rec['id']
   if rec.get('digital'): assert detail.locator('a[href="'+rec['digital']+'"]').count()>=1,rec['id']
   assert detail.locator('#worksPDFFile').count()==1,rec['id']
  search.fill('Tom Bombadil');lst.get_by_role('button',name='As Aventuras de Tom Bombadil',exact=False).click()
  pg.locator('#worksPDFStatus').filter(has_text='Nenhum PDF guardado neste aparelho.').wait_for()
  pg.locator('#worksReadStatus').select_option('lendo')
  pg.locator('#worksReadPage').fill('12');pg.locator('#worksReadPage').dispatch_event('change')
  assert 'Progresso salvo' in pg.locator('#worksReadFeedback').inner_text()
  pg.locator('#worksPDFFile').set_input_files({'name':'teste.pdf','mimeType':'application/pdf','buffer':pdf})
  pg.locator('#worksPDFOpen').wait_for()
  assert 'teste.pdf' in pg.locator('#worksPDFStatus').inner_text()
  assert pg.locator('#worksPDFOpen').get_attribute('href').startswith('blob:')
  # Validar os bytes persistidos por leitura local sem publicar nem servir o arquivo.
  got=pg.evaluate("""async () => new Promise((resolve,reject)=>{const req=indexedDB.open('AtlasBibliotecaPDF',1);req.onsuccess=()=>{const db=req.result,r=db.transaction('livros').objectStore('livros').get('bombadilbook');r.onsuccess=async()=>{const bytes=[...new Uint8Array(await r.result.blob.arrayBuffer())];db.close();resolve(bytes)};r.onerror=()=>reject(r.error)};req.onerror=()=>reject(req.error)})""")
  assert bytes(got)==pdf
  pg.reload(wait_until='load',timeout=180000)
  kind.select_option('Livro');search.fill('Tom Bombadil');lst.get_by_role('button',name='As Aventuras de Tom Bombadil',exact=False).click()
  pg.locator('#worksPDFOpen').wait_for()
  assert pg.locator('#worksReadStatus').input_value()=='lendo'
  assert pg.locator('#worksReadPage').input_value()=='12'
  search.fill('Contos Inacabados');lst.get_by_role('button',name='Contos Inacabados',exact=False).first.click()
  pg.locator('#worksPDFStatus').filter(has_text='Nenhum PDF guardado neste aparelho.').wait_for()
  assert pg.locator('#worksReadStatus').input_value()=='nao-lido'
  search.fill('Tom Bombadil');lst.get_by_role('button',name='As Aventuras de Tom Bombadil',exact=False).click()
  pg.locator('#worksPDFOpen').wait_for()
  pg.locator('#worksPDFFile').set_input_files({'name':'nao.pdf','mimeType':'application/pdf','buffer':b'nao pdf'})
  pg.locator('#worksPDFStatus').filter(has_text='Arquivo inválido').wait_for()
  assert pg.locator('#worksPDFOpen').get_attribute('href').startswith('blob:')
  pg.once('dialog',lambda d:d.accept())
  pg.get_by_role('button',name='Remover cópia local').click()
  pg.locator('#worksPDFStatus').filter(has_text='Nenhum PDF guardado neste aparelho.').wait_for()
  # A busca única encontra os volumes que não existiam na Teia.
  pg.goto(FILE+'#atlas-home',wait_until='load',timeout=180000)
  pg.locator('#atlasV50HomeSearch').fill('A Guerra das Joias')
  pg.locator('#atlasBusca').get_by_role('button',name='A Guerra das Joias A História da Terra-média',exact=True).wait_for()
  pg.locator('#atlasBusca').get_by_role('button',name='A Guerra das Joias A História da Terra-média',exact=True).click()
  assert detail.get_by_role('heading',name='A Guerra das Joias',exact=True).is_visible()
  assert pg.evaluate('document.documentElement.scrollWidth') <= width+1
  assert not errors,errors
  # O navegador jamais fez requisição HTTP para os PDFs particulares.
  assert all('teste.pdf' not in url and 'nao.pdf' not in url for url in external)
  print(f'OK — {width}px: 29 fichas de obras e volumes, índice, links oficiais, busca, progresso, PDF local persistente e remoção.')
  context.close()
 browser.close()
