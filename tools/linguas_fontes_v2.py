"""Enriquece exclusivamente as referências de 62 fichas do catálogo linguístico.
Uso na raiz: python tools/linguas_fontes_v2.py. Não baixa nem incorpora textos externos.
As referências bibliográficas indicam onde consultar Tolkien, não acesso integral à obra.
"""
from pathlib import Path
from urllib.parse import quote
import json

DATA = Path("tools/linguas_fontes_v2.txt")
INDEX = Path("index.html")
ORIGINAL = """function fichaLinguistica(l){
  const a=entry(l[0],[l[1]+' · '+l[4],l[2],l[3]]);
  fonteFicha(a,'Fonte e documentação',fontesLing.get(l[0])||'https://eldamo.org/content/languages/index.html');
}"""
START = "// atlas-fontes-individuais-v2:inicio"
END = "// atlas-fontes-individuais-v2:fim"

def endereco(spec):
    kind, value = spec.split(":", 1)
    if kind == "E":
        return ["Eldamo — índice linguístico, edição de Paul Strack", "https://eldamo.org/content/language-pages/lang-"+value+".html"]
    if kind == "W":
        return ["Eldamo — verbete e documentação editorial", "https://eldamo.org/content/words/word-"+value+".html"]
    if kind == "T":
        return ["Tolkien Gateway — estudo ou contexto enciclopédico", "https://tolkiengateway.net/wiki/"+quote(value, safe="_#-")]
    if kind == "H":
        return ["Projeto moderno — material de estudo (não canônico)", value]
    raise ValueError(spec)

def carregar():
    refs = {}
    for line in DATA.read_text(encoding="utf-8").splitlines():
        if not line.strip(): continue
        parts = line.split("|")
        assert 4 <= len(parts) <= 6, line
        nome, fonte, bib, nota = parts[:4]
        adicionais = parts[4:5]
        contexto = parts[5] if len(parts) == 6 else ""
        assert nome not in refs and nota
        links = [endereco(fonte)] + [endereco(s) for s in adicionais if s]
        refs[nome] = {"bibliografia":None if bib=="-" else bib, "nota":nota, "links":links}
        if contexto: refs[nome]["contexto"] = contexto
        assert all(u.startswith("https://") and not u.endswith("/languages/index.html") for _,u in links)
    assert len(refs) == 62 and sum(r["bibliografia"] is None for r in refs.values()) == 6
    return refs

def integrar():
    before = INDEX.read_bytes()
    a = before.index(b'<script id="atlas-linguas-script">')
    z = before.index(b"</script>",a)+len(b"</script>")
    fragment = before[a:z].decode()
    refs = carregar()
    js = """
function fichaLinguistica(l){
  const r=FONTES_INDIVIDUAIS_V2[l[0]];
  const a=entry(l[0],[l[1]+' · '+l[4],r?.contexto||l[2],l[3]]);
  if(!r){
    node('p','Referência individual ainda não revisada.',a);
    if(fontesLing.has(l[0]))fonteFicha(a,'Fonte anterior — a revisar',fontesLing.get(l[0]));
    return;
  }
  node('p',r.nota,a);
  node('p',r.bibliografia?'Bibliografia de J.R.R. Tolkien para consulta: '+r.bibliografia+'. Os links a seguir são comentários, índices ou material editorial; não reproduzem a edição original.':'Reconstrução moderna: sem atribuição de autoria a J.R.R. Tolkien.',a);
  for(const [label,url] of r.links)fonteFicha(a,r.bibliografia?label:'Reconstrução moderna — '+label,url);
}
"""
    replacement=START+"\nconst FONTES_INDIVIDUAIS_V2="+json.dumps(refs,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+";\n"+js+END
    if START in fragment:
        assert fragment.count(START)==1 and fragment.count(END)==1
        i=fragment.index(START); j=fragment.index(END,i)+len(END)
        fragment=fragment[:i]+replacement+fragment[j:]
    else:
        assert fragment.count(ORIGINAL)==1,"Ficha linguística foi alterada por outra mudança; rever pontos de integração"
        fragment=fragment.replace(ORIGINAL,replacement,1)
    new=fragment.encode()
    after=before[:a]+new+before[z:]
    INDEX.write_bytes(after)
    assert after[:a]==before[:a] and after[a+len(new):]==before[z:]
    print(f"OK — {len(refs)} fichas com referências individuais, {sum(len(r['links']) for r in refs.values())} links.")

if __name__ == "__main__":
    integrar()

