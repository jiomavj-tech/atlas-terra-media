#!/usr/bin/env python3
"""Revisão editorial de Fé e Filosofia: fundamentos oficiais e novos ensaios.

Uso: python tools/revisao_noturna/teologia_integrar.py [index.html]
Não altera DATA nem LIBRARY, versões, outros scripts ou imagens.
"""
from pathlib import Path
import collections
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
FILE = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'index.html'
VATICAN = 'https://www.vatican.va/archive/cathechism_po/index_new/'
# Páginas oficiais verificadas, agrupadas por capítulos. Os parágrafos exatos
# estão no rótulo; não se inventam âncoras que a página não oferece.
SECTIONS = [
    (50,141,'p1s1c2_50-141_po.html'), (142,184,'p1s1c3_142-184_po.html'),
    (198,421,'p1s2c1_198-421_po.html'), (422,682,'p1s2cap2_422-682_po.html'),
    (683,1065,'p1s2cap3_683-1065_po.html'), (1135,1209,'p2s1cap2_1135-1209_po.html'),
    (1210,1419,'p2s2cap1_1210-1419_po.html'), (1420,1532,'p2s2cap1_1420-1532_po.html'),
    (1533,1666,'p2s2cap3_1533-1666_po.html'), (1667,1690,'p2s2cap4_1667-1690_po.html'),
    (1699,1876,'p3s1cap1_1699-1876_po.html'), (1877,1948,'p3s1cap2_1877-1948_po.html'),
    (1949,2051,'p3s1cap3_1949-2051_po.html'), (2052,2082,'p3s2-intr_2052-2082_po.html'),
    (2083,2195,'p3s2cap1_2083-2195_po.html'), (2196,2557,'p3s2cap2_2196-2557_po.html'),
    (2558,2565,'p4-intr_2558-2565_po.html'), (2650,2696,'p4s1cap2_2650-2696_po.html'),
    (2697,2758,'p4s1cap3_2697-2758_po.html'), (2759,2865,'p4s2_2759-2865_po.html')
]
LETTER_LINKS = {
    131: ('Tolkien Estate — Carta 131 a Milton Waldman (seleção autoral em inglês)', 'https://www.tolkienestate.com/letters/letter-to-milton-waldman-publisher-1951/'),
    212: ('Tolkien Estate — Carta 212 a Rhona Beare (seleção autoral em inglês)', 'https://www.tolkienestate.com/letters/letter-to-a-reader-rhona-beare-oct-1958/'),
    246: ('Tolkien Estate — Carta 246 a Eileen Elgar (seleção autoral em inglês)', 'https://www.tolkienestate.com/letters/letter-to-eileen-elgar-september-1963/'),
}
SUMMA_LINKS = {
    ('I',48): '1048', ('II-II',47): '3047', ('I-II',94): '2094', ('I-II',18): '2018',
}

def getconst(seg, name):
    m = re.search(r'const '+name+r'\s*=\s*', seg)
    assert m, name
    val, n = json.JSONDecoder().raw_decode(seg[m.end():])
    return val, m.end(), m.end()+n

def setconst(seg, name, value):
    _, a, b = getconst(seg, name)
    return seg[:a]+js(value)+seg[b:]

def js(value):
    return json.dumps(value, ensure_ascii=False, separators=(',',':')).replace('</','<\\/')

def once(text, a, b):
    assert text.count(a)==1, a[:100]
    return text.replace(a,b,1)

def catechism(basis):
    """Somente os números já citados após CIC; nenhum versículo é confundido com CIC."""
    match = re.search(r'\bCIC\s*',basis)
    if not match:
        return []
    groups = collections.OrderedDict()
    numbers=[]
    for part in basis[match.end():].split(';'):
        if not re.fullmatch(r'\s*\d+\s*(?:[–—-]\s*\d+)?(?:\s*,\s*\d+\s*(?:[–—-]\s*\d+)?)*\s*',part):
            break
        numbers.extend(re.findall(r'(\d+)\s*(?:[–—-]\s*(\d+))?',part))
    assert numbers, basis
    for start,end in numbers:
        first,last = int(start),int(end or start)
        assert first<=last, (basis,first,last)
        hits=[(max(lo,first),min(hi,last),path) for lo,hi,path in SECTIONS if lo<=last and hi>=first]
        assert sum(b-a+1 for a,b,_ in hits)==last-first+1, (basis,first,last)
        for a,b,path in hits:
            label=str(a) if a==b else f'{a}–{b}'
            if label not in groups.setdefault(path,[]): groups[path].append(label)
    return [['CIC §§ '+', '.join(nums)+' — Catecismo oficial (português)', VATICAN+path] for path,nums in groups.items()]

