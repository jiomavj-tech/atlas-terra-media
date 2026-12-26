"""Links públicos opacos: copiar, recarregar, Voltar, progresso e proteção."""
from pathlib import Path
from functools import partial
import http.server,threading,re
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[2]
PUBLIC='https://jiomavj-tech.github.io/atlas-terra-media/'
class Calado(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
class Servidor(http.server.ThreadingHTTPServer):
 def handle_error(self,*args):pass
srv=Servidor(('127.0.0.1',0),partial(Calado,directory=str(ROOT)))
threading.Thread(target=srv.serve_forever,daemon=True).start()
FILE='http://127.0.0.1:%d/index.html'%srv.server_address[1]
with sync_playwright() as p:
 browser=p.chromium.launch()
 for width in (360,400):
  ctx=browser.new_context(viewport={'width':width,'height':800},service_workers='block')
  ctx.route('http*://**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1:') else r.abort())
  ctx.add_init_script("""(()=>{
    window.copiedStudies=[];window.sharedStudies=[];window.promptsStudies=[];window.confirmStudies=[];
    Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async url=>window.copiedStudies.push(url)}});
    Object.defineProperty(navigator,'share',{configurable:true,value:async d=>window.sharedStudies.push(d)});
    window.prompt=(title,url)=>{window.promptsStudies.push(url);return null};
    window.confirm=msg=>{window.confirmStudies.push(msg);return localStorage.getItem('teste-link-permitir')==='1'};
  })()""")
  errors=[]
  def nova(url):
   pg=ctx.new_page();pg.on('pageerror',lambda e:errors.append(str(e)))
   pg.goto(url,wait_until='load',timeout=180000)
   return pg
  pg=nova(FILE+'#atlas-home')
  pg.locator('#atlasFeAtalho').click()
  pg.locator('#atlasFeResults [data-study="criacao"]').click()
  expect(pg.locator('#afReaderText')).to_have_attribute('data-study','criacao')
  pg.wait_for_function("location.hash.startsWith('#fe/')")
  fehash=pg.evaluate('location.hash')
  assert re.fullmatch(r'#fe/[0-9a-f]{16}',fehash),fehash
  pg.locator('#afReader .atlas-study-share button').click()
  expect(pg.locator('#afReader .atlas-study-share-status')).to_have_text('Link deste estudo copiado.')
  assert pg.evaluate('copiedStudies[0]')==PUBLIC+fehash
  pg.locator('#afMarcaConcluido').check()
  pg.wait_for_function("AtlasFe.concluido('criacao')")
  pg.locator('#afNextStudy').click()
  expect(pg.locator('#afReaderText')).to_have_attribute('data-study','melkor')
  pg.wait_for_function("location.hash!=="+repr(fehash))
  pg.go_back();expect(pg.locator('#afReaderText')).to_have_attribute('data-study','criacao')
  expect(pg.locator('#afMarcaConcluido')).to_be_checked()
  pg.go_back();expect(pg.locator('#atlasFeDialog')).not_to_be_visible()
  expect(pg.locator('body')).to_have_attribute('data-view','atlas-home')
  pg.go_forward();expect(pg.locator('#atlasFeDialog')).to_be_visible()
  expect(pg.locator('#afReaderText')).to_have_attribute('data-study','criacao')
  pg.reload(wait_until='load',timeout=180000)
  expect(pg.locator('#afReader')).to_be_visible()
  expect(pg.locator('#afReaderText')).to_have_attribute('data-study','criacao')
  expect(pg.locator('#afMarcaConcluido')).to_be_checked()
  pg.go_back();expect(pg.locator('#atlasFeDialog')).not_to_be_visible()
  expect(pg.locator('body')).to_have_attribute('data-view','atlas-home')
  # Busca existente abre o cartão e o endereço novo. Nenhum dado local vai no URL.
  pg.locator('#atlasV50HomeSearch').fill('Aplicabilidade não é alegoria obrigatória')
  pg.locator('#atlasBusca h3',has_text='Estudos literários').locator('xpath=following-sibling::div[1]').get_by_role('button',name='Aplicabilidade não é alegoria obrigatória Leitura e linguagem',exact=True).click()
  card=pg.locator('#ael-aplicabilidade')
  expect(card).to_have_attribute('open','')
  pg.wait_for_function("location.hash.startsWith('#estudo/')")
  lithash=pg.evaluate('location.hash')
  assert re.fullmatch(r'#estudo/[0-9a-f]{16}',lithash),lithash
  card.locator('.atlas-study-share button').click()
  assert pg.evaluate('copiedStudies.at(-1)')==PUBLIC+lithash
  card.get_by_role('checkbox').check()
  pg.locator('#atlasShareTop').click()
  assert pg.evaluate('sharedStudies.at(-1).url')==PUBLIC+lithash
  pg.reload(wait_until='load',timeout=180000)
  expect(card).to_have_attribute('open','')
  expect(card.get_by_role('checkbox')).to_be_checked()
  pg.go_back();expect(pg.locator('body')).to_have_attribute('data-view','atlas-home')
  pg.go_forward();expect(card).to_have_attribute('open','')
  # Link aberto por outra pessoa não carrega progresso do remetente.
  independent=browser.new_context(viewport={'width':width,'height':800},service_workers='block')
  independent.route('http*://**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1:') else r.abort())
  outsider=independent.new_page();outsider.on('pageerror',lambda e:errors.append(str(e)))
  outsider.goto(FILE+fehash,wait_until='load',timeout=180000)
  expect(outsider.locator('#afReaderText')).to_have_attribute('data-study','criacao')
  expect(outsider.locator('#afMarcaConcluido')).not_to_be_checked()
  outsider.go_back();expect(outsider.locator('#atlasFeDialog')).not_to_be_visible()
  outsider.goto(FILE+lithash,wait_until='load',timeout=180000)
  expect(outsider.locator('#ael-aplicabilidade')).to_have_attribute('open','')
  expect(outsider.locator('#ael-aplicabilidade').get_by_role('checkbox')).not_to_be_checked()
  assert outsider.evaluate('document.documentElement.scrollWidth')<=width+1
  independent.close()
  # A ficha bibliográfica é compartilhável, mas páginas, acervo e PDFs não são.
  pg.evaluate("AtlasBiblioteca.abrir('bombadilbook')")
  det=pg.locator('#worksDetail')
  expect(det.get_by_role('heading',name='As Aventuras de Tom Bombadil',exact=True)).to_be_visible()
  pg.wait_for_function("location.hash.startsWith('#livro/')")
  livrohash=pg.evaluate('location.hash')
  assert re.fullmatch(r'#livro/[0-9a-f]{16}',livrohash)
  assert pg.evaluate("AtlasBiblioteca.ids().length")==82
  assert pg.evaluate("new Set(AtlasBiblioteca.ids().map(id=>AtlasEstudosLinks.chave('livro',id))).size")==82
  pg.locator('#worksReadStatus').select_option('lendo')
  pg.locator('#worksReadPage').fill('42');pg.locator('#worksReadPage').dispatch_event('change')
  pg.locator('#worksOwnBook').check()
  pg.locator('#worksPDFFile').set_input_files({'name':'privado-teste.pdf','mimeType':'application/pdf','buffer':b'%PDF-1.4\n%%EOF\n'})
  pg.locator('#worksPDFOpen').wait_for()
  det.get_by_role('button',name='Copiar link desta ficha',exact=False).click()
  expect(det.locator('.atlas-study-share-status')).to_have_text('Link desta ficha copiado.')
  assert pg.evaluate('copiedStudies.at(-1)')==PUBLIC+livrohash
  pg.locator('#atlasShareTop').click()
  assert pg.evaluate('sharedStudies.at(-1).url')==PUBLIC+livrohash
  pg.evaluate("AtlasBiblioteca.abrir('unfinished')")
  pg.wait_for_function("location.hash==='#'+AtlasEstudosLinks.chave('livro','unfinished')")
  pg.go_back();expect(det.get_by_role('heading',name='As Aventuras de Tom Bombadil',exact=True)).to_be_visible()
  pg.locator('#worksPDFOpen').wait_for()
  expect(pg.locator('#worksReadPage')).to_have_value('42')
  pg.reload(wait_until='load',timeout=180000)
  pg.locator('#worksPDFOpen').wait_for()
  expect(pg.locator('#worksReadPage')).to_have_value('42')
  expect(pg.locator('#worksOwnBook')).to_be_checked()
  independent=browser.new_context(viewport={'width':width,'height':800},service_workers='block')
  independent.route('http*://**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1:') else r.abort())
  outsider=independent.new_page();outsider.on('pageerror',lambda e:errors.append(str(e)))
  outsider.goto(FILE+livrohash,wait_until='load',timeout=180000)
  expect(outsider.locator('#worksDetail h3')).to_have_text('As Aventuras de Tom Bombadil')
  expect(outsider.locator('#worksReadStatus')).to_have_value('nao-lido')
  expect(outsider.locator('#worksReadPage')).to_have_value('')
  expect(outsider.locator('#worksOwnBook')).not_to_be_checked()
  expect(outsider.locator('#worksPDFStatus')).to_have_text('Nenhum PDF guardado neste aparelho.')
  outsider.go_back();expect(outsider.locator('body')).to_have_attribute('data-view','atlas-home')
  outsider.go_forward();expect(outsider.locator('#worksDetail h3')).to_have_text('As Aventuras de Tom Bombadil')
  assert outsider.evaluate('document.documentElement.scrollWidth')<=width+1
  independent.close()
  # Modo protegido em um aparelho com leitura ativa: recusar link antes de
  # qualquer narrativa; aceitar explicitamente mantém a leitura e seu progresso.
  pg.locator('#atlasUxBottom button[data-grp="personagens"]').click()
  pg.locator('#atlasLeitura').select_option('hobbit:1')
  pg.wait_for_function("AtlasLeitura.ativo()")
  pg.wait_for_function("(localStorage.getItem('atlasLeitura')||'').includes('hobbit')")
  protected=nova(FILE+livrohash)
  expect(protected.locator('#worksDetail h3')).to_have_text('As Aventuras de Tom Bombadil')
  expect(protected.locator('#worksDetail')).to_contain_text('Detalhes narrativos ocultos')
  assert protected.locator('#worksDetail').get_by_role('heading',name='Sobre a obra').count()==0
  assert protected.evaluate('AtlasLeitura.ativo()')
  assert protected.evaluate('confirmStudies.length')==0
  protected.close()
  protected=nova(FILE+fehash)
  protected.wait_for_function('confirmStudies.length===1')
  expect(protected.locator('#atlasFeDialog')).not_to_be_visible()
  assert protected.evaluate('AtlasLeitura.ativo()')
  protected.close()
  protected=nova(FILE+lithash)
  protected.wait_for_function('confirmStudies.length===1')
  expect(protected.locator('body')).to_have_attribute('data-view','atlas-home')
  protected.close()
  pg.evaluate("localStorage.setItem('teste-link-permitir','1')")
  protected=nova(FILE+fehash)
  protected.wait_for_function('confirmStudies.length===1')
  expect(protected.locator('#afReaderText')).to_have_attribute('data-study','criacao')
  assert protected.evaluate('AtlasLeitura.ativo()')
  expect(protected.locator('#afMarcaConcluido')).to_be_checked()
  protected.close()
  unknown=nova(FILE+'#fe/0000000000000000')
  expect(unknown.locator('#atlasFeDialog')).not_to_be_visible()
  expect(unknown.locator('body')).to_have_attribute('data-view','atlas-home')
  assert not errors,errors
  print(f"OK — {width}px: links opacos de Fé, literatura e biblioteca, copiar, compartilhar, recarregar, Voltar/Avançar e proteção.")
  ctx.close()
 browser.close()
srv.shutdown()
