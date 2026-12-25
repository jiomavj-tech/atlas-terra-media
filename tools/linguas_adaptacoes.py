"""Integra a auditoria das 54 fichas de adaptações, só dentro do módulo linguístico."""
from pathlib import Path
import json

p=Path('index.html')
b=p.read_bytes()
marker=b'// Auditoria de adapta\xc3\xa7\xc3\xb5es:'
if marker in b:
    print('Auditoria já integrada.')
    raise SystemExit(0)
a=b.index(b'<script id="atlas-linguas-script">')
z=b.index(b'</script>',a)+len(b'</script>')
fragment=b[a:z].decode()
data=json.loads(Path('tools/linguas_adaptacoes.json').read_text())
names={r['nome'] for r in data}
assert len(data)==len(names)==54
# Valida a cobertura do catálogo atual, sem alterar o catálogo original.
end=b.index(b';window.atlasP1People=people;')
start=b.rindex(b'const people=',0,end)+len(b'const people=')
people=json.loads(b[start:end])
adapt={p['name'] for p in people if p.get('media') in ['Jogos','Filmes','Séries']}
assert names==adapt,(names-adapt,adapt-names)
encoded=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
script="""// Auditoria de adaptações: evidência pontual, hipótese cultural e lacunas.
const AUDITORIA_ADAPTACOES="""+encoded+""";
const fontesAdaptacao=new Map();
for(const r of AUDITORIA_ADAPTACOES){
 const pessoa=PEOPLE.find(p=>p[0]===r.nome);
 if(!pessoa||!adaptationNames.has(r.nome))continue;
 pessoa[1]=r.linguas;
 pessoa[2]=r.nota;
 certezaPessoa.set(r.nome,r.certeza);
 fontesAdaptacao.set(r.nome,r.fontes);
}
"""
def one(old,new):
    global fragment
    assert fragment.count(old)==1,(old[:100],fragment.count(old))
    fragment=fragment.replace(old,new,1)
one("function fichaPessoa(p){",script+"\nfunction fichaPessoa(p){")
one("if(fontesPessoa.has(p[0]))fonteFicha(a,'Fonte e contexto',fontesPessoa.get(p[0]));",
    "if(fontesAdaptacao.has(p[0]))for(const [label,url] of fontesAdaptacao.get(p[0]))fonteFicha(a,label,url);\n  else if(fontesPessoa.has(p[0]))fonteFicha(a,'Fonte e contexto',fontesPessoa.get(p[0]));")
new=fragment.encode()
p.write_bytes(b[:a]+new+b[z:])
assert p.read_bytes()[:a]==b[:a] and p.read_bytes()[a+len(new):]==b[z:]
print('54 fichas revisadas; conteúdo fora do módulo intacto.')
