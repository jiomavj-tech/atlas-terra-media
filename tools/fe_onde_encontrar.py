#!/usr/bin/env python3
"""Atlas 12.49 — linha "Onde encontrar a história" nas 27 fichas da área
Cultura nerd e nos três temas novos de Tolkien (12.48).

Rodar depois de tools/fe_cultura_nerd.py. Idempotente: não faz nada se
"const ONDE=" já estiver no módulo. Só links de editora, distribuidora,
loja/streaming oficial ou instituição séria, conferidos em 24/12/2026.
"""
import json, pathlib, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ARQ = RAIZ / "index.html"

# id -> [rótulo, url]  (url vazia = sem link oficial; o rótulo explica)
ONDE = {
    "tolkien-jonas": ["Artigo de Brendan Wolfe com a tradução de Tolkien — Journal of Inklings Studies (Universidade de St Andrews)", "https://research-portal.st-andrews.ac.uk/en/publications/tolkiens-translation-of-jonah/"],
    "tolkien-ataremma": ["Vinyar Tengwar nº 43, “Words of Joy” — Elvish Linguistic Fellowship (PDF de amostra)", "https://www.elvish.org/VT/VT43sample.pdf"],
    "addisons-walk": ["Guia do passeio de Lewis em Oxford, com a noite de 1931 — C.S. Lewis Foundation", "https://www.cslewis.org/resource/walkguide/"],
    "nerd-aslan": ["As Crônicas de Nárnia, box com os sete livros (HarperCollins Brasil) — Martins Fontes", "https://www.martinsfontespaulista.com.br/as-cronicas-de-narnia-–-box-completo-com-os-sete-livros-e-com-novas-artes-de-capa-1226742/p"],
    "nerd-chesterton": ["Tremendous Trifles, ensaio “The Red Angel” — Project Gutenberg (grátis, em inglês)", "https://gutenberg.org/cache/epub/8092/pg8092-images.html"],
    "nerd-destino": ["Captain Britain and MI13 #10 (2009) — Marvel", "https://www.marvel.com/comics/issue/23633/captain_britain_and_mi_13_2008_10"],
    "nerd-teresa": ["Vingadores: Guerra Infinita no Disney+ — Disney Brasil", "https://www.disney.com.br/novidades/onde-assistir-online-a-todos-os-filmes-dos-vingadores"],
    "nerd-superman": ["Action Comics #1 (1938), a estreia do Superman — DC Universe Infinite", "https://www.dcuniverseinfinite.com/comics/book/action-comics-1938-1/f5f6ab2b-0746-4a95-bf79-039a529bbb50"],
    "nerd-demolidor": ["Demolidor: A Queda de Murdock (Born Again) — Marvel", "https://www.marvel.com/comics/collection/948/daredevil_born_again_trade_paperback"],
    "nerd-noturno": ["Giant-Size X-Men #1 (1975), a estreia do Noturno — Marvel", "https://www.marvel.com/comics/issue/8797/giant-size_x-men_1975_1"],
    "nerd-justiceiro": ["The Amazing Spider-Man #129 (1974), a estreia do Justiceiro — Marvel", "https://www.marvel.com/comics/issue/6515/read"],
    "nerd-marvel-santos": ["A vida do Papa João Paulo II (Marvel, 1982) — Catholic Historical Research Center", "https://omeka.chrc-phila.org/items/show/8063"],
    "nerd-cacadora": ["Ficha oficial da Caçadora (Helena Bertinelli) — DC", "https://www.dc.com/characters/huntress"],
    "nerd-hellboy": ["Hellboy vol. 1: Sementes da Destruição — Dark Horse", "https://www.darkhorse.com/books/12-743/hellboy-volume-1-seed-of-destruction-tpb"],
    "nerd-azrael": ["Batman: A Espada de Azrael — DC", "https://www.dc.com/graphic-novels/batman-sword-of-azrael-1992/batman-sword-of-azrael"],
    "nerd-constantine": ["Ficha oficial de John Constantine, com a estreia em Swamp Thing #37 — DC", "https://www.dc.com/characters/john-constantine"],
    "nerd-catolicos-hq": ["A leitura está espalhada por várias HQs de cada herói; não há uma história só para indicar.", ""],
    "nerd-reino-amanha": ["O Reino do Amanhã (Kingdom Come) — DC", "https://www.dc.com/graphic-novels/kingdom-come-1996/kingdom-come"],
    "nerd-harry-potter": ["Harry Potter e as Relíquias da Morte, editora Rocco; não achei página oficial da editora para indicar.", ""],
    "nerd-evangelion": ["Neon Genesis Evangelion — Netflix Brasil", "https://www.netflix.com/br/title/81033445"],
    "nerd-trigun": ["Trigun Omnibus (mangá) — Dark Horse", "https://www.darkhorse.com/books/24-070/trigun-omnibus-tpb/"],
    "nerd-saint-young-men": ["Saint Young Men (mangá) — Kodansha USA", "https://kodansha.us/series/saint-young-men/"],
    "nerd-kingdom-come-game": ["Kingdom Come: Deliverance — Steam", "https://store.steampowered.com/app/379430/"],
    "nerd-blasphemous": ["Blasphemous (The Game Kitchen) — Steam", "https://store.steampowered.com/app/774361/Blasphemous/"],
    "nerd-nintendo-cruzes": ["Reportagem completa sobre as cruzes removidas dos games — Legends of Localization", "https://legendsoflocalization.com/articles/religious-content-changes/"],
    "nerd-leibowitz": ["A Canticle for Leibowitz — Penguin Random House", "https://www.penguinrandomhouse.com/books/114888/a-canticle-for-leibowitz-by-walter-m-miller-jr/9780553273816/"],
    "nerd-gene-wolfe": ["Shadow & Claw, O Livro do Novo Sol 1 e 2 — Macmillan", "https://us.macmillan.com/books/9781250781253"],
}

FUNC = ("function onde(parent,id){const o=ONDE[id];if(!o)return;const p=el('p',undefined,parent);"
        "el('strong','Onde encontrar a história — ',p);if(o[1]){const x=el('a',o[0],p);x.href=o[1];"
        "x.target='_blank';x.rel='noopener noreferrer'}else p.append(document.createTextNode(o[0]))}\n")


def troca(s, antes, depois):
    n = s.count(antes)
    if n != 1:
        sys.exit(f"alvo aparece {n} vezes: {antes[:60]!r}")
    return s.replace(antes, depois)


def main():
    s = ARQ.read_text(encoding="utf-8")
    if "const ONDE=" in s:
        print("já aplicado"); return
    ids = set(ONDE)
    for i in ids:
        if f'"{i}"' not in s:
            sys.exit(f"ficha {i} não existe no módulo")
    s = troca(s, "const CLASSIFICATION={",
              "const ONDE=" + json.dumps(ONDE, ensure_ascii=False, separators=(",", ":")) + ";\n" + FUNC + "const CLASSIFICATION={")
    s = troca(s, "el('p',d[8],a);link(el('p','Referência complementar: ',a),d[9]);",
              "el('p',d[8],a);onde(a,d[0]);link(el('p','Referência complementar: ',a),d[9]);")
    s = troca(s, "ATLAS_VERSAO='12.48'", "ATLAS_VERSAO='12.49'")
    ARQ.write_text(s, encoding="utf-8")
    (RAIZ / "versao.json").write_text('{"versao":"12.49"}\n', encoding="utf-8")
    print("ok:", len(ONDE), "fichas")


if __name__ == "__main__":
    main()
