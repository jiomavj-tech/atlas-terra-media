#!/usr/bin/env python3
"""Quarta revisão: 22 novas fichas aprofundadas de Tolkien e pesquisas.
Preserva os IDs e estudos anteriores; acrescenta referências acadêmicas
e editoriais autorizadas, sem incorporar obras integrais.
"""
from pathlib import Path
import json,sys
from teologia_integrar import getconst,setconst,catechism,authorities,ROOT
FILE=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'index.html'
SUPPLEMENTAL={
 'teo-jtr-virtudes':['Martina Juričková — Faith, Hope, and Despair in Tolkien’s Works (2021)','https://scholar.valpo.edu/journaloftolkienresearch/vol12/iss1/1/'],
 'teo-jtr-vicios':['John L. Treloar — The Middle-earth Epic and the Seven Capital Vices (1989), Mythlore; licença CC BY-NC-ND','https://dc.swosu.edu/mythlore/vol16/iss1/8/'],
 'teo-jtr-evil':['John L. Treloar — Tolkien and Christian Concepts of Evil: Apocalypse and Privation (1988), Mythlore; licença CC BY-NC-ND','https://dc.swosu.edu/mythlore/vol15/iss2/7/'],
 'teo-jtr-prov':['Providence at Elrond’s Council — Mythlore, pesquisa comparativa; CC BY-NC-ND','https://dc.swosu.edu/mythlore/vol7/iss3/4/'],
 'teo-jtr-body':['Thomas Fornet-Ponse — Of houses and raiments: philosophical corporality in Arda (2023)','https://scholar.valpo.edu/journaloftolkienresearch/vol16/iss1/8/'],
 'teo-jtr-beal':['Jane Beal — Tolkien, Eucatastrophe, and the Re-Creation of Medieval Legend (2017)','https://scholar.valpo.edu/journaloftolkienresearch/vol4/iss1/8/'],
 'teo-jtr-hope':['Adam W. Day — From the Summa to the Shire (2026)','https://scholar.valpo.edu/journaloftolkienresearch/vol24/iss3/14/'],
 'teo-jtr-grace':['Yoshie Shimai — Vocation, Grace, and Redemption (2026)','https://scholar.valpo.edu/journaloftolkienresearch/vol24/iss3/8/'],
 'teo-jtr-galadriel':['Jane Beal — Saint Galadriel (2020)','https://scholar.valpo.edu/journaloftolkienresearch/vol10/iss2/2/'],
 'teo-jtr-imaginacao':['Diego Klautau — Medieval Realism and Mythopoeia (2021)','https://scholar.valpo.edu/journaloftolkienresearch/vol13/iss2/8/'],
 'teo-jtr-death':['Sara Brown — The Athrabeth Finrod ah Andreth as Core Text (2024)','https://scholar.valpo.edu/journaloftolkienresearch/vol20/iss1/3/'],
 'teo-jtr-thesis':['Jyrki Korpua — Constructive Mythopoetics, tese Oulu (2015), repositório institucional','https://oulurepo.oulu.fi/handle/10024/35891']
}
MAP={
 'teo-jtr-virtudes': ['fe','esperanca','hurin','acedia','sam'],
 'teo-jtr-vicios': ['soberba','avareza','inveja','ira','luxuria','gula','acedia'],
 'teo-jtr-evil':['melkor','arda-maculada','saruman','anel'],
 'teo-jtr-prov':['prudencia','ulmo','bem-comum'],
 'teo-jtr-body':['finrod','fea','hroa','separacao','reencorporacao','imortalidade-elfos'],
 'teo-jtr-beal':['eucatastrofe','beren','luz-earendil'],
 'teo-jtr-hope':['esperanca','fortaleza','acedia'],
 'teo-jtr-grace':['frodo','gollum','misericordia-frodo','saruman-perdao','frodo-oeste'],
 'teo-jtr-galadriel':['galadriel','galadriel-maria','carta320'],
 'teo-jtr-imaginacao':['subcriacao','alegoria','eucatastrofe','lingua-mito'],
 'teo-jtr-death':['finrod','dom-homens','arda-curada'],
 'teo-jtr-thesis':['criacao','subcriacao','lingua-mito']
}
def patch_tests(total):
    # Atualiza apenas as duas expectativas históricas de total. O resto dos
    # testes, inclusive as verificações dos 66 IDs anteriores, fica intacto.
    p=ROOT/'tools/teste_fe_cultura_pop.py'
    t=p.read_text(encoding='utf-8')
    import re
    out,n=re.subn(r'AtlasFe\.studyCount===\d+',f'AtlasFe.studyCount==={total}',t)
    assert n==1,(p,n)
    out=re.sub(r'OK: \d+ fichas, 66 novas acessíveis',f'OK: {total} fichas, 66 registros da expansão cultural acessíveis',out)
    if out!=t:p.write_text(out,encoding='utf-8')
    p=ROOT/'tools/teste_fe_ligada.py'
    t=p.read_text(encoding='utf-8')
    out,n=re.subn(r'(AtlasFe\.studyCount"\) == )\d+',rf'\g<1>{total}',t)
    assert n==1,(p,n)
    out=re.sub(r'a Fé continua com \d+ estudos',f'a Fé mantém {total} estudos',out)
    if out!=t:p.write_text(out,encoding='utf-8')

