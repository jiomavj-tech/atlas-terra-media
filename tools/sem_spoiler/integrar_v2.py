"""Integra a segunda geração do modo leitura sem alterar os dados originais de personagens."""
from pathlib import Path
import ast,json,re
P=Path('tools/sem_spoiler')
index=Path('index.html')
h=index.read_text(encoding='utf-8')
if 'id="atlas-sem-spoiler-core-v2"' in h:
    print('Modo leitura v2 já integrado.')
    raise SystemExit(0)
base=h
def one(old,new):
    global h
    assert h.count(old)==1,(old[:140],h.count(old))
    h=h.replace(old,new,1)
def replace_block(tag,id,text):
    global h
    pattern=rf'<{tag} id="{id}"[^>]*>.*?</{tag}>'
    h,n=re.subn(pattern,lambda _:text,h,count=1,flags=re.S)
    assert n==1,id
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def hobbit_base():
    # Ler o dicionário do gerador original sem executá-lo.
    tree=ast.parse((P/'integrar.py').read_text())
    raw=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='HOBBIT' for t in n.targets))
    chapters={1:'An_Unexpected_Party',3:'A_Short_Rest',5:'Riddles_in_the_Dark',7:'Queer_Lodgings',8:'Flies_and_Spiders',14:'Fire_and_Water',17:'The_Clouds_Burst'}
    out={}
    for name,(a,s,_) in raw.items():
        if a>19:continue
        if name=='Dáin II Pé-de-Ferro':a=17 # confirmação conservadora da chegada, cap. 17
        url='https://tolkiengateway.net/wiki/'+chapters.get(a,'The_Hobbit')
        entry=[a,url]
        if name=='Gollum (Sméagol)':entry.append('Gollum')
        if name=='Thranduil':entry.append('Rei élfico')
        out[name]=entry
    out['Elrond']=[3,'https://tolkiengateway.net/wiki/A_Short_Rest']
    out['Radagast']=[7,'https://tolkiengateway.net/wiki/Queer_Lodgings']
    return out
e=h.index(';window.atlasP1People=people;')
b=h.rindex('const people=',0,e)+len('const people=')
people=json.loads(h[b:e]); keys={p['name']:p['key'] for p in people}
assert len(people)==len(keys)==190
media={p['name']:p.get('media','Livros') for p in people}
data={'hobbit':hobbit_base(),'lotr':json.loads((P/'lotr_v2.json').read_text()),'silm':json.loads((P/'silm_v2.json').read_text())}
prev=json.loads((P/'resumos_v2.json').read_text())
for book,records in data.items():
    maxcap={'hobbit':19,'lotr':63,'silm':28}[book]
    for name,row in records.items():
        assert name in keys and media[name]=='Livros',(book,name)
        assert len(row) in (2,3) and isinstance(row[0],int) and 1<=row[0]<=maxcap and row[1].startswith('https://'),(book,name,row)
    for name,row in prev[book].items():
        assert name in records and row[0]>=records[name][0] and row[0]<=maxcap,(book,name,row)
data={b:{keys[k]:v for k,v in d.items()} for b,d in data.items()}
prev={b:{keys[k]:v for k,v in d.items()} for b,d in prev.items()}
css=(P/'estilo_v2.css').read_text()
core=(P/'core_v2.js').read_text().replace('__DATA__',js(data)).replace('__KEYS__',js(keys)).replace('__PREV__',js(prev))
replace_block('style','atlas-sem-spoiler-css','<style id="atlas-sem-spoiler-css">\n'+css+'</style>\n<script id="atlas-sem-spoiler-core-v2">\n'+core+'</script>')
replace_block('script','atlas-sem-spoiler-script','<script id="atlas-sem-spoiler-script">\n'+(P/'painel_v2.js').read_text()+'</script>')
# Principal: cartões e resultados filtrados antes de criar elementos, sem nomes, retratos ou metadados futuros.
one("b.className='atlas-v50-card';b.type='button';const img=",'''b.className='atlas-v50-card';b.type='button';if(window.AtlasLeitura?.ativo()){b.classList.add('atlas-leitura-card');const name=document.createElement('strong');name.textContent=AtlasLeitura.label(person);b.append(name);b.addEventListener('click',()=>openProfile(person));return b}const img=''')
one("&&[p.name,p.people,p.origin,p.connections,p.source].join(' ').toLocaleLowerCase('pt-BR').includes(q));",
    "&&(window.AtlasLeitura?.ativo()?(!AtlasLeitura.naoApareceu(p)&&AtlasLeitura.label(p).toLocaleLowerCase('pt-BR').includes(q)):[p.name,p.people,p.origin,p.connections,p.source].join(' ').toLocaleLowerCase('pt-BR').includes(q)));")