def authorities(row):
    basis=row[7]
    links=[]
    # Somente as cartas de que o Estate publica a seleção pertinente.
    for num,src in LETTER_LINKS.items():
        if re.search(r'\bCartas?\s+\d+(?:\s+e\s+\d+)*',row[4]+'; '+basis):
            for m in re.finditer(r'\bCartas?\s+(\d+(?:\s+e\s+\d+)*)',row[4]+'; '+basis):
                if str(num) in re.findall(r'\d+',m[1]):
                    links.append(list(src)); break
    # Questões da Suma cuja página individual foi confirmada nesta revisão.
    for (part,num),code in SUMMA_LINKS.items():
        if re.search(r'Suma Teológica '+part+r',\s*q\.\s*'+str(num)+r'\b',basis):
            links.append([f'Santo Tomás de Aquino — Suma Teológica {part}, q. {num} (tradução inglesa histórica)',f'https://www.newadvent.org/summa/{code}.htm'])
    if row[0].startswith('vatican-film-'):
        links.append(['São João Paulo II — discurso sobre o centenário do cinema (contexto; não é a lista dos 45 filmes)', 'https://www.vatican.va/content/john-paul-ii/en/speeches/1995/march/documents/hf_jp-ii_spe_19950317_plen-pccs.html'])
    if row[0]=='carta43':
        links.append(['Tolkien Estate — trecho da Carta 43 sobre a história familiar (não inclui todo o conselho eucarístico)', 'https://www.tolkienestate.com/letters/michael-tolkien-6-8-mar-1941/'])
    return links

def main():
    text=FILE.read_text(encoding='utf-8')
    a=text.index('<script id="atlas-fe-script">')
    b=text.index('</script>',a)
    seg=text[a:b]
    rows=getconst(seg,'DATA')[0]
    essays=getconst(seg,'ESSAYS')[0]
    classes=getconst(seg,'CLASSIFICATION')[0]
    new=json.loads((Path(__file__).parent/'teologia_ensaios.json').read_text(encoding='utf-8'))
    ids={r[0] for r in rows}
    assert len(ids)==len(rows) and new.keys()<=ids
    for k,entries in new.items():
        assert len(entries)>=2 and all(len(x)==2 and all(isinstance(s,str) and s.strip() for s in x) for x in entries),k
        # Não sobrescreve ensaios existentes, nem uma edição futura já revisada.
        essays.setdefault(k,entries)
    for row in rows:
        if row[0] not in classes:
            classes[row[0]]='Narrativa ficcional; interpretação comparativa, não identificação doutrinal'
    # Manter os rótulos autorais já mais específicos; enriquecer estudos cuja
    # intenção tem evidência documental direta.
    for key,label in {
        'gandalf':'Narrativa e Carta 156; comparação cristológica, não identidade',
        'eru':'Cosmologia ficcional; analogia metafísica, não descrição trinitária',
        'chama':'Cosmologia ficcional; analogia metafísica, não identificação do Espírito Santo',
        'bombadil':'Narrativa e Carta 144; interpretação aberta, identidade não definida',
        'lewis':'Contexto biográfico; comparação filosófica, não identidade confessional',
        'fe':'Analogia literária de confiança; fé teologal não atribuída ao personagem',
        'esperanca':'Analogia literária; esperança teologal não atribuída ao personagem',
        'caridade':'Analogia de amizade e serviço; caridade infusa não atribuída ao personagem'
    }.items():
        if key in ids and classes.get(key,'').startswith('Narrativa ficcional;'):
            classes[key]=label
    refs={}
    for row in rows:
        x=catechism(row[7])+authorities(row)
        if x: refs[row[0]]=x
    seg=setconst(seg,'CLASSIFICATION',classes)
    seg=setconst(seg,'ESSAYS',essays)
    if 'const FUNDAMENTOS_OFICIAIS=' in seg:
        seg=setconst(seg,'FUNDAMENTOS_OFICIAIS',refs)
    else:
        seg=once(seg,'const ESSAYS=', 'const FUNDAMENTOS_OFICIAIS='+js(refs)+';\nconst ESSAYS=')
        seg=once(seg,"para(a,'Fundamentação para aprofundar',d[7]);",
                 "para(a,'Fundamentação para aprofundar',d[7]);if(FUNDAMENTOS_OFICIAIS[d[0]]){const box=el('div',undefined,a);box.className='af-fundamentos-oficiais';el('h4','Consultar fontes e documentos',box);FUNDAMENTOS_OFICIAIS[d[0]].forEach(([nome,url])=>{const p=el('p',undefined,box),l=el('a',nome,p);l.href=url;l.target='_blank';l.rel='noopener noreferrer'})}")
    # Validar dados preservados.
    assert getconst(seg,'DATA')[0]==rows
    text2=text[:a]+seg+text[b:]
    if text2!=text: FILE.write_text(text2,encoding='utf-8')
    print(f'{len(rows)} fichas preservadas; {len(essays)} ensaios aprofundados; {len(classes)} naturezas explícitas; {len(refs)} fichas com {sum(map(len,refs.values()))} referências oficiais/adicionais.')
    print('Fichas com CIC:',sum(bool(catechism(row[7])) for row in rows))
if __name__=='__main__':
    main()

