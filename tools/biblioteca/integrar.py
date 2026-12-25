"""Expande o catálogo bibliográfico e acrescenta área privada de PDF por aparelho."""
from pathlib import Path
import json,re
p=Path('index.html')
s=p.read_text(encoding='utf-8')
if 'atlas-biblioteca-css-v2' in s:
    print('Biblioteca ampliada já integrada.');raise SystemExit(0)
root=Path('tools/biblioteca')
rows=json.loads((root/'principais.json').read_text())+json.loads((root/'history.json').read_text())
assert len(rows)==29 and len({r['id'] for r in rows})==29
assert {r['id'] for r in rows if r['id'].startswith('home')}=={f'home{i:02}' for i in range(1,13)}
for r in rows:
    for f in ['id','title','original','year','editor','era','note','source','url','topics','group','kind']:
        assert f in r,(r.get('id'),f)
    assert isinstance(r['topics'],list) and r['url'].startswith('https://'),r['id']
    if r.get('digital'):assert r['digital'].startswith('https://'),r['id']
    # Não armazenar PDFs, chaves privadas ou links para bibliotecas particulares.
    assert 'chatgpt.com/library' not in str(r) and 'libfile_' not in str(r)
b=s.index('<section class="works" id="obras">')
end=s.index('</script>',b)+len('</script>')
fragment=s[b:end]
def one(old,new):
    global fragment
    assert fragment.count(old)==1,(old[:120],fragment.count(old))
    fragment=fragment.replace(old,new,1)
jsondata=json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
meta='''const BIBLIO_V2='''+jsondata+''';
for(const r of BIBLIO_V2){
 const old=catalog.find(w=>w.id===r.id);
 if(old){Object.assign(old,{original:r.original,year:r.year,editor:r.editor,group:r.group,kind:r.kind,biblioSource:r.source,biblioNote:r.note,url:r.url,digital:r.digital,digitalLabel:r.digitalLabel});}
 else catalog.push({...r,type:'Livro'});
}
Object.assign(catalog.find(w=>w.id==='historybook'),{original:'The History of Middle-earth',year:'1983–1996',editor:'J.R.R. Tolkien; edição de Christopher Tolkien',group:'A História da Terra-média',kind:'Índice da coleção',biblioSource:'12 volumes de manuscritos, versões e comentários editoriais.',url:'https://harpercollins.com.br/collections/a-historia-da-terra-media-box-4/products/colecao-a-historia-da-terra-media-ecobag-jrr-tolkienchristopher-tolkien'});
'''
one('const byKey=new Map(catalog.map(x=>[x.id,x]));',meta+'\nconst byKey=new Map(catalog.map(x=>[x.id,x]));')
one('<option value="Jogo">Jogos</option></select></div>','<option value="Jogo">Jogos</option></select><select id="worksGroup" aria-label="Filtrar coleção"><option value="all">Todas as coleções</option></select></div>')
one("kind=document.getElementById('worksKind');","kind=document.getElementById('worksKind'),group=document.getElementById('worksGroup');\nfor(const g of [...new Set(catalog.filter(w=>w.type==='Livro'&&w.group).map(w=>w.group))]){const o=document.createElement('option');o.value=g;o.textContent=g;group.append(o)}")
one("function show(w){detail.replaceChildren();","function show(w){liberarPDF();detail.replaceChildren();")
one("detail.append(chips);const neighbors=", "detail.append(chips);if(w.type==='Livro'){fontesLivro(w);bibliotecaPessoal(w)}const neighbors=")
one("function render(){const text=q.value.toLocaleLowerCase('pt-BR');const found=catalog.filter(w=>(kind.value==='all'||w.type===kind.value)&&(w.title+' '+w.era+' '+w.note).toLocaleLowerCase('pt-BR').includes(text));",
    "function render(){const text=normLivro(q.value);const found=catalog.filter(w=>(kind.value==='all'||w.type===kind.value)&&(group.value==='all'||w.group===group.value)&&normLivro([w.title,w.original,w.era,w.note,w.kind,w.group].filter(Boolean).join(' ')).includes(text));")
one("q.addEventListener('input',render);kind.addEventListener('change',render);render();show(catalog[0]);", (root/'painel.js').read_text()+'''
q.addEventListener('input',render);
kind.addEventListener('change',()=>{if(kind.value!=='Livro'&&kind.value!=='all')group.value='all';render()});
group.addEventListener('change',()=>{if(group.value!=='all')kind.value='Livro';render()});
window.AtlasBiblioteca={buscar(t){const term=normLivro(t);return catalog.filter(w=>w.type==='Livro'&&normLivro([w.title,w.original].filter(Boolean).join(' ')).includes(term)).map(w=>({id:w.id,title:w.title,group:w.group||'Livros'}))},
 abrir(id){const w=byKey.get(id);if(!w)return;const sel=document.getElementById('atlasUxSelect');if(sel){sel.value='obras';sel.dispatchEvent(new Event('change'))}q.value='';kind.value=w.type;group.value='all';render();show(w);detail.scrollIntoView({block:'start'})}};
render();show(catalog[0]);''')
s=s[:b]+fragment+s[end:]
assert s.count('</head>')==1
s=s.replace('</head>','<style id="atlas-biblioteca-css-v2">\n'+(root/'estilo.css').read_text()+'</style>\n</head>',1)
anchor=" const ws=lexico().filter(r=>norm(r[1]).includes(q)"
assert s.count(anchor)==1
s=s.replace(anchor," const bs=window.AtlasBiblioteca?.buscar(q)||[];if(bs.length){const l=grupo('📖 Biblioteca de Tolkien ('+bs.length+')');bs.slice(0,5).forEach(w=>item(l,w.title,w.group,()=>AtlasBiblioteca.abrir(w.id)));total+=bs.length}\n"+anchor,1)
# As imagens embutidas e os registros dos personagens não são reserializados.
p.write_text(s,encoding='utf-8')
print('Biblioteca:',len(rows),'fichas individuais, mais índice da coleção; PDF local e acesso oficial.')
