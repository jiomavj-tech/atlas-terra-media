#!/usr/bin/env python3
"""Integra a segunda pesquisa Fé por trás das capas e a lista de 45 filmes.

Roda depois de tools/fe_tolkien.py, tools/fe_cultura_nerd.py e
tools/fe_onde_encontrar.py. Não altera imagens, mapas, ou estudos já existentes.
Uso: python tools/fe_cultura_pop.py [index.html]
"""
from pathlib import Path
import json
import re
import sys

RAIZ = Path(__file__).resolve().parent.parent
ARQ = Path(sys.argv[1]) if len(sys.argv)>1 else RAIZ / "index.html"
NOVOS = json.loads((RAIZ/"tools/fe_cultura_pop.json").read_text(encoding="utf-8"))["entries"]


def js(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def trocar(text, old, new):
    assert text.count(old) == 1, f"alvo inesperado: {old[:100]}"
    return text.replace(old, new, 1)


def getconst(seg, nome):
    match = re.search(r"const " + nome + r"=(.*?);\s*\n", seg)
    assert match, nome
    return json.loads(match[1]), match


def setconst(seg, nome, value):
    _, m = getconst(seg, nome)
    return seg[:m.start(1)] + js(value) + seg[m.end(1):]


def main():
    s = ARQ.read_text(encoding="utf-8")
    a = s.index('<script id="atlas-fe-script">')
    b = s.index('</script>', a)
    seg = s[a:b]
    data,_ = getconst(seg, "DATA")
    sources,_ = getconst(seg, "SOURCES")
    classifications,_ = getconst(seg, "CLASSIFICATION")
    extras = {}
    ids = {d[0] for d in data}
    added = {n["id"] for n in NOVOS}
    assert len(added) == len(NOVOS) == 66
    existing = added & ids
    if existing == added:
        print("Já aplicado; nenhuma alteração.")
        return
    assert not existing, "Apenas parte da pesquisa já está integrada; revisar antes de continuar."
    assert "const ONDE=" in seg, "Execute fe_onde_encontrar.py primeiro"
    for n in NOVOS:
        k=n["id"]
        assert all(isinstance(v,str) and v.strip() for name,v in n.items() if name!="sources")
        assert n["sources"] and all(len(src)==2 and src[1].startswith("https://") for src in n["sources"])
        data.append([k,n["area"],n["title"],n["people"],n["work"],n["context"],n["interpretation"],n["basis"],n["question"],k])
        assert k not in sources and k not in classifications
        sources[k] = n["sources"][0]
        classifications[k] = n["classification"]
        # As fontes adicionais aparecem no próprio estudo e não só na lista geral.
        keys=[]
        for i, src in enumerate(n["sources"][1:],1):
            if src[1] == "https://vocationnetwork.org/articles/show/477":
                key = "vatican-list-1995"
            else:
                key = f"{k}-fonte-{i}"
            assert key not in sources or sources[key]==src
            sources[key]=src
            keys.append(key)
        if keys: extras[k]=keys
    sources["vatican-cinema-discurso"]=["São João Paulo II — discurso sobre o centenário do cinema (1995)","https://www.vatican.va/content/john-paul-ii/en/speeches/1995/march/documents/hf_jp-ii_spe_19950317_plen-pccs.html"]
    for nome,valor in [("DATA",data),("SOURCES",sources),("CLASSIFICATION",classifications)]:
        seg=setconst(seg,nome,valor)
    seg=trocar(seg,"const CLASSIFICATION=", "const EXTRA_SOURCES="+js(extras)+";\nconst CLASSIFICATION=")
    seg=trocar(seg,"link(el('p','Referência complementar: ',a),d[9]);", "link(el('p','Referência complementar: ',a),d[9]);(EXTRA_SOURCES[d[0]]||[]).forEach(k=>link(el('p','Fonte adicional: ',a),k));")
    # Rótulos genéricos também servem para filmes, biografias e jogos.
    seg=trocar(seg,"para(a,'Fonte literária',d[4]);el('h3','Contexto literário',a);","para(a,'Obra ou referência',d[4]);el('h3','Contexto',a);")
    s=s[:a]+seg+s[b:]
    s=trocar(s,"<option>Cultura nerd</option></select>","<option>Cultura nerd</option><option>Cinema — Religião</option><option>Cinema — Valores</option><option>Cinema — Arte</option></select>")
    s=trocar(s,"A área “Cultura nerd” reúne referências cristãs em quadrinhos, animes, games e ficção científica, com os mitos corrigidos.","A área “Cultura nerd” reúne a pesquisa Fé por trás das capas, com referências cristãs e católicas na literatura, nos quadrinhos, animes, jogos e filmes. As três áreas de Cinema apresentam os 45 filmes selecionados por uma comissão do Vaticano em 1995, com links de análise, não de streaming. A seleção reconhece valores religiosos, humanos ou artísticos e não aprova integralmente cada obra nem sua adequação a todas as idades.")
    ARQ.write_text(s, encoding="utf-8")
    print(f"Acrescentadas {len(NOVOS)} fichas: 21 de Cultura nerd e 45 de Cinema; total: {len(data)}.")


if __name__=="__main__":
    main()
