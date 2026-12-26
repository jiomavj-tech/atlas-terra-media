#!/usr/bin/env python3
"""Segunda revisão editorial: completar os aprofundamentos do núcleo Tolkien.
Rodar após teologia_integrar.py. Acrescenta links autorais/acadêmicos confirmados;
mantém fichas e links originais.
"""
from pathlib import Path
import json
import sys
from teologia_integrar import getconst,setconst,ROOT

FILE=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'index.html'
SOURCES={
    'noturno-vt43': ['E.L.F. — edição 43 de Vinyar Tengwar (PDF autorizado pelo Tolkien Estate)', 'https://www.elvish.org/VT/sample.html'],
    'noturno-vt43pdf': ['Vinyar Tengwar 43 — PDF de 40 páginas: três orações em quenya', 'https://www.elvish.org/VT/VT43sample.pdf'],
    'noturno-jonas': ['Brendan Wolfe (2014) — Tolkien’s Translation of Jonah; University of St Andrews, dados e resumo acadêmico', 'https://research-portal.st-andrews.ac.uk/en/publications/tolkiens-translation-of-jonah/'],
    'noturno-lewis-conversa': ['Site oficial C. S. Lewis — testemunho da conversão em cartas (1931)', 'https://www.cslewis.com/lewis-on-tolkien-3/'],
    'noturno-priscilla': ['Tolkien Estate — carta a Priscilla sobre a morte de C. S. Lewis (26/11/1963)', 'https://www.tolkienestate.com/letters/priscilla-tolkien-26-nov-1963/'],
    'noturno-edith': ['Tolkien Estate — carta a Christopher sobre Edith e Lúthien (11/07/1972)', 'https://www.tolkienestate.com/letters/christopher-tolkien-11-july-1972/'],
    'noturno-war1944': ['Tolkien Estate — carta a Christopher sobre guerra, fé e coragem (30/04/1944)', 'https://www.tolkienestate.com/letters/christopher-tolkien-30-apr-1944/'],
    'noturno-war1945': ['Tolkien Estate — carta a Christopher sobre guerra e o romance (30/01/1945)', 'https://www.tolkienestate.com/letters/christopher-tolkien-30-jan-1945/'],
    'noturno-timeline': ['Tolkien Estate — cronologia biográfica 1892–1949', 'https://www.tolkienestate.com/life/timeline-1892-1949/'],
    'noturno-bretherton': ['Tolkien Estate — carta a Christopher Bretherton sobre composição do legendário (16/07/1964)', 'https://www.tolkienestate.com/letters/letter-to-christopher-bretherton-a-reader-16-july-1964/'],
    'noturno-phelps': ['Tolkien Estate — carta a Carole Batten-Phelps (1971): recepção do caráter religioso da obra', 'https://www.tolkienestate.com/letters/letter-to-carole-batten-phelps-a-reader-autumn-1971/'],
    'noturno-waldman': ['Tolkien Estate — texto autoral da Carta 131', 'https://www.tolkienestate.com/letters/letter-to-milton-waldman-publisher-1951/'],
    'noturno-beare': ['Tolkien Estate — texto autoral da Carta 212', 'https://www.tolkienestate.com/letters/letter-to-a-reader-rhona-beare-oct-1958/']
}
MAP={
    'tolkien-ataremma':['noturno-vt43','noturno-vt43pdf'],
    'tolkien-jonas':['noturno-jonas'],
    'addisons-walk':['noturno-lewis-conversa'],
    'lewis':['noturno-lewis-conversa','noturno-priscilla'],
    'inklings':['noturno-priscilla','noturno-timeline'],
    'edith':['noturno-edith'],
    'guerra':['noturno-war1944','noturno-war1945'],
    'mabel':['noturno-timeline'],
    'morgan':['noturno-timeline','noturno-edith'],
    'oratorio':['noturno-timeline'],
    'filologo':['noturno-bretherton'],
    'lingua-mito':['noturno-waldman','noturno-bretherton'],
    'carta142':['noturno-phelps','noturno-waldman'], # outras cartas contextualizam, não são Carta 142
    'religiao-arda':['noturno-waldman','noturno-phelps'],
    'dom-homens':['noturno-beare'],
    'miriel':['noturno-beare'],
    'arda-maculada':['noturno-beare'],
    'arda-nao-maculada':['noturno-beare'],
    'manwe':['noturno-beare'],
    'reencorporacao':['noturno-beare'],
    'nazgul':['noturno-beare'],
    'carta186':['noturno-waldman'],
    'carta213':['noturno-phelps'], # testemunho de outro leitor, não é a Carta 213
}
def main():
    text=FILE.read_text(encoding='utf-8')
    a=text.index('<script id="atlas-fe-script">')
    b=text.index('</script>',a)
    seg=text[a:b]
    rows=getconst(seg,'DATA')[0]
    essays=getconst(seg,'ESSAYS')[0]
    sources=getconst(seg,'SOURCES')[0]
    extras=getconst(seg,'EXTRA_SOURCES')[0]
    ids={r[0] for r in rows}
    new=json.loads((Path(__file__).parent/'teologia_ensaios_2.json').read_text(encoding='utf-8'))
    assert new.keys()<=ids and MAP.keys()<=ids
    for k,parts in new.items():
        assert len(parts)>=2 and all(len(x)==2 and all(isinstance(z,str) and z.strip() for z in x) for x in parts),k
        essays.setdefault(k,parts)
    for key,src in SOURCES.items():
        assert key not in sources or sources[key]==src
        sources[key]=src
    existing_refs=getconst(seg,'FUNDAMENTOS_OFICIAIS')[0]
    for id,keys in MAP.items():
        trail=extras.setdefault(id,[])
        known={sources[k][1] for k in trail} | {v[1] for v in existing_refs.get(id,[])} | {sources[next(r[9] for r in rows if r[0]==id)][1]}
        for key in keys:
            if sources[key][1] not in known:
                trail.append(key)
                known.add(sources[key][1])
    # Confirma toda ficha de Tolkien existente; o restante é cinema/cultura.
    original={r[0] for r in rows if not r[0].startswith(('nerd-','pop-','vatican-film-'))}
    assert original<=essays.keys(),sorted(original-essays.keys())
    for nome,value in [('ESSAYS',essays),('SOURCES',sources),('EXTRA_SOURCES',extras)]:
        seg=setconst(seg,nome,value)
    assert getconst(seg,'DATA')[0]==rows
    out=text[:a]+seg+text[b:]
    if out!=text:FILE.write_text(out,encoding='utf-8')
    print(f'{len(rows)} fichas preservadas; {len(original)} fichas Tolkien aprofundadas ({len(essays)} ensaios totais); {len(SOURCES)} fontes autorais/acadêmicas adicionais verificadas.')
if __name__=='__main__':main()

