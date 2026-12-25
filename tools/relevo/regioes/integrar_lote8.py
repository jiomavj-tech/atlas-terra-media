"""v12.60: põe no mapa os nomes de perto dos dois lugares novos em 3D (Emyn Muil e Sarn Gebir; Campos de Lis)
e leva o nome de longe "Emyn Muil" para o meio das colinas (estava na borda, em cima do lago Nen Hithoel).
Rodar depois de tools/relevo/refazer_regioes.py, que grava as cenas. Uma vez só (confere se já existe)."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reg import integrate, INDEX

SAIDA = '/tmp/claude-0/refazer/x1/'
pl = lambda pasta, n: json.load(open(os.path.join(SAIDA, pasta, n + '.json')))['places']

s = open(INDEX, encoding='utf-8').read()
assert 'PenhascoCorda' not in s, 'já integrado'
i = s.index('const P={Condado:'); j = s.index('};', i)
assert s[i:j].count(',EmynMuil:[568.8,463.1]') == 1
s = s[:i] + s[i:j].replace(',EmynMuil:[568.8,463.1]', ',EmynMuil:[562.5,446]') + s[j:]
open(INDEX, 'w', encoding='utf-8').write(s)

L2 = 'A Sociedade do Anel, livro II, cap. 9'
T1 = 'As Duas Torres, livro IV, cap. 1'
SUB = [['Corredeiras de Sarn Gebir', 'SarnGebirCorredeiras', 'Trecho do Anduin cheio de pedras pontudas e água rápida. A Sociedade chegou ali de noite sem esperar, foi atacada por flechas de orcs vindas da margem leste e voltou remando para a margem oeste. Fonte: ' + L2 + '.', 'Aragorn, Legolas, Boromir'],
       ['Desembarque acima das corredeiras', 'DesembarqueSarn', 'Na margem oeste, acima de Sarn Gebir, a Sociedade tirou os barcos da água para passar as corredeiras por terra. Fonte: ' + L2 + '.', 'Aragorn, Boromir'],
       ['Trilha dos barcos', 'TrilhaBarcos', 'O caminho antigo pela margem oeste por onde carregaram os barcos e a bagagem até depois das corredeiras. Fonte: ' + L2 + '.', 'Aragorn, Boromir, Sam'],
       ['Labirinto de Emyn Muil', 'LabirintoEmynMuil', 'Colinas de rocha cortadas por ravinas e paredões. Frodo e Sam andaram dias ali procurando uma descida para o leste, seguidos por Gollum. Fonte: ' + T1 + '.', 'Frodo, Sam, Gollum'],
       ['Penhasco da corda', 'PenhascoCorda', 'Na borda leste, Frodo e Sam desceram o penhasco com a corda élfica que Sam trouxe de Lórien; lá embaixo, quando Sam puxou, a corda se soltou sozinha e caiu. Fonte: ' + T1 + '.', 'Frodo, Sam'],
       ['Gollum capturado', 'GollumCapturado', 'Ao pé do penhasco, Gollum desceu a rocha de cabeça para baixo, como um inseto, e os hobbits o pegaram. Frodo poupou a vida dele e o fez jurar pelo Precioso que os guiaria. Fonte: ' + T1 + '.', 'Frodo, Sam, Gollum']]
integrate(pl('emyn_muil', 'emynmuil'), SUB, ['EmynMuil', 'SarnGebir'], 16)

C2 = 'A Sociedade do Anel, livro I, cap. 2'
CI = 'Contos Inacabados, parte III, cap. 1'
SUB = [['Foz do Lis', 'FozLis', 'Onde o rio de Lis, vindo das Montanhas Sombrias, entra no Anduin, no meio dos brejos. Fonte: ' + C2 + '; ' + CI + '.', ''],
       ['Onde Isildur caiu', 'IsildurCaiu', 'Fugindo dos orcs pelo rio, Isildur perdeu o Anel, que escorregou do dedo dele na água; então os orcs o viram e o mataram a flechadas. Fonte: ' + C2 + '.', 'Isildur'],
       ['Déagol acha o Anel', 'DeagolAchou', 'Muito tempo depois, Déagol pescava num barquinho com Sméagol; um peixe grande o puxou para a água e ele achou o Anel no fundo. Sméagol o matou para ficar com ele. Fonte: ' + C2 + '.', 'Déagol, Sméagol'],
       ['Lírios e juncos', 'LiriosLis', 'Os brejos que dão nome ao lugar, cobertos de lírios-amarelos e juncos altos. Fonte: ' + CI + '.', ''],
       ['Rio de Lis', 'RioLis', 'O rio que desce das Montanhas Sombrias e se espalha em brejos antes de entrar no Anduin. Fonte: ' + CI + '.', '']]
integrate(pl('campos_lis', 'lis'), SUB, 'CamposLis', 16)