one("function openProfile(p){navigate('atlas-portraits');","function openProfile(p,revelado=false){navigate('atlas-portraits');")
one("profile.hidden=false;profile.replaceChildren();\nconst back=", "profile.hidden=false;profile.replaceChildren();profile.dataset.personName=p.name;profile.dataset.leituraProtegida=window.AtlasLeitura?.ativo()&&!revelado?'1':'0';\nconst back=")
one("const wrap=document.createElement('div');wrap.className='atlas-v50-profile';",
    "if(profile.dataset.leituraProtegida==='1'){profile.append(back);AtlasLeitura.show(profile,p,()=>openProfile(p,true));profile.scrollIntoView({block:'start',behavior:'auto'});return}\nconst wrap=document.createElement('div');wrap.className='atlas-v50-profile';")
one("for(const p of people.slice(0,4))highlights.append(card(p));",
    "function renderHighlights(){highlights.replaceChildren();for(const p of people.filter(p=>!window.AtlasLeitura?.naoApareceu(p)).slice(0,4))highlights.append(card(p))}\nrenderHighlights();\nwindow.AtlasLeituraRefresh=()=>{renderHighlights();render();if(!profile.hidden){const p=people.find(p=>p.name===profile.dataset.personName);if(p)openProfile(p)}};")
# Rotas usam o nome verdadeiro internamente mesmo quando a ficha protegida usa um rótulo seguro.
one("if(perfilAberto()){const t=perfil.querySelector('h2,h3');if(t&&t.textContent.trim())return'pessoa/'+slug(t.textContent)}",
    "if(perfilAberto()){const nome=perfil.dataset.personName;if(nome)return'pessoa/'+slug(nome);const t=perfil.querySelector('h2,h3');if(t&&t.textContent.trim())return'pessoa/'+slug(t.textContent)}")
# Compartilhamento de ficha protegida não vaza nome real pelo título/URL quando escondido ou pseudônimo.
one("if(r.startsWith('pessoa/')){const t=document.querySelector('#atlasV50Profile h2,#atlasV50Profile h3');",
    "if(r.startsWith('pessoa/')){const pf=document.getElementById('atlasV50Profile');if(pf?.dataset.leituraProtegida==='1'&&(AtlasLeitura.naoApareceu(pf.dataset.personName)||AtlasLeitura.label(pf.dataset.personName)!==pf.dataset.personName))return{title:'Atlas da Terra-média',text:'Explore os personagens no Atlas da Terra-média.',url:URL_PUBLICA+'#atlas-portraits'};const t=document.querySelector('#atlasV50Profile h2,#atlasV50Profile h3');")
# Busca do Início, nomes seguros apenas e nenhuma sugestão de conteúdo não protegido enquanto ativo.
one("const pessoas=(window.atlasP1People||[]).filter(p=>tem(p.name)||tem(p.people)||tem(p.origin)).filter(p=>!(window.AtlasLeitura&&AtlasLeitura.naoApareceu(p.name)));",
    "const protegido=window.AtlasLeitura?.ativo();const pessoas=(window.atlasP1People||[]).filter(p=>protegido?(!AtlasLeitura.naoApareceu(p)&&tem(AtlasLeitura.label(p))):(tem(p.name)||tem(p.people)||tem(p.origin)));")
