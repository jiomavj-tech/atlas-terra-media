"""Segundo lote da revisão do Atlas. Execute após biblioteca.py.
Preserva as 48 fichas literárias/índice da primeira etapa e separa dois formatos novos."""
from pathlib import Path
import json,re,runpy,sys,unicodedata
root=Path('tools/revisao_noturna');d=runpy.run_path(str(root/'biblioteca_academica_dados.py'))
rows=d['ROWS'];routes=d['ROUTES'];sources=d['SOURCES'];open_reads=d['OPEN'];galleries=d['GALLERIES'];overlaps=d['OVERLAPS']
assert len(rows)==20 and sum(x['type']==d['ACA'] for x in rows)==9 and sum(x['type']==d['SEC'] for x in rows)==11
p=Path('index.html');s=p.read_text(encoding='utf-8')
if 'const BIBLIO_ACADEMICA_NOTURNA=' in s:
 print('Bibliografia acadêmica/artística já integrada.');sys.exit(0)
b=s.index('<section class="works" id="obras">');e=s.index('</script>',b)+len('</script>')
f=s[b:e]
prior=[re.search(r'const '+n+r'=(.*?);\n',f).group(1) for n in ('BIBLIO_V2','BIBLIO_NOTURNA')]
old=json.loads(prior[0])+json.loads(prior[1]);assert len(old)==47
def norm(x):return unicodedata.normalize('NFKC',x).casefold()
assert len({r['id'] for r in rows})==20
assert not ({r['id'] for r in old}&{r['id'] for r in rows})
assert not ({norm(r['original']) for r in old}&{norm(r['original']) for r in rows})
assert len({norm(r['original']) for r in rows})==20
known={r['id'] for r in old+rows}|{'historybook'}
assert all(set(r['ids'])<=known for r in routes)
assert all(k in known and set(v[1])<=known for k,v in overlaps.items())
assert all(r['url'].startswith('https://') and 'libfile_' not in str(r) and 'chatgpt.com/library' not in str(r) for r in rows)
def js(v):return json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
def one(old,new):
 global f
 assert f.count(old)==1,(old[:200],f.count(old))
 f=f.replace(old,new,1)
one('const byKey=new Map(catalog.map(x=>[x.id,x]));',
 'const BIBLIO_ACADEMICA_NOTURNA='+js(rows)+';\nconst TIPO_ACADEMICO='+js(d['ACA'])+';const TIPO_ESTUDO='+js(d['SEC'])+';\nconst BIBLIO_GALERIAS='+js(galleries)+';\n'+
 'TRILHAS_BIBLIO.push(...'+js(routes)+');\nObject.assign(LEITURA_FONTES,'+js(sources)+');\nObject.assign(BIBLIO_LEITURAS_ABERTAS,'+js(open_reads)+');\nObject.assign(BIBLIO_SOBREPOSICAO,'+js(overlaps)+');\n'+
 'for(const r of BIBLIO_ACADEMICA_NOTURNA){if(!catalog.some(w=>w.id===r.id))catalog.push(r)}\n'+
 "function tipoBibliografico(t){return ['Livro',TIPO_ACADEMICO,TIPO_ESTUDO].includes(t)}\nfunction bibliografico(w){return tipoBibliografico(w.type)}\n"+
 'const byKey=new Map(catalog.map(x=>[x.id,x]));')
one('<option value="Livro">Livros</option>', '<option value="Livro">Livros e antologias</option><option value="'+d['ACA']+'">Tolkien: filologia, arte e compilações</option><option value="'+d['SEC']+'">Estudos sobre Tolkien</option>')
one('Contagens indicam fichas, e podem incluir antologias, volumes e textos que se repetem.',
 'As obras primárias, trabalhos de filologia e arte, e pesquisas de terceiros estão separados por formato. A coleção literária inclui algumas edições comentadas e estudos editoriais já cadastrados, além do índice. Contagens indicam fichas, e podem incluir antologias, volumes e textos que se repetem.')
