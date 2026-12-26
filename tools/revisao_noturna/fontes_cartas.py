"""Qualifica as referências das cartas e liga ao registro editorial português.
Não transcreve as cartas, nem presume que a seleção digital seja integral."""
from pathlib import Path
from teologia_integrar import getconst,setconst
P=Path(__file__).resolve().parents[2]/'index.html'
s=P.read_text(encoding='utf-8')
a=s.index('<script id="atlas-fe-script">');b=s.index('</script>',a);seg=s[a:b]
rows=getconst(seg,'DATA')[0];sources=getconst(seg,'SOURCES')[0];extra=getconst(seg,'EXTRA_SOURCES')[0]
url='https://books.apple.com/br/book/as-cartas-de-j-r-r-tolkien/id6469051440'
key='cartas-edicao-br-2023'
label='Edição revisada e ampliada de As Cartas (HarperCollins Brasil, 2023) — ficha comercial em português, não carta integral gratuita'
sources[key]=[label,url]
online={'carta131','carta212','carta246','teo-carta1971'}
ausentes={'carta142','carta213','carta320','carta186','carta250','carta156','carta144'}
ids=online|ausentes|{'carta43'}
found=set()
for r in rows:
 if r[0] not in ids:continue
 id=r[0];found.add(id)
 if id in ausentes:
  nota='A seleção online do Tolkien Estate consultada não inclui esta carta específica. Consulte sua numeração na edição publicada; os demais links são contextualizações, não a íntegra desta carta.'
 elif id=='carta43':
  nota='O excerto autorizado do Tolkien Estate aborda a história familiar; não reproduz todo o conselho eucarístico discutido aqui. Para o restante, consulte a carta na edição publicada.'
 else:
  nota='O link direto do Tolkien Estate leva à seleção autoral dessa correspondência. A edição publicada é uma referência adicional; não se presume que a versão online reproduza todo o volume.'
 if nota not in r[5]:r[5]+=' '+nota
 trail=extra.setdefault(id,[])
 if key not in trail:trail.append(key)
assert found==ids
for n,v in [('DATA',rows),('SOURCES',sources),('EXTRA_SOURCES',extra)]:seg=setconst(seg,n,v)
s=s[:a]+seg+s[b:]
# A edição comercial brasileira também aparece no próprio catálogo, ao lado
# da seleção gratuita e do registro Google Play preexistentes.
dates=getconst(s,'BIBLIO_DATAS')[0]
dates['lettersbook']=[url,'Apple Books Brasil — edição digital comercial em português (2023; disponibilidade pode variar)']
s=setconst(s,'BIBLIO_DATAS',dates)
P.write_text(s,encoding='utf-8')
print(f'{len(ids)} referências de cartas qualificadas; catálogo em português com alternativa editorial.')
