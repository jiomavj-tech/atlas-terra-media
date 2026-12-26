#!/usr/bin/env python3
"""Acrescenta links públicos opacos e rotas de estudos sem substituir o roteador."""
from pathlib import Path
import re
P=Path(__file__).resolve().parents[2]/'index.html'
S=P.read_text(encoding='utf-8')
# Exponha somente IDs editoriais de DATA (não dados locais/progresso).
def bloco(id):
 a=S.index('<script id="'+id+'">');b=S.index('</script>',a)
 return a,b,S[a:b]
def put(a,b,part):
 global S
 S=S[:a]+part+S[b:]
a,b,seg=bloco('atlas-fe-script')
if 'ids:()=>DATA.map(d=>d[0])' not in seg:
 old='window.AtlasFe={open:open,'
 assert seg.count(old)==1
 seg=seg.replace(old,'window.AtlasFe={ids:()=>DATA.map(d=>d[0]),open:open,',1)
 put(a,b,seg)
# Insira o novo módulo depois que as duas APIs existem, imediatamente antes
# do roteador que lidará com as novas rotas.
mark='<script id="atlas-estudos-links-js">'
style="""<style id="atlas-estudos-links-css">
.atlas-study-share{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:8px 0 12px}
.atlas-study-share button{font:inherit;min-height:44px;max-width:100%;border:1px solid #bba76e;border-radius:8px;color:#f4eccd;background:#294537;padding:8px 12px;cursor:pointer;text-align:left}
.atlas-study-share-status{font-size:12px;color:#daddc9}
.atlas-study-share button:focus-visible{outline:3px solid #ecd18e;outline-offset:2px}
</style>"""
new=style+'\n'+mark+'\n'+Path(__file__).with_name('estudos_links.js').read_text(encoding='utf-8')+'</script>\n'
if mark in S:
 oldstyle='<style id="atlas-estudos-links-css">'
 aa=S.index(oldstyle);bb=S.index('</script>',S.index(mark,aa))+len('</script>')
 S=S[:aa]+new.rstrip()+S[bb:]
else:
 anchor='<script id="atlas-rotas-script">'
 assert S.count(anchor)==1
 assert S.index('<script id="atlas-fe-script">')<S.index(anchor) and S.index('<script id="atlas-estudos-busca-js">')<S.index(anchor)
 S=S.replace(anchor,new+anchor,1)
a,b,seg=bloco('atlas-rotas-script')
def patch(old,new):
 global seg
 if new in seg:return
 assert seg.count(old)==1,old[:110]
 seg=seg.replace(old,new,1)
patch("function rotaAtual(){const v=", "function rotaAtual(){const estudo=window.AtlasEstudosLinks?.rota();if(estudo)return estudo;const v=")
patch("if(r.startsWith('pessoa/')){const n=nomeDe(r.slice(7));", "if(window.AtlasEstudosLinks?.reconhece(r)){AtlasEstudosLinks.abrir(r,true)}\n  else if(r.startsWith('pessoa/')){window.AtlasEstudosLinks?.sair(r);const n=nomeDe(r.slice(7));")
patch("else{if(perfilAberto()&&r==='atlas-portraits')", "else{window.AtlasEstudosLinks?.sair(r);if(perfilAberto()&&r==='atlas-portraits')")
patch("new MutationObserver(agendar).observe(document.body,{attributes:true,attributeFilter:['data-view']});", "new MutationObserver(agendar).observe(document.body,{attributes:true,attributeFilter:['data-view']});\ndocument.addEventListener('atlas:estudo-rota',agendar);")
patch("const inicial=lerHash();\nhistory.replaceState({atlas:'atlas-home'},'','#'+(inicial.startsWith('pessoa/')?'atlas-home':atual));", "const inicial=lerHash(),estudoInicial=window.AtlasEstudosLinks?.reconhece(inicial);\nhistory.replaceState({atlas:'atlas-home'},'','#'+(inicial.startsWith('pessoa/')||estudoInicial?'atlas-home':atual));\nif(estudoInicial){atual='atlas-home';setTimeout(()=>AtlasEstudosLinks.abrir(inicial,true),0)}")
put(a,b,seg)
P.write_text(S,encoding='utf-8')
print('Links públicos para Fé e roteiros literários; rotas anteriores mantidas.')
