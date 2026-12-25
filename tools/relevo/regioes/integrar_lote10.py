"""v12.63: nomes de perto e rota do Passo Alto, lugar novo em 3D (O Hobbit, cap. 4 a 6).
Rodar depois de tools/relevo/refazer_regioes.py. Uma vez só (confere se já existe)."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reg import integrate, route_js

SAIDA = '/tmp/claude-0/refazer/x1/'
pl = json.load(open(os.path.join(SAIDA, 'passo_alto', 'passo.json')))['places']
H4, H6 = 'O Hobbit, cap. 4', 'O Hobbit, cap. 6'
SUB = [['Trilha do Passo Alto', 'TrilhaPassoAlto', 'O caminho estreito que sobe de Valfenda e cruza as Montanhas Sombrias pela sela entre os picos, com despenhadeiros de um lado e paredões do outro. Fonte: ' + H4 + '.', 'Bilbo, Thorin, Gandalf'],
       ['Gigantes de pedra', 'GigantesPedra', 'Na tempestade, os gigantes de pedra saíram e ficaram jogando rochas uns nos outros pelo vale, por brincadeira, enquanto a companhia se encolhia na trilha. Fonte: ' + H4 + '.', 'Bilbo, Thorin'],
       ['Caverna da tempestade', 'CavernaTempestade', 'A caverna seca que Fíli e Kíli acharam para fugir da tempestade, com os pôneis dentro. De noite abriu-se uma fenda no fundo e os gobelins levaram todos para os túneis debaixo da montanha, onde Bilbo, perdido, achou o Anel e encontrou Gollum. Fonte: ' + H4 + ' e 5.', 'Bilbo, Thorin, Gandalf, Gollum'],
       ['Porta dos fundos', 'PortaFundos', 'A saída dos gobelins no lado leste da montanha. Invisível com o Anel, Bilbo se espremeu pela porta entreaberta e perdeu os botões do casaco. Fonte: O Hobbit, cap. 5.', 'Bilbo'],
       ['Encosta de pedras soltas', 'PedrasSoltas', 'Descendo para fugir dos gobelins, a companhia pisou numa encosta de pedras soltas, que escorregou com todos até o pinhal lá embaixo. Fonte: ' + H6 + '.', 'Bilbo, Thorin, Gandalf'],
       ['Clareira dos wargs', 'ClareiraWargs', 'A clareira no pinhal onde os wargs se reuniam. A companhia subiu nas árvores, os gobelins chegaram e puseram fogo nos pinheiros, e as águias desceram e levaram todos para o seu ninho. Fonte: ' + H6 + '.', 'Bilbo, Gandalf, Thorin, Senhor das Águias']]
integrate(pl, SUB, 'PassoAlto', 16, 'passo', route_js('Pelas Montanhas Sombrias', '⛰️', 30, [
    ['Trilha do Passo Alto', 'TrilhaPassoAlto', 'Verão de 2941. Saindo de Valfenda, a companhia sobe a trilha das Montanhas Sombrias.'],
    ['Gigantes de pedra', 'GigantesPedra', 'Uma tempestade cai à noite, e os gigantes de pedra jogam rochas pelo vale.'],
    ['Caverna da tempestade', 'CavernaTempestade', 'Eles se abrigam numa caverna; a fenda do fundo se abre e os gobelins os levam.'],
    ['Porta dos fundos', 'PortaFundos', 'Bilbo acha o Anel no escuro e sai invisível pela porta dos fundos.'],
    ['Encosta de pedras soltas', 'PedrasSoltas', 'Reunidos, descem a encosta, e as pedras escorregam com eles até o pinhal.'],
    ['Clareira dos wargs', 'ClareiraWargs', 'Na clareira dos wargs sobem nas árvores; os gobelins põem fogo, e as águias os salvam.']]),
    'Pelas Montanhas Sombrias')
