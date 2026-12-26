"""Aplica revisão bibliográfica noturna com alterações localizadas e idempotentes.
Executar na raiz da cópia do Atlas: python tools/revisao_noturna/biblioteca.py
Não altera versão nem arquivos de imagens."""
from pathlib import Path
import json, sys, runpy
root=Path('tools/revisao_noturna')
d=runpy.run_path(str(root/'biblioteca_dados.py'))
rows, routes, sources=d['ROWS'],d['ROUTES'],d['READING_SOURCES']
overlaps,dates,open_reads=d['OVERLAPS'],d['DATES_SOURCES'],d['OPEN_READS']
assert len(rows)==18 and len({r['id'] for r in rows})==18
for r in rows:
    assert r['url'].startswith('https://') and r['group'].startswith('Outros escritos')
    assert not any(x in str(r) for x in ('libfile_','chatgpt.com/library','.pdf'))
p=Path('index.html');s=p.read_text(encoding='utf-8')
MARK='atlas-biblioteca-noturna-css'
if MARK in s:
    print('Revisão noturna da biblioteca já aplicada.');sys.exit(0)
b=s.index('<section class="works" id="obras">');e=s.index('</script>',b)+len('</script>')
f=s[b:e]
import re, unicodedata
old=json.loads(re.search(r'const BIBLIO_V2=(.*?);\n',f).group(1))
assert len(old)==29
def norm(x): return unicodedata.normalize('NFKC', x).casefold()
assert not ({r['id'] for r in old}&{r['id'] for r in rows})
assert not ({norm(r['original']) for r in old}&{norm(r['original']) for r in rows})
assert len({norm(r['original']) for r in rows})==len(rows)
known={r['id'] for r in old+rows}|{'historybook'}
assert all(set(route['ids'])<=known for route in routes)
assert all(k in known and set(v[1])<=known for k,v in overlaps.items())
assert all(k in known and all(u.startswith('https://') for u,_ in v) for k,v in open_reads.items())
def one(old,new):
    global f
    assert f.count(old)==1,(old[:200],f.count(old))
    f=f.replace(old,new,1)
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
one('const byKey=new Map(catalog.map(x=>[x.id,x]));',
    'const BIBLIO_NOTURNA='+js(rows)+';\nconst TRILHAS_BIBLIO='+js(routes)+';\nconst LEITURA_FONTES='+js(sources)+';\nconst BIBLIO_DATAS='+js(dates)+';\nconst BIBLIO_SOBREPOSICAO='+js(overlaps)+';\nconst BIBLIO_LEITURAS_ABERTAS='+js(open_reads)+';\n'+
    'for(const r of BIBLIO_NOTURNA){if(!catalog.some(w=>w.id===r.id))catalog.push(r)}\nconst byKey=new Map(catalog.map(x=>[x.id,x]));')
one('<p class="works-count" id="worksCount"></p>',
 '''<details class="works-biblio" id="worksTrilhas"><summary>🧭 Trilhas recomendadas de leitura</summary><p>Escolha um caminho por interesse. A leitura cronológica não equivale à ordem de publicação.</p><label for="worksTrilhaSelect">Trilha</label> <select id="worksTrilhaSelect"><option value="">Selecione uma trilha</option></select><div id="worksTrilhaDetalhes"></div></details>
 <div class="works-biblio" id="worksInventario"><h4>Minha coleção (neste aparelho)</h4><p id="worksAcervoResumo" role="status"></p><label for="worksAcervoFilter">Filtrar acervo ou leitura</label><select id="worksAcervoFilter"><option value="all">Todas as fichas</option><option value="tenho">Tenho exemplar</option><option value="nao-marcado">Ainda não marquei exemplar</option><option value="nao-lido">Não comecei a leitura</option><option value="lendo">Estou lendo</option><option value="concluido">Leitura concluída</option></select></div>
 <p class="works-note">Obras fora do legendário e coletâneas mistas são identificadas em coleções complementares. Contagens indicam fichas, e podem incluir antologias, volumes e textos que se repetem. Informações bibliográficas e links podem revelar detalhes de enredo.</p><p class="works-count" id="worksCount"></p>''')
