"""v12.61: nomes de perto da descida de Emyn Muil, que agora faz parte do lugar dos Pântanos Mortos.
Rodar depois de tools/relevo/refazer_regioes.py. Uma vez só (confere se já existe)."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reg import integrate

SAIDA = '/tmp/claude-0/refazer/x1/'
pl = json.load(open(os.path.join(SAIDA, 'pantanos_mortos', 'pantanos.json')))['places']
T2 = 'As Duas Torres, livro IV, cap. 2'
SUB = [['Borda de Emyn Muil', 'BordaEmynMuil', 'O paredão quebrado onde terminam as colinas de rocha de Emyn Muil; lá de cima se avistam as terras baixas dos pântanos e, ao longe, as montanhas de Mordor. Fonte: ' + 'As Duas Torres, livro IV, cap. 1 e 2' + '.', 'Frodo, Sam, Gollum'],
       ['Ravina de Gollum', 'RavinaGollum', 'Por aqui Gollum levou Frodo e Sam para fora das colinas, descendo de noite até a beira dos charcos, onde começa o caminho que só ele conhecia. Fonte: ' + T2 + '.', 'Gollum, Frodo, Sam']]
integrate(pl, SUB, [], 16)