def main():
    text=FILE.read_text(encoding='utf-8')
    a=text.index('<script id="atlas-fe-script">')
    b=text.index('</script>',a)
    seg=text[a:b]
    rows=getconst(seg,'DATA')[0]
    existing={r[0]:r[:] for r in rows}
    classes=getconst(seg,'CLASSIFICATION')[0]
    essays=getconst(seg,'ESSAYS')[0]
    sources=getconst(seg,'SOURCES')[0]
    extras=getconst(seg,'EXTRA_SOURCES')[0]
    refs=getconst(seg,'FUNDAMENTOS_OFICIAIS')[0]
    new=json.loads((Path(__file__).parent/'teologia_novas_fichas.json').read_text(encoding='utf-8'))
    assert len(new)==22 and len({n['id'] for n in new})==22
    allowed_categories={r[1] for r in rows}
    def append_source(id,key,src):
        assert len(src)==2 and src[1].startswith('https://'),(id,src)
        assert key not in sources or sources[key]==src,key
        sources[key]=src
        trail=extras.setdefault(id,[])
        known={sources[k][1] for k in trail}
        if src[1] not in known:trail.append(key)
    for n in new:
        id=n['id']
        assert n['area'] in allowed_categories,(id,n['area'])
        row=[id,n['area'],n['title'],n['people'],n['work'],n['context'],n['interpretation'],n['basis'],n['question'],id]
        assert all(isinstance(v,str) and v.strip() for v in row)
        if id in existing:assert existing[id]==row,id
        else:rows.append(row)
        assert id not in classes or classes[id]==n['classification']
        classes[id]=n['classification']
        assert len(n['essay'])>=3 and all(len(x)==2 and all(isinstance(v,str) and v.strip() for v in x) for x in n['essay'])
        essays.setdefault(id,n['essay'])
        primary=n['sources'][0]
        assert id not in sources or sources[id]==primary
        sources[id]=primary
        for k,s in enumerate(n['sources'][1:],1):
            append_source(id,f'{id}-fonte-{k}',s)
        links=catechism(row[7])+authorities(row)
        if links:refs[id]=links
    for key,src in SUPPLEMENTAL.items():
        for id in MAP[key]:
            if id in existing:append_source(id,key,src)
    for name,value in [('DATA',rows),('ESSAYS',essays),('CLASSIFICATION',classes),('SOURCES',sources),('EXTRA_SOURCES',extras),('FUNDAMENTOS_OFICIAIS',refs)]:
        seg=setconst(seg,name,value)
    # Os registros originais são precisamente preservados.
    assert all(r==existing[r[0]] for r in rows if r[0] in existing)
    ids={r[0] for r in rows}
    assert len(ids)==len(rows) and len(ids)>=229 and ids<=essays.keys() and ids<=classes.keys()
    out=text[:a]+seg+text[b:]
    if out!=text:FILE.write_text(out,encoding='utf-8')
    if FILE.resolve()==(ROOT/'index.html').resolve():patch_tests(len(rows))
    print(f'{len(rows)} fichas, {len(essays)} ensaios; {len(new)} fichas novas; fontes de pesquisa também vinculadas às fichas anteriores.')
if __name__=='__main__':main()