one("item(l,p.name,[p.people,p.origin].filter(Boolean).join(' · '),()=>document.dispatchEvent",
    "item(l,protegido?AtlasLeitura.label(p):p.name,protegido?'Ficha protegida':[p.people,p.origin].filter(Boolean).join(' · '),()=>document.dispatchEvent")
one(" const ls=lugares().filter(x=>tem(x.nome));",
    """ if(protegido){if(!total){const p=document.createElement('p');p.className='ab-nada';p.textContent='Nenhum personagem liberado encontrado.';box.prepend(p)}const p=document.createElement('p');p.className='ab-nada';p.textContent='Modo leitura: apenas personagens liberados; outros conteúdos não são filtrados.';box.append(p);box.hidden=false;return}
 const ls=lugares().filter(x=>tem(x.nome));""")
# Favoritos: ocultar futuros nomes sem apagar dados; mostrar nomes abreviados quando necessários.
one("var fav=ler('atlasFavoritos',[]),ult=ler('atlasUltimaFicha',null);box.innerHTML='';",
    "var fav=ler('atlasFavoritos',[]),ult=ler('atlasUltimaFicha',null);if(window.AtlasLeitura?.ativo()){fav=fav.filter(f=>!AtlasLeitura.naoApareceu(f.nome));if(ult&&AtlasLeitura.naoApareceu(ult.nome))ult=null}box.innerHTML='';")
one("c.textContent='↩ Continuar: '+ult.nome;", "c.textContent='↩ Continuar: '+(window.AtlasLeitura?.ativo()?AtlasLeitura.label(ult.nome):ult.nome);")
one("b.textContent=f.nome;b.onclick=function(){abrir(f.nome)};", "b.textContent=window.AtlasLeitura?.ativo()?AtlasLeitura.label(f.nome):f.nome;b.onclick=function(){abrir(f.nome)};")
one("function nomeAberto(){if(perfil.hidden)return'';","function nomeAberto(){if(perfil.hidden||perfil.dataset.leituraProtegida==='1')return'';")
# Não adicionar referências de fé ou ações de favorito à ficha protegida.
one("function noPerfil(){if(!perfil||perfil.hidden)return;const t=perfil.querySelector('h2,h3');",
    "function noPerfil(){if(!perfil||perfil.hidden||perfil.dataset.leituraProtegida==='1')return;const t=perfil.querySelector('h2,h3');")
# Voz: leitura é limitada à ficha protegida; buscas por voz permitem apenas navegação manual no modo leitura.
one("function panelText(){\n  const view=document.body.dataset.view||'grafo';",
    "function panelText(){\n  const view=document.body.dataset.view||'grafo';if(window.AtlasLeitura?.ativo()){if(view!=='atlas-portraits')return 'Modo leitura: esta área não é protegida contra spoilers.';if(document.getElementById('atlasV50Profile')?.hidden)return 'Abra uma ficha de leitura para ouvir o conteúdo protegido.';}")
one("if(/^(parar|para|pare|silencio|chega)$/.test(n)){stop();return}",
    "if(/^(parar|para|pare|silencio|chega)$/.test(n)){stop();return}\n  if(window.AtlasLeitura?.ativo()&&!/^(ler|leia|ler ficha|ler a ficha|leia a ficha|ler isso|leia isso)$/.test(n)){say('Modo leitura: use a busca de Pessoas ou do Início. Busca por voz não filtrada foi suspensa.');return}")
# Os dados de personagens e as imagens ficam byte a byte intactos.
assert h[h.rindex('const people=',0,h.index(';window.atlasP1People=people;'))+len('const people='):h.index(';window.atlasP1People=people;')]==base[b:e]
index.write_text(h,encoding='utf-8')
print('Modo leitura v2 integrado:',{k:len(v) for k,v in data.items()},'personagens por obra;',sum(len(v) for v in prev.values()),'resumos breves.')
