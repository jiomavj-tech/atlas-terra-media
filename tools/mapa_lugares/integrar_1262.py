"""v12.62: nomes que ainda faltavam no Mapa 3D da Terra-média, citados nos livros. Cada ficha diz a fonte.
Lista conferida com o Ardacarta e o ennor-maps (só como lista de conferência); posições marcadas à mão sobre o
próprio mapa do Atlas (rios, costa, montanhas). Uma vez só."""
import json, os

INDEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(INDEX, encoding='utf-8').read()
assert ',Rhosgobel:[' not in s, 'já integrado'
RK2 = 'O Retorno do Rei, livro VI, cap. 2'
NOVOS = [
    ['Durthang', 'Durthang', [628.0, 521.0],
     'Velho castelo de Gondor nas montanhas que cercam Udûn, que virou fortaleza de orcs. Frodo e Sam o avistaram na travessia de Mordor. Fonte: ' + RK2 + '.', 'Frodo, Sam'],
    ['Isenmouthe', 'Isenmouthe', [651.0, 525.0],
     'A passagem estreita entre as montanhas que liga Udûn à planície de Gorgoroth, fechada por muralhas. Ali Frodo e Sam escaparam da coluna de orcs em que tinham sido metidos à força. Fonte: ' + RK2 + '.', 'Frodo, Sam'],
    ['Morgai', 'Morgai', [643.0, 556.0],
     'Uma cadeia de morros mais baixa, por dentro das Montanhas da Sombra, com um vale seco entre as duas. Frodo e Sam seguiram por ela rumo ao norte depois de fugir de Cirith Ungol. Fonte: ' + RK2 + '.', 'Frodo, Sam'],
    ['Mar de Núrnen', 'Nurnen', [735.0, 625.0],
     'O grande lago amargo do sul de Mordor, cercado pelos campos trabalhados por escravos que alimentavam os exércitos de Sauron. Fonte: ' + RK2 + '.', 'Sam'],
    ['Estalagem Abandonada', 'EstalagemAbandonada', [308.0, 259.0],
     'Uma estalagem vazia a um dia de viagem a leste de Bri, na Estrada Leste. Passolargo preferiu levar os hobbits pelo mato a seguir pela estrada até lá. Fonte: A Sociedade do Anel, livro I, cap. 11.', 'Passolargo, Frodo'],
    ['Rhosgobel', 'Rhosgobel', [522.0, 235.0],
     'A morada de Radagast, o Castanho, perto da borda da Floresta das Trevas. Fonte: A Sociedade do Anel, livro II, cap. 2.', 'Radagast, Gandalf'],
    ['Carn Dûm', 'CarnDum', [415.0, 88.0],
     'A fortaleza do Rei-bruxo, capital de Angmar, no norte das Montanhas Sombrias, de onde ele atacou os reinos do norte. Fonte: O Retorno do Rei, Apêndice A.', 'Rei-bruxo'],
    ['Baía Gelada de Forochel', 'Forochel', [255.0, 55.0],
     'A grande baía gelada do noroeste, onde vivem os Lossoth, os Homens-da-Neve. O último rei do norte, Arvedui, se refugiou ali e morreu quando o navio que o buscava foi esmagado pelo gelo. Fonte: O Retorno do Rei, Apêndice A.', 'Arvedui'],
    ['Foz do Anduin', 'EthirAnduin', [522.0, 688.0],
     'O Ethir Anduin: os muitos braços em que o Grande Rio se divide antes de chegar à Baía de Belfalas. Fonte: mapa de O Senhor dos Anéis.', ''],
    ['Linhir', 'Linhir', [503.0, 690.0],
     'Cidade na foz do Gilrain. Quando Aragorn chegou ali com o Exército dos Mortos, os homens de Umbar e de Harad fugiram de medo. Fonte: O Retorno do Rei, livro V, cap. 9.', 'Aragorn, Legolas, Gimli'],
    ['Calembel', 'Calembel', [517.0, 592.0],
     'Vila de Lamedon junto ao rio Ciril, por onde Aragorn passou depois de sair das Sendas dos Mortos e da Pedra de Erech. Fonte: O Retorno do Rei, livro V, cap. 2.', 'Aragorn'],
    ['Travessias do Erui', 'TravessiasErui', [557.0, 590.0],
     'Os vaus do rio Erui, em Lebennin, por onde Aragorn passou na corrida até Pelargir. Fonte: O Retorno do Rei, livro V, cap. 9.', 'Aragorn, Legolas, Gimli'],
]
i = s.index('const P={Condado:'); j = s.index('};', i)
for n, k, xy, d, w in NOVOS: assert (',' + k + ':[') not in s[i:j], k
s = s[:j] + ''.join(f',{k}:[{xy[0]},{xy[1]}]' for n, k, xy, d, w in NOVOS) + s[j:]
i = s.index("const PINS=["); j = s.index("];", i)
s = s[:j] + ',' + ','.join(json.dumps([n, k, None, d, w], ensure_ascii=False) for n, k, xy, d, w in NOVOS) + s[j:]
open(INDEX, 'w', encoding='utf-8').write(s)
print('nomes novos:', len(NOVOS))
