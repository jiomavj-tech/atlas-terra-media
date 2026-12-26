"""Testa modo leitura por obra, links, aliases, buscas e progresso local, offline."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from functools import partial
import json,re,http.server,threading
# Servido por http (como no GitHub Pages), e não por file://: no Chromium o localStorage de file:// às vezes voltava
# vazio depois de recarregar a página, e o teste achava 'hobbit:5' (o valor inicial) no lugar da leitura escolhida.
class Calado(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
class Servidor(http.server.ThreadingHTTPServer):
 def handle_error(self,*a):pass  # o navegador cancela pedidos no meio (BrokenPipe), sem efeito no teste
srv=Servidor(('127.0.0.1',0),partial(Calado,directory=str(Path('.').resolve())))
threading.Thread(target=srv.serve_forever,daemon=True).start()
FILE='http://127.0.0.1:%d/index.html'%srv.server_address[1]
BASE=Path('tools/sem_spoiler')
lotr=json.loads((BASE/'lotr_v2.json').read_text())
silm=json.loads((BASE/'silm_v2.json').read_text())
with sync_playwright() as p:
 nav=p.chromium.launch()
 for width in (360,400):
  ctx=nav.new_context(viewport={'width':width,'height':800},service_workers='block')
  # offline: só o servidor local responde
  ctx.route('http*://**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1:') else r.abort())
  pg=ctx.new_page();errors=[]
  pg.on('pageerror',lambda e:errors.append(str(e)))
  # Simular progresso vindo da versão anterior, antes de qualquer script.
  # (marca no localStorage, que sobrevive ao recarregar; o sessionStorage às vezes se perdia no reload e o script
  # voltava a leitura para O Hobbit, cap. 5, derrubando a conferência depois do reload)
  pg.add_init_script("""if(!localStorage.getItem('atlasTesteIniciado')){localStorage.setItem('atlasLeitura',JSON.stringify({livro:'hobbit',cap:5}));localStorage.setItem('atlasTesteIniciado','1')}""")
  pg.goto(FILE+'#atlas-portraits',wait_until='load',timeout=180000)
  select=pg.locator('#atlasLeitura')
  assert select.input_value()=='hobbit:5'
  assert select.locator('optgroup').count()==8
  search=pg.locator('#atlasV50Search')
  gal=pg.locator('#atlasV50Gallery')
  prof=pg.locator('#atlasV50Profile')
  def choose(value):select.select_option(value)
  def find(text):search.fill(text); return gal.locator('button.atlas-v50-card')
  def protected_unknown(): 
   assert prof.locator('.atlas-spoiler-veu').is_visible()
   assert prof.get_by_role('heading',name='🙈 Ficha protegida').is_visible()
   assert prof.locator('img,dl,.atlas-fe-ligada,.atlas-fav-btn').count()==0
  def direct(slug):
   pg.goto(FILE+'#pessoa/'+slug,wait_until='load',timeout=180000)
   prof.locator('.atlas-spoiler-veu').wait_for(state='visible')
  assert find('Smaug').count()==1
  assert find('Bard').count()==0
  assert find('Sméagol').count()==0
  assert find('Gollum').count()==1
  assert gal.locator('img').count()==0
  choose('lotr:12')
  assert find('Arwen').count()==0
  assert find('Talion').count()==0  # adaptações não têm corte presumido
  direct('arwen-undomiel')
  protected_unknown()
  assert 'Arwen' not in prof.inner_text()
  assert pg.locator('#atlasLeitura').input_value()=='lotr:12'
  choose('lotr:13')
  assert prof.get_by_role('heading',name='Arwen Undómiel').is_visible()
  assert 'Elfa apresentada em Valfenda.' in prof.inner_text()
  assert 'mortal' not in prof.inner_text()
  assert prof.locator('img,dl,.atlas-fe-ligada').count()==0
  assert prof.locator('a[href="'+lotr['Arwen Undómiel'][1]+'"]').count()==1
  prof.get_by_role('button',name='Mostrar mesmo assim').click()
  assert prof.locator('.atlas-spoiler-veu').count()==0
  assert prof.locator('img').count()==1
  assert 'mortal' in prof.inner_text()
  prof.get_by_role('button',name='← Voltar à galeria').click()
  assert find('Arwen').count()==1
  assert find('Aragorn II').count()==0
  card=find('Aragorn')
  assert card.count()==1 and card.inner_text()=='Aragorn'
  assert card.locator('img').count()==0
  choose('lotr:37')
  assert find('Faramir').count()==1
  choose('lotr:36')
  assert find('Faramir').count()==0
  choose('silm:2')
  assert find('Varda').count()==1 and find('Fëanor').count()==0
  choose('silm:7')
  assert find('Fëanor').count()==1
  assert find('Durin, o Imortal').count()==0
  assert find('Durin').count()==1
  # Guardar progresso e retomar O Hobbit após recarregar.
  # O Chromium grava o localStorage no disco em lotes; recarregar logo depois da escolha às vezes perdia a gravação
  # (depois do reload voltava 'hobbit:5', já com a marca do teste). Esperar a escolha aparecer e dar 1,5 s para gravar.
  pg.wait_for_function("(localStorage.getItem('atlasLeitura')||'').includes('silm')",timeout=10000)
  pg.wait_for_timeout(1500)
  pg.reload(wait_until='load',timeout=180000)
  v=select.input_value()
  assert v=='silm:7',(v,pg.evaluate("[localStorage.getItem('atlasLeitura'),localStorage.getItem('atlasTesteIniciado')]"))
  pg.get_by_role('button',name='Retomar O Hobbit').click()
  assert select.input_value()=='hobbit:5'
  # Busca única não devolve conteúdos fora da proteção ou nomes de favoritos futuros.
  pg.evaluate("""localStorage.setItem('atlasFavoritos',JSON.stringify([{nome:'Bard, o Arqueiro',em:1},{nome:'Bilbo Bolseiro',em:2}]));
 localStorage.setItem('atlasUltimaFicha',JSON.stringify({nome:'Bard, o Arqueiro',em:1}));atlasFavoritosDesenhar()""")
  pg.goto(FILE+'#atlas-home',wait_until='load',timeout=180000)
  inp=pg.locator('#atlasV50HomeSearch');inp.fill('bard')
  pg.locator('#atlasBusca').wait_for(state='visible')
  assert not pg.locator('#atlasBusca button',has_text='Bard').count()
  assert 'outros conteúdos não são filtrados' in pg.locator('#atlasBusca').inner_text()
  assert not pg.locator('#atlasFavoritosInicio button',has_text='Bard').count()
  assert not pg.locator('#atlasHomeGraph').is_visible()
  assert pg.locator('#atlasLeituraAvisoInicio').is_visible()
  inp.fill('Bilbo');pg.locator('#atlasBusca button',has_text='Bilbo Bolseiro').first.wait_for(state='visible')
  pg.locator('#atlasBusca button',has_text='Bilbo Bolseiro').first.click()
  assert prof.locator('.atlas-spoiler-veu').is_visible()
  choose('')
  assert prof.locator('.atlas-spoiler-veu').count()==0
  prof.get_by_role('button',name='← Voltar à galeria').click()
  assert find('Talion').filter(has=pg.get_by_text('Talion',exact=True)).count()==1
  assert gal.locator('img').count()>=1
  assert pg.evaluate('document.documentElement.scrollWidth')<=width+1
  assert not errors,errors
  print(f'OK — {width}px offline: migração, 3 obras, 6 livros do SdA, aliases, ficha compartilhada, confirmação, favoritos e busca.')
  ctx.close()
 nav.close()