one("function show(w){liberarPDF();detail.replaceChildren();detail.append(el('h3',w.title),el('p',w.type+' • '+w.era),el('h4','Referência / identificação'),el('p',w.source),el('h4','Sobre a obra'),el('p',w.note));",
    "function show(w,revelar=false){fichaAtual=w;liberarPDF();detail.replaceChildren();detail.append(el('h3',w.title));if(!revelar&&leituraAtivaBiblioteca()){mostrarFichaProtegida(w);return}detail.append(el('p',w.type+' • '+w.era),el('h4','Referência / identificação'),el('p',w.source),el('h4','Sobre a obra'),el('p',w.note));")
one("function render(){const text=normLivro(q.value);const found=catalog.filter(w=>(kind.value==='all'||w.type===kind.value)&&(group.value==='all'||w.group===group.value)&&normLivro([w.title,w.original,w.era,w.note,w.kind,w.group].filter(Boolean).join(' ')).includes(text));",
    "function render(){atualizarResumoAcervo();const text=normLivro(q.value),ad=acervoDados(),pr=leituraDados(),protegida=leituraAtivaBiblioteca();const found=catalog.filter(w=>(kind.value==='all'||w.type===kind.value)&&(group.value==='all'||w.group===group.value)&&acervoAceita(w,ad,pr)&&normLivro([w.title,w.original,w.kind,w.group,...(protegida?[]:[w.era,w.note])].filter(Boolean).join(' ')).includes(text));")
one("b.append(el('small',w.type+' · '+w.era));list.append(b)",
    "b.append(el('small',w.type+' · '+(protegida?(w.group||''):w.era)));list.append(b)")
one("if(w.digital){const p=el('p');p.append(linkLivro(w.digital,w.digitalLabel||'Consultar edição digital autorizada'));panel.append(p)}",
    "if(w.digital){const p=el('p');p.append(linkLivro(w.digital,w.digitalLabel||'Consultar edição digital autorizada'));panel.append(p)}\n const extra=LEITURA_FONTES[w.id];if(extra){const p=el('p');p.append(linkLivro(extra[0],extra[1]+' (pode conter spoilers)'));panel.append(p)}\n const dataFonte=BIBLIO_DATAS[w.id];if(dataFonte){const p=el('p');p.append(linkLivro(dataFonte[0],dataFonte[1]));panel.append(p)}\n const overlap=BIBLIO_SOBREPOSICAO[w.id];if(overlap){panel.append(el('h4','Edições ou textos em comum'),el('p',overlap[0]));const c=el('div');c.className='works-chips';for(const id of overlap[1]){const other=byKey.get(id);if(other)c.append(chip(other.title,()=>show(other)))}panel.append(c)}\n const abertas=BIBLIO_LEITURAS_ABERTAS[w.id];if(abertas){panel.append(el('h4','Leituras de base disponíveis gratuitamente'),el('p','Textos medievais, traduções e recriações de terceiros para comparação. Não são os livros nem traduções de Tolkien. A página de origem informa os formatos e direitos; não confunda leitura online autorizada com autorização para redistribuir.'));for(const [url,label] of abertas){const p=el('p');p.append(linkLivro(url,label));panel.append(p)}}")
one("panel.append(label,select,pageLabel,page,result);","panel.append(label,select,pageLabel,page,result);painelAcervo(w,panel);")
one("result.textContent=salvarLivro(w.id,{status:select.value,page:raw?n:null})?'Progresso salvo neste aparelho.':'Não foi possível salvar o progresso.'}",
    "result.textContent=salvarLivro(w.id,{status:select.value,page:raw?n:null})?'Progresso salvo neste aparelho.':'Não foi possível salvar o progresso.';render();mostrarTrilha()}")
# Controle de requisições concorrentes de uma mesma ficha e transações de PDF.
one("async function atualizar(){\n  if(!panel.isConnected)return;actions.replaceChildren();liberarPDF();\n  try{const rec=await pdfAcao('get',w.id);if(!panel.isConnected)return;",
    "let geracaoPDF=0,ocupadoPDF=false;\n async function atualizar(){\n  if(!panel.isConnected)return;const geracao=++geracaoPDF;actions.replaceChildren();liberarPDF();\n  try{const rec=await pdfAcao('get',w.id);if(!panel.isConnected||geracao!==geracaoPDF)return;")
