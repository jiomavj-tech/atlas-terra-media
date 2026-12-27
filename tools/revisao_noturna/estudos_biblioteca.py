"""Integra conexões editoriais internas entre fichas bibliográficas e estudos.
Não incorpora documentos, texto protegido nem links de arquivos privados."""
from pathlib import Path
import json,re
P=Path(__file__).resolve().parents[2]/'index.html';S=P.read_text(encoding='utf-8')
BASE=Path(__file__).parent
D=json.loads((BASE/'estudos_biblioteca.json').read_text())
a=S.index('id="atlas-fe-script"');b=S.index('</script>',a)
f= S[a:b]
faith={r[0] for r in json.loads(re.search(r'const DATA=(.*?);\n',f,re.S)[1])}
studies={r['id'] for r in json.loads((BASE/'estudos.json').read_text())}
books={'historybook'}
for name in ['BIBLIO_V2','BIBLIO_NOTURNA','BIBLIO_ACADEMICA_NOTURNA','BIBLIO_CATOLICA_NOTURNA','BIBLIO_BRASILEIRA','BIBLIO_PPR']:
 match=re.search('const '+name+r'=(\[.*?\]);',S,re.S)
 if match: books|={r['id'] for r in json.loads(match[1])}
 else: assert name in ('BIBLIO_BRASILEIRA','BIBLIO_PPR')
assert set(D['fe'])<=faith and set(D['estudo'])<=studies
for group in D.values():
 for ids in group.values():assert len(ids)==len(set(ids)) and set(ids)<=books
old='rotaId:()=>livroRota,limparRota:'
new='rotaId:()=>livroRota,fichaId:()=>fichaAtual?.id||\'\',limparRota:'
if new not in S:
 assert S.count(old)==1
 S=S.replace(old,new,1)
mark='<style id="atlas-bib-xref-css">'
css=mark+'''
.atlas-bib-xref{margin:12px 0;border:1px solid #bba76e;border-radius:8px;padding:9px 12px;background:#20372d;color:#f4ecd5;overflow-wrap:anywhere}
.atlas-bib-xref summary{cursor:pointer;color:#f2d68c;min-height:44px;align-content:center;font-weight:600}
.atlas-bib-xref li{margin:8px 0}
.atlas-bib-xref a{color:#f2d68c;text-decoration:underline;display:inline-block;padding:5px 0;min-height:32px}
.atlas-bib-xref small{color:#c4cfbf}
</style>'''
script='<script id="atlas-bib-xref-js">\n'+(BASE/'estudos_biblioteca.js').read_text().replace('__LIGACOES__',json.dumps(D,ensure_ascii=False,separators=(',',':')))+'\n</script>'
if mark in S:
 aa=S.index(mark);bb=S.index('</script>',S.index('<script id="atlas-bib-xref-js">',aa))+len('</script>');S=S[:aa]+css+'\n'+script+S[bb:]
else:
 anchor='<script id="atlas-rotas-script">'
 assert S.count(anchor)==1 and S.index('<script id="atlas-estudos-links-js">')<S.index(anchor)
 S=S.replace(anchor,css+'\n'+script+'\n'+anchor,1)
P.write_text(S,encoding='utf-8')
print(f"{len(D['fe'])} fichas e {len(D['estudo'])} roteiros com {sum(len(v) for g in D.values() for v in g.values())} conexões bibliográficas.")
