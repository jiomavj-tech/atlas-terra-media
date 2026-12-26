"""Complementa o catálogo Rocco temporariamente em manutenção com edição digital oficial."""
from pathlib import Path
from teologia_integrar import getconst,setconst
p=Path('index.html')
s=p.read_text(encoding='utf-8')
a=s.index('<script id="atlas-fe-script">')
b=s.index('</script>',a)
seg=s[a:b]
sources=getconst(seg,'SOURCES')[0]
extra=getconst(seg,'EXTRA_SOURCES')[0]
where=getconst(seg,'ONDE')[0]
id='nerd-harry-potter';key='nerd-harry-potter-epub-autorizado'
src=['Edição digital comercial em português — Pottermore Publishing, Kobo (EPUB com DRM; não PDF gratuito)','https://www.kobo.com/br/pt/ebook/harry-potter-e-as-reliquias-da-morte']
assert id in where and 'rocco.com.br' in where[id][1]
assert key not in sources or sources[key]==src
sources[key]=src
trail=extra.setdefault(id,[])
if key not in trail:trail.append(key)
for name,value in [('SOURCES',sources),('EXTRA_SOURCES',extra)]:seg=setconst(seg,name,value)
p.write_text(s[:a]+seg+s[b:],encoding='utf-8')
assert getconst(seg,'SOURCES')[0][key]==src and key in getconst(seg,'EXTRA_SOURCES')[0][id]
print('Edição Kobo autorizada em português acrescentada como alternativa ao catálogo Rocco.')
