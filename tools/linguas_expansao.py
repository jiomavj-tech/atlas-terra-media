"""Integra catálogo, história, gramática e consulta assistida sem reescrever o Atlas."""
from pathlib import Path
import json

p=Path('index.html')
b=p.read_bytes()
if b'// Expans\xc3\xa3o lingu\xc3\xadstica:' in b:
    print('Expansão já integrada.')
    raise SystemExit(0)
a=b.index(b'<script id="atlas-linguas-script">')
z=b.index(b'</script>',a)+len(b'</script>')
fragment=b[a:z].decode('utf-8')
def one(old,new):
    global fragment
    assert fragment.count(old)==1, (old[:100],fragment.count(old))
    fragment=fragment.replace(old,new,1)
data=json.loads(Path('tools/linguas_expansao.json').read_text())
script=Path('tools/linguas_expansao.js').read_text()
script=script.replace('__ATLAS_LINGUAS_DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
one("let current='Línguas';",script+"\nlet current='Línguas';")
one("['Línguas','Dicionário','Léxico','Frases','Nomes','Personagens','Reinos','Origens','Escritas','Pronúncia','Treino','Fontes']","['Línguas','Dicionário','Léxico','Frases','Nomes','Personagens','Reinos','Origens','Escritas','Pronúncia','Gramática','Conjugação','Tradução assistida','Treino','Fontes']")
one("q.disabled=!['Línguas','Dicionário','Léxico','Frases','Nomes','Personagens','Reinos'].includes(current)","q.disabled=!['Línguas','Dicionário','Léxico','Frases','Nomes','Personagens','Reinos','Gramática','Conjugação'].includes(current)")
one("rows.forEach(l=>entry(l[0],[l[1]+' · '+l[4],l[2],l[3]]))","rows.forEach(fichaLinguistica)")
one("if(current==='Personagens'){const rows=PEOPLE.filter(p=>norm(p.join(' ')).includes(norm(q.value.trim())));node('p','Relações selecionadas; não é uma lista de todas as línguas dominadas.',out);rows.forEach(p=>entry(p[0],[p[1],p[2]]))}","if(current==='Personagens')pessoasLinguas();")
one("if(current==='Treino'){quizPanel();glyphQuiz()}","if(current==='Treino'){quizPanel();glyphQuiz()}\nif(current==='Gramática')estudoLinguistico('gramatica');\nif(current==='Conjugação')estudoLinguistico('conjugacao');\nif(current==='Tradução assistida')consultaAssistida();")
one("if(current==='Origens'){entry(","if(current==='Origens'){historiaLinguistica();entry(")
# Mobile textarea matches the app's colors and respects the dialog width.
one("const EXPANSAO=", "const cssExp=document.createElement('style');cssExp.textContent='#atlasAssTexto{display:block;width:100%;max-width:100%;padding:10px;border-radius:9px;border:1px solid #8c784b;background:#0f1f19;color:#f1e2bb;font:inherit;resize:vertical} #atlasAssResultado{margin-top:12px}';document.head.append(cssExp);\nconst EXPANSAO=")
new=fragment.encode()
p.write_bytes(b[:a]+new+b[z:])
assert p.read_bytes()[:a]==b[:a] and p.read_bytes()[a+len(new):]==b[z:]
print('Expansão integrada; conteúdo fora do módulo preservado byte a byte.')