one("if(!confirm('Remover apenas esta cópia guardada no Atlas? O arquivo original não será excluído.'))return;\n    try{await pdfAcao('delete',w.id);await atualizar()}catch(e){status.textContent='Não foi possível remover a cópia.'}",
    "if(ocupadoPDF||!confirm('Remover apenas esta cópia guardada no Atlas? O arquivo original não será excluído.'))return;ocupadoPDF=true;input.disabled=true;remove.disabled=true;\n    try{await pdfAcao('delete',w.id);await atualizar()}catch(e){status.textContent='Não foi possível remover a cópia.'}\n    finally{ocupadoPDF=false;input.disabled=false;remove.disabled=false}")
one("const f=input.files&&input.files[0];if(!f)return;", "const f=input.files&&input.files[0];if(!f||ocupadoPDF)return;")
one("try{const bytes=new Uint8Array(await f.slice(0,5).arrayBuffer());",
    "ocupadoPDF=true;input.disabled=true;try{const bytes=new Uint8Array(await f.slice(0,5).arrayBuffer());")
one("input.disabled=true;status.textContent='Guardando somente neste aparelho…';",
    "status.textContent='Guardando somente neste aparelho…';")
one("finally{input.disabled=false}", "finally{ocupadoPDF=false;input.disabled=false}")
one("if(panel.isConnected)status.textContent='O navegador não permitiu guardar ou abrir arquivos locais. Mantenha o PDF original.'",
    "if(panel.isConnected&&geracao===geracaoPDF)status.textContent='O navegador não permitiu guardar ou abrir arquivos locais. Mantenha o PDF original.'")
one("q.addEventListener('input',render);", (root/'biblioteca_painel.js').read_text(encoding='utf-8')+
    "\nq.addEventListener('input',render);")
one("if(kind.value!=='Livro'&&kind.value!=='all')group.value='all';render()",
    "if(kind.value!=='Livro'&&kind.value!=='all'){group.value='all';filtroAcervo.value='all'}render()")
one("q.value='';kind.value=w.type;group.value='all';render();show(w);", "q.value='';kind.value=w.type;group.value='all';filtroAcervo.value='all';render();show(w);")
one("render();show(catalog[0]);","iniciarTrilhas();render();show(catalog[0]);\ndocument.addEventListener('atlas:leitura',()=>{render();if(fichaAtual)show(fichaAtual)});")
css='''#obras #worksTrilhas summary{cursor:pointer;font-weight:700;color:#e9c77d;min-height:44px;display:list-item;padding:8px 0;box-sizing:border-box}
#obras #worksTrilhas select,#obras #worksInventario select{max-width:100%;min-height:44px;background:#20372d;color:#f1e6cc;padding:6px;border-radius:8px;border:1px solid #81916d}
#obras #worksTrilhaDetalhes ol{padding-left:1.5rem}#obras #worksTrilhaDetalhes li{margin:6px 0}
#obras #worksTrilhaDetalhes button{max-width:100%;white-space:normal;text-align:left;min-height:44px;overflow-wrap:anywhere}
#obras .works-own{display:flex;gap:8px;align-items:center;margin-top:10px}#obras .works-own input{display:inline-block;width:22px;height:22px;min-height:0;flex:0 0 22px}
#obras .works-own label{margin:0;min-height:44px;display:flex;align-items:center}
'''
assert re.search(r'const BIBLIO_V2=(.*?);\n',f).group(1)==re.search(r'const BIBLIO_V2=(.*?);\n',s[b:e]).group(1), 'Dados anteriores alterados'
s=s[:b]+f+s[e:]
assert s.count('</head>')==1
s=s.replace('</head>',f'<style id="{MARK}">\n{css}</style>\n</head>',1)
# Mesmo teste de regressão de 12.67 continua exercitando os 29 registros já existentes,
# e ajustamos a contagem para que conheça a expansão sem mascarar ausência de fichas.
t=Path('tools/teste_biblioteca_v2.py')
ts=t.read_text(encoding='utf-8')
if 'assert lst.locator(\'button\').count()==30' in ts:
    ts=ts.replace("assert lst.locator('button').count()==30", "assert lst.locator('button').count()==48",1)
    t.write_text(ts,encoding='utf-8')
else:
    assert 'count()==48' in ts
p.write_text(s,encoding='utf-8')
print(f'Revisão noturna integrada: {len(rows)} fichas complementares, {len(routes)} trilhas, {len(sources)} referências de estudo, acervo local e proteção de sinopses.')
