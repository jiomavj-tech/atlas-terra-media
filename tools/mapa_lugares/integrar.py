"""Etapa 9: acrescenta 12 lugares ao Mapa 3D (Pedra de Erech, os sete faróis de Gondor,
Floresta Drúadan, Cair Andros, Campo de Cormallen e Emyn Arnen).

As posições foram marcadas à mão sobre o desenho do mapa do Atlas (984 x 877), perto dos
lugares que já existiam. São aproximadas, como as demais. A lista foi conferida com o
ennor-maps (HeiloProjects, licença MIT), usado só como referência: nenhum dado foi copiado.
Textos escritos para o Atlas, com o capítulo de O Retorno do Rei onde o lugar aparece.

Uso: python tools/mapa_lugares/integrar.py   (roda uma vez; recusa se já foi aplicado)
"""
import json
from pathlib import Path

ARQ = Path(__file__).resolve().parents[2] / "index.html"

LUGARES = [
    ("Pedra de Erech", "PedraErech", (503, 584),
     "Pedra negra trazida de Númenor por Isildur, no alto da colina de Erech. Ali os Homens das Montanhas juraram lealdade e depois traíram o juramento. Aragorn chegou pelas Sendas dos Mortos e os chamou a cumprir a promessa. Fonte: O Retorno do Rei, livro V, cap. 2.",
     "Aragorn, Isildur, Rei dos Mortos, Legolas, Gimli"),
    ("Amon Dîn", "AmonDin", (546, 574),
     "Primeiro dos faróis de Gondor, a noroeste de Minas Tirith. Acesos de colina em colina, os faróis levaram o pedido de socorro de Gondor até Rohan. Fonte: O Retorno do Rei, livro V, cap. 1 (Minas Tirith).",
     "Denethor, Gandalf, Pippin"),
    ("Eilenach", "Eilenach", (537, 572),
     "Segundo farol de Gondor, nas colinas da Floresta Drúadan, a oeste de Amon Dîn. Fonte: O Retorno do Rei, livro V, cap. 1 (Minas Tirith).",
     "Gandalf, Pippin"),
    ("Nardol", "Nardol", (528, 571),
     "Terceiro farol de Gondor, num contraforte das Montanhas Brancas. Fonte: O Retorno do Rei, livro V, cap. 1 (Minas Tirith).",
     "Gandalf, Pippin"),
    ("Erelas", "Erelas", (519, 569),
     "Quarto farol de Gondor, entre Nardol e Min-Rimmon. Fonte: O Retorno do Rei, livro V, cap. 1 (Minas Tirith).",
     "Gandalf, Pippin"),
    ("Min-Rimmon", "MinRimmon", (510, 566),
     "Quinto farol de Gondor, entre Erelas e Calenhad. Fonte: O Retorno do Rei, livro V, cap. 1 (Minas Tirith).",
     "Gandalf, Pippin"),
    ("Calenhad", "Calenhad", (501, 562),
     "Sexto farol de Gondor, entre Min-Rimmon e Halifirien. Fonte: O Retorno do Rei, livro V, cap. 1 (Minas Tirith).",
     "Gandalf, Pippin"),
    ("Halifirien", "Halifirien", (492, 558),
     "Último dos faróis, na Floresta Firien, junto à fronteira de Rohan. Quando os faróis arderam, Rohan soube que Gondor pedia ajuda. Fonte: O Retorno do Rei, livro V, caps. 1 e 3.",
     "Théoden, Hirgon, Gandalf, Pippin"),
    ("Floresta Drúadan", "FlorestaDruadan", (541, 577),
     "Floresta aos pés das Montanhas Brancas, lar dos Homens Selvagens. Ghân-buri-Ghân guiou os Rohirrim por um vale escondido, contornando o exército de Mordor que bloqueava a estrada para Minas Tirith. Fonte: O Retorno do Rei, livro V, cap. 5.",
     "Ghân-buri-Ghân, Théoden, Merry, Elfhelm"),
    # v12.58: no meio do Anduin do relevo 3D, ao norte de Osgiliath (na 12.57 tinha caído dentro do Portão Negro)
    ("Cair Andros", "CairAndros", (574.5, 543),
     "Ilha fortificada no meio do Anduin, ao norte de Osgiliath, que guardava a travessia para Anórien. Caiu diante do exército vindo do Portão Negro pouco antes do cerco de Minas Tirith. Fonte: O Retorno do Rei, livro V, cap. 4.",
     "Faramir, Denethor"),
    ("Campo de Cormallen", "Cormallen", (617, 536),
     "Campo de Ithilien, perto de Henneth Annûn, onde o exército do Oeste acampou depois da queda de Sauron. Ali Frodo e Sam foram honrados diante de todos. Gandalf diz que em Gondor o ano passará a começar em 25 de março, dia em que Sauron caiu, que na Igreja é a festa da Anunciação. Fonte: O Retorno do Rei, livro VI, cap. 4 (O Campo de Cormallen).",
     "Frodo, Sam, Aragorn, Gandalf"),
    ("Emyn Arnen", "EmynArnen", (593, 587),
     "Colinas de Ithilien, do outro lado do Anduin diante de Minas Tirith. Depois da guerra, Faramir, príncipe de Ithilien, foi morar ali com Éowyn. Fonte: O Retorno do Rei, livro VI, cap. 5 (O Regente e o Rei).",
     "Faramir, Éowyn"),
]

CREDITO_ANTES = '<details><summary>Licença MIT do Middle-earth Interactive Atlas</summary>'
CREDITO = ('<p><b>Lugares novos do Mapa</b> (Pedra de Erech, faróis de Gondor, Floresta Drúadan, Cair Andros, Campo de Cormallen e Emyn Arnen): '
           'lista conferida com o <a href="https://github.com/Heilo27/ennor-maps" target="_blank" rel="noopener">ennor-maps</a> '
           '(HeiloProjects, licença MIT), usado só como referência. As posições foram marcadas à mão sobre o mapa do Atlas e são aproximadas.</p>\n')


def main():
    s = ARQ.read_text(encoding="utf-8")
    assert 'PedraErech' not in s, "já aplicado"
    i = s.find("PINS=[")
    assert i > 0 and s.count("PINS=[") == 1
    j = s.find("];\n", i)
    assert j > 0
    novos = "".join("," + json.dumps([n, k, None, d, w], ensure_ascii=False) for n, k, _, d, w in LUGARES)
    s = s[:j] + novos + s[j:]
    p = s.find("P={Condado:")
    assert p > 0 and s.count("P={Condado:") == 1
    q = s.find("}", p)
    for _, k, _, _, _ in LUGARES:
        assert (k + ":[") not in s[p:q], k
    pos = "".join(f",{k}:[{x},{y}]" for _, k, (x, y), _, _ in LUGARES)
    s = s[:q] + pos + s[q:]
    assert s.count(CREDITO_ANTES) == 1
    s = s.replace(CREDITO_ANTES, CREDITO + CREDITO_ANTES)
    ARQ.write_text(s, encoding="utf-8")
    print(f"{len(LUGARES)} lugares acrescentados ao mapa")


if __name__ == "__main__":
    main()
