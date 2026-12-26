"""v12.74: nomes de perto de Erech e do vale do Morthond, lugar novo em 3D, e a rota de perto da Passagem da
Companhia Cinzenta (da saída das Sendas dos Mortos a Calembel).
Rodar depois de tools/relevo/refazer_regioes.py. Uma vez só (confere se já existe)."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reg
from reg import integrate, route_js
# o index.html deste repositório (o reg.py aponta para um caminho fixo)
INDEX = reg.INDEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), 'index.html')

SAIDA = '/tmp/claude-0/refazer/x1/'
pl = json.load(open(os.path.join(SAIDA, 'erech', 'erech.json')))['places']
SUB = [['Colina de Erech', 'ColinaErech', 'A colina redonda no vale do Morthond onde Isildur pôs a Pedra trazida de Númenor. Fonte: O Retorno do Rei, livro V, cap. 2.', 'Isildur, Aragorn'],
       ['Saída das Sendas dos Mortos', 'SaidaSendas', 'Onde a Companhia Cinzenta saiu da montanha, no alto do vale do Morthond, depois de atravessar as Sendas dos Mortos sob o Dwimorberg. Fonte: O Retorno do Rei, livro V, cap. 2.', 'Aragorn, Legolas, Gimli'],
       ['Vale do Morthond', 'ValeMorthond', 'O vale da Raiz Negra, que desce das Montanhas Brancas para o sul. Quando os Mortos passaram, o povo do vale fugiu e trancou as portas. Fonte: O Retorno do Rei, livro V, cap. 2.', '']]
s = open(INDEX, encoding='utf-8').read()
if "ColinaErech:[" in s:
    print('já integrado'); sys.exit()
rota = route_js('A Passagem da Companhia Cinzenta', '👻', 30, [
    ["Saída das Sendas dos Mortos", "SaidaSendas", "8 de março de 3019, à noite. Aragorn e a Companhia saem das Sendas no alto do vale do Morthond, com os Mortos atrás."],
    ["Vale do Morthond", "ValeMorthond", "Descem o vale às pressas. O povo foge e se tranca em casa."],
    ["Pedra de Erech", "PedraErech", "À meia-noite chegam à Pedra. Aragorn chama os Perjuros a cumprir o juramento feito a Isildur."],
    ["Calembel", "Calembel", "9 de março. A Companhia passa por Calembel, sobre o Ciril, a caminho de Pelargir."]])
integrate(pl, SUB, 'PedraErech', 16, route_key='erech', route_js=rota, option='A Passagem da Companhia Cinzenta')
# a Pedra é o próprio lugar: o nome dela continua de perto (o integrate esconde o nome de base quando se chega perto)
s = open(INDEX, encoding='utf-8').read()
s = s.replace("(SUBK.has(k)?deep:!(deep&&(k==='PedraErech'||", "(SUBK.has(k)?deep:!(deep&&(", 1)
open(INDEX, 'w', encoding='utf-8').write(s)
