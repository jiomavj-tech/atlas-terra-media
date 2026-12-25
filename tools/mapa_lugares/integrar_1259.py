"""v12.59: nomes que faltavam no Mapa 3D (etapa 6 do plano do mapa). Cada ficha diz a fonte nos livros.
Posições marcadas sobre o próprio relevo 3D (rios e montanhas do mapa de água e de altura). Uma vez só."""
import json, os

INDEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(INDEX, encoding='utf-8').read()
assert ',Tharbad:[' not in s, 'já integrado'
# nome, chave, posição (None = já tinha posição no mapa, só faltava o nome), descrição, quem
NOVOS = [
    ['Emyn Muil', 'EmynMuil', None,
     'Labirinto de rochas e penhascos a leste do Anduin. Frodo e Sam passaram dias perdidos ali, até Gollum alcançá-los. Fonte: As Duas Torres, livro IV, cap. 1.',
     'Frodo, Sam, Gollum'],
    ['Ithilien', 'Ithilien', None,
     'A terra verde entre o Anduin e as Montanhas da Sombra, chamada de jardim de Gondor, ainda bonita mesmo abandonada. Fonte: As Duas Torres, livro IV, cap. 4.',
     'Faramir, Frodo, Sam'],
    ['Sarn Gebir', 'SarnGebir', [538.0, 450.0],
     'As corredeiras do Anduin pouco antes do Argonath. A Comitiva quase foi arrastada por elas no escuro e teve de carregar os barcos pela margem. Fonte: A Sociedade do Anel, livro II, cap. 9.',
     'Aragorn, Boromir, Legolas'],
    ['Campos de Lis', 'CamposLis', [495.0, 292.0],
     'Brejos de lírios e juncos onde o rio de Lis encontra o Anduin. Ali Isildur morreu e o Um Anel afundou, até Déagol achá-lo muito tempo depois. Fonte: A Sociedade do Anel, livro I, cap. 2 e livro II, cap. 2.',
     'Isildur, Déagol, Sméagol'],
    ['Passo Alto', 'PassoAlto', [450.0, 233.0],
     'A passagem pelas Montanhas Sombrias a leste de Valfenda. Numa tempestade, Thorin e companhia se abrigaram numa caverna, e os gobelins os levaram para os túneis debaixo do passo, onde Bilbo achou o Anel. Fonte: O Hobbit, cap. 4 e 5.',
     'Bilbo, Thorin, Gandalf, Gollum'],
    ['Tharbad', 'Tharbad', [317.0, 432.0],
     'Cidade em ruínas onde o Caminho Verde cruzava o Griságua. Boromir perdeu o cavalo ali, na travessia do rio, a caminho de Valfenda. Fonte: A Sociedade do Anel, livro II, cap. 3.',
     'Boromir'],
    ['Annúminas', 'Annuminas', [236.0, 165.5],
     'A antiga capital de Arnor, à beira do lago Evendim, abandonada havia muito tempo. Fonte: A Sociedade do Anel, livro II, cap. 2.',
     'Elrond, Aragorn'],
    ['Torres Brancas', 'TorresBrancas', [176.0, 259.0],
     'Três torres élficas nas Colinas das Torres, a oeste do Condado, de onde se avista o mar. Frodo e Sam passaram por elas a caminho dos Portos Cinzentos. Fonte: O Retorno do Rei, livro VI, cap. 9.',
     'Frodo, Sam'],
]
i = s.index('const P={Condado:'); j = s.index('};', i)
for n, k, xy, d, w in NOVOS:
    if xy: assert (',' + k + ':[') not in s[i:j], k
s = s[:j] + ''.join(f',{k}:[{xy[0]},{xy[1]}]' for n, k, xy, d, w in NOVOS if xy) + s[j:]
i = s.index("const PINS=["); j = s.index("];", i)
s = s[:j] + ',' + ','.join(json.dumps([n, k, None, d, w], ensure_ascii=False) for n, k, xy, d, w in NOVOS) + s[j:]
open(INDEX, 'w', encoding='utf-8').write(s)
print('nomes novos:', len(NOVOS))