one("catalog.filter(w=>w.type==='Livro'&&w.group)", "catalog.filter(w=>bibliografico(w)&&w.group)")
one("if(w.type==='Livro'){fontesLivro(w);bibliotecaPessoal(w)}", "if(bibliografico(w)){fontesLivro(w);bibliotecaPessoal(w)}")
one("if(w.type!=='Livro')return;\n if(w.id==='historybook')", "if(!bibliografico(w))return;\n if(w.id==='historybook')")
one("if(w.type==='Livro'){\n  fontesLivro", "if(bibliografico(w)){\n  fontesLivro")
one("if(w.type!=='Livro'||w.id==='historybook')return false;", "if(!bibliografico(w)||w.id==='historybook')return false;")
one("acervoResumo.textContent=t.filter(w=>d[w.id]===true).length+' de '+t.length+' fichas marcadas como tenho exemplar · '+t.filter(w=>p[w.id]?.status==='concluido').length+' concluídas. A contagem inclui volumes e antologias que se sobrepõem; não representa o número de textos únicos.';",
 """const a=catalog.filter(w=>w.type===TIPO_ACADEMICO),z=catalog.filter(w=>w.type===TIPO_ESTUDO);
 const possui=x=>x.filter(w=>d[w.id]===true).length,lidas=x=>x.filter(w=>p[w.id]?.status==='concluido').length;
 acervoResumo.replaceChildren(
  el('span','Coleção literária: '+possui(t)+' de '+t.length+' fichas marcadas como tenho exemplar · '+lidas(t)+' concluídas.'),document.createElement('br'),
  el('span','Filologia, arte e compilações de Tolkien: '+possui(a)+' de '+a.length+' fichas · '+lidas(a)+' concluídas.'),document.createElement('br'),
  el('span','Estudos sobre Tolkien (terceiros): '+possui(z)+' de '+z.length+' fichas · '+lidas(z)+' concluídas.'),document.createElement('br'),
  el('span','Balanço bibliográfico: '+(t.filter(w=>w.id!=='historyhobbit').length+a.length)+' fichas de obras, edições, traduções ou arte com participação de Tolkien; '+z.length+' estudos de terceiros; e A História de O Hobbit (estudo editorial de John D. Rateliff com manuscritos de Tolkien, já na coleção literária). O índice geral da História da Terra-média é uma ficha adicional.'),document.createElement('br'),
  el('span','As fichas podem incluir volumes e antologias que se sobrepõem, não textos únicos.'));
 """)
one("if(filtroAcervo.value!=='all')kind.value='Livro';render()", "if(filtroAcervo.value!=='all'&&!tipoBibliografico(kind.value))kind.value='Livro';render()")
one("if(kind.value!=='Livro'&&kind.value!=='all'){group.value='all';filtroAcervo.value='all'}render()",
 "if(!tipoBibliografico(kind.value)&&kind.value!=='all'){group.value='all';filtroAcervo.value='all'}else if(group.value!=='all'&&kind.value!=='all'&&!catalog.some(w=>w.type===kind.value&&w.group===group.value))group.value='all';render()")
one("if(group.value!=='all')kind.value='Livro';render()", "if(group.value!=='all'){const w=catalog.find(x=>x.group===group.value&&bibliografico(x));if(w)kind.value=w.type}render()")
one("normLivro([w.title,w.original,w.kind,w.group,...(protegida?[]:[w.era,w.note])]", "normLivro([w.title,w.original,w.editor,w.kind,w.group,...(protegida?[]:[w.era,w.note])]")
one("return catalog.filter(w=>w.type==='Livro'&&normLivro([w.title,w.original].filter(Boolean).join(' ')).includes(term))",
 "return catalog.filter(w=>bibliografico(w)&&normLivro([w.title,w.original,w.editor].filter(Boolean).join(' ')).includes(term))")
one("if(w.kind)panel.append(el('p','Classificação: '+w.kind));",
 "if(w.kind)panel.append(el('p','Classificação: '+w.kind));\n if(w.type===TIPO_ESTUDO)panel.append(el('p','Autoria de terceiros. Estudo sobre Tolkien, não texto literário original seu.'));\n if(w.type===TIPO_ACADEMICO)panel.append(el('p','Trabalho de Tolkien como autor, editor, tradutor ou artista, conforme indicado. Não representa necessariamente uma narrativa original de Arda.'));")
one("panel.append(el('p','O Atlas não distribui PDFs integrais de edições comerciais.",
 "const gallery=BIBLIO_GALERIAS[w.id];if(gallery){const p=el('p');p.append(linkLivro(gallery[0],gallery[1]));panel.append(p)}\n panel.append(el('p','O Atlas não distribui PDFs integrais de edições comerciais.")
# Relações recíprocas úteis, sem alterar dados embutidos da primeira fase.
# O livro/guia da arte e a edição filológica são separados por autoria.
one("const byKey=new Map(catalog.map(x=>[x.id,x]));",
 """for(const [oldid,linkid,note] of [
 ['gawainbook','academ_gawain1925','A edição crítica de 1925 é distinta desta tradução de 1975.'],
 ['treeleafbook','anth_reader','The Tolkien Reader também reúne Folha de Cisco e Sobre Estórias de Fadas.'],
 ['bombadilbook','anth_reader','The Tolkien Reader também contém os poemas de Bombadil.'],
 ['gilesbook','anth_reader','O conto também integra The Tolkien Reader.']
 ]){const v=BIBLIO_SOBREPOSICAO[oldid];if(v)BIBLIO_SOBREPOSICAO[oldid]=[v[0]+' '+note,[...v[1],linkid]];else BIBLIO_SOBREPOSICAO[oldid]=[note,[linkid]]}
 const byKey=new Map(catalog.map(x=>[x.id,x]));""")
for n,old in zip(('BIBLIO_V2','BIBLIO_NOTURNA'),prior):
 assert re.search(r'const '+n+r'=(.*?);\n',f).group(1)==old
p.write_text(s[:b]+f+s[e:],encoding='utf-8')
print('Bibliografia acadêmica/artística integrada: 9 trabalhos de Tolkien e 11 estudos de terceiros, 48 fichas antigas intactas, 3 trilhas novas.')
