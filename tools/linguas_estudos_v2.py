"""Acrescenta estudos e palavras de concepções históricas sem substituir fichas existentes."""
from pathlib import Path
import json
import re

p = Path('index.html')
before = p.read_bytes()
data = json.loads(Path('tools/linguas_estudos_v2.json').read_text(encoding='utf-8'))
marker = '// Estudos linguísticos v2 — histórico separado'
if marker.encode() in before:
    print('Estudos v2 já integrados.')
    raise SystemExit(0)

def js(x):
    return json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def block(raw, name, transform):
    # A tag e os bytes de todos os demais módulos permanecem intactos.
    m = re.search(rb'<script id="' + name.encode() + rb'"[^>]*>(.*?)</script>', raw, re.S)
    assert m and len(re.findall(rb'<script id="' + name.encode() + rb'"[^>]*>', raw)) == 1, name
    content = m.group(1).decode('utf-8')
    newer = transform(content).encode('utf-8')
    return raw[:m.start(1)] + newer + raw[m.end(1):]

def change(fragment, old, replacement):
    assert fragment.count(old) == 1, (old[:80], fragment.count(old))
    return fragment.replace(old, replacement, 1)

def lexical_data(fragment):
    base = json.loads(fragment)
    keys = {(r[0], r[1]) for r in base}
    new = data['verbetes']
    assert all(len(r) == 7 and r[4] == 0 and r[5].startswith('https://eldamo.org/') and (r[0],r[1]) not in keys for r in new)
    assert len({(r[0],r[1]) for r in new}) == len(new)
    end = fragment.rfind(']')
    assert end > 0
    # Sem reformatar nem reserializar os 5.865 registros existentes.
    output = fragment[:end] + ',' + js(new)[1:-1] + fragment[end:]
    assert json.loads(output) == base + new
    return output

labels = "eq:'Qenya inicial (histórico)',g:'Gnomish / Goldogrin (histórico)',n:'Noldorin (histórico)',ilk:'Ilkorin / Doriathrin (histórico)'"
historic = "['eq','g','n','ilk']"

def lexico(fragment):
    fragment = change(fragment, "const NOMES={", "const NOMES={" + labels + ",")
    fragment = change(fragment, " só palavras das obras publicadas", " só verbetes das obras narrativas (exclui manuscritos históricos)")
    fragment = change(fragment, "sel.onchange=()=>{lang=sel.value;lim=120;redo()}", "sel.onchange=()=>{lang=sel.value;if("+historic+".includes(lang))soPt=false;lim=120;redo()}")
    fragment = change(fragment, " · ⁂ = fora das obras publicadas", " · ⁂ = notas, rascunhos e manuscritos históricos; não se misturam as concepções antigas com as línguas tardias")
    fragment = change(fragment, "Tradução da glosa feita para o Atlas a partir do inglês do Eldamo.'}});",
       "Tradução da glosa feita para o Atlas a partir do inglês do Eldamo.'}if(r[5]){node('span','Manuscrito histórico de Tolkien; não confundir com etapas internas da Terra-média.',a).className='al-lexmeta';const src=node('a','Fonte: '+r[6],a);src.href=r[5];src.target='_blank';src.rel='noopener noreferrer';src.style.color='#e6cf8b';src.style.overflowWrap='anywhere'}});")
    return fragment

def painel(fragment):
    cards = {k:data[k] for k in ('gramatica','conjugacao')}
    fragment = change(fragment, "const fontesLing=new Map();", marker+"\nconst ESTUDOS_V2="+js(cards)+";\nEXPANSAO.gramatica.push(...ESTUDOS_V2.gramatica);\nEXPANSAO.conjugacao.push(...ESTUDOS_V2.conjugacao);\nconst fontesLing=new Map();")
    fragment = change(fragment, "const labels={ad:", "const labels={" + labels + ",ad:")
    fragment = change(fragment, "Somente verbetes das obras publicadas", "Somente verbetes das obras narrativas (exclui manuscritos históricos)")
    fragment = change(fragment, "const button=node('button','Consultar',a);", "lang.addEventListener('change',()=>{if("+historic+".includes(lang.value))chk.checked=false;});\n  const button=node('button','Consultar',a);")
    fragment = change(fragment, "r[4]?'obra publicada':'notas/rascunhos de Tolkien') );});", "r[5]?'manuscrito histórico de Tolkien':r[4]?'obra narrativa publicada':'notas/rascunhos de Tolkien') );if(r[5])fonteFicha(box,'Fonte: '+r[6],r[5]);});")
    fragment = change(fragment, "Não infere flexões, mutações, sintaxe nem significados desconhecidos.", "Não infere flexões, mutações, sintaxe nem significados desconhecidos. As quatro variedades históricas são pesquisadas separadamente das línguas tardias.")
    return fragment

after = block(before, 'atlas-lexico-dados', lexical_data)
after = block(after, 'atlas-lexico-script', lexico)
after = block(after, 'atlas-linguas-script', painel)

# Garante que todo o conteúdo fora dos três scripts afetados é idêntico.
def without_target(raw):
    for name in ('atlas-lexico-dados','atlas-lexico-script','atlas-linguas-script'):
        raw = block(raw, name, lambda _: '')
    return raw

assert without_target(after) == without_target(before)
p.write_bytes(after)
print(f'Integrados {len(data["verbetes"])} verbetes históricos, {len(data["gramatica"])} cartões de gramática e {len(data["conjugacao"])} de conjugação; módulos externos preservados byte a byte.')
