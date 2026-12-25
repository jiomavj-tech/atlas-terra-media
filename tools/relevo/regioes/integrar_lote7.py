"""v12.59: põe os nomes dos dois lugares novos em 3D (Pântanos Mortos e Colinas dos Trolls) no mapa.
Rodar depois de tools/relevo/refazer_regioes.py, que grava as cenas. Uma vez só (confere se já existe)."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reg import integrate, INDEX

SAIDA = '/tmp/claude-0/refazer/x1/'
pl = lambda pasta, n: json.load(open(os.path.join(SAIDA, pasta, n + '.json')))['places']

s = open(INDEX, encoding='utf-8').read()
assert 'TrilhaGollum' not in s, 'já integrado'
# nomes de longe: os Pântanos Mortos e as Colinas dos Trolls já tinham posição no mapa, mas sem nome
BASE = [['Pântanos Mortos', 'PantanosMortos', None,
         'Brejos de água parada entre as Emyn Muil e o Portão Negro. Gollum guiou Frodo e Sam por um caminho que só ele conhecia. Fonte: As Duas Torres, livro IV, cap. 2.',
         'Gollum, Frodo, Sam'],
        ['Colinas dos Trolls', 'ColinasTrolls', None,
         'Morros cobertos de mata a leste do Fontegris. Ali três trolls pegaram Bilbo e os anões, e Gandalf os enganou até o sol nascer. Fonte: O Hobbit, cap. 2; A Sociedade do Anel, livro I, cap. 12.',
         'Bilbo, Gandalf, Thorin, Frodo, Passolargo']]
i = s.index('const P={Condado:'); j = s.index('};', i)
novos = [b for b in BASE if b[2]]
for n, k, xy, d, w in novos: assert (',' + k + ':[') not in s[i:j], k
s = s[:j] + ''.join(f',{k}:[{xy[0]},{xy[1]}]' for n, k, xy, d, w in novos) + s[j:]
i = s.index("const PINS=["); j = s.index("];", i)
s = s[:j] + ',' + ','.join(json.dumps([n, k, None, d, w], ensure_ascii=False) for n, k, xy, d, w in BASE) + s[j:]
open(INDEX, 'w', encoding='utf-8').write(s)

SUB = [['Velas dos Mortos', 'VelasMortos', 'Luzes pálidas que tremulam sobre os charcos. Gollum avisou para não olhar: debaixo da água aparecem os rostos dos que caíram na grande batalha de muito tempo atrás. Fonte: As Duas Torres, livro IV, cap. 2.', 'Gollum, Frodo, Sam'],
       ['Trilha de Gollum', 'TrilhaGollum', 'O caminho de touceiras e lama firme por onde Gollum levou os hobbits, andando de noite e escondidos de dia. Fonte: As Duas Torres, livro IV, cap. 2.', 'Gollum, Frodo, Sam'],
       ['Sombra alada', 'SombraAlada', 'Um Nazgûl, montado numa fera alada, passou sobre os pântanos rumo ao oeste, e os três se jogaram na lama. Fonte: As Duas Torres, livro IV, cap. 2.', 'Frodo, Sam, Gollum']]
integrate(pl('pantanos_mortos', 'pantanos'), SUB, 'PantanosMortos', 16)
SUB = [['Última Ponte', 'UltimaPonte', 'A ponte de pedra onde a Estrada Leste cruza o Fontegris. Passolargo achou ali uma pedra élfica verde, deixada por Glorfindel como sinal de que o caminho estava livre. Fonte: A Sociedade do Anel, livro I, cap. 12.', 'Passolargo, Glorfindel'],
       ['Trolls de pedra', 'TrollsPedra', 'Os três trolls que Gandalf distraiu discutindo até o amanhecer: com o sol, viraram pedra. Anos depois Frodo e os companheiros os acharam ali, e Sam cantou uma canção sobre um troll. Fonte: O Hobbit, cap. 2; A Sociedade do Anel, livro I, cap. 12.', 'Bilbo, Gandalf, Sam'],
       ['Caverna dos trolls', 'CavernaTrolls', 'A toca dos trolls, fechada por uma porta de pedra. Lá dentro acharam comida, ouro e as espadas Orcrist e Glamdring; Bilbo ficou com a faca que depois chamou de Ferroada. Fonte: O Hobbit, cap. 2.', 'Bilbo, Gandalf, Thorin'],
       ['Ouro enterrado', 'OuroEnterrado', 'Os anões enterraram um pote do ouro dos trolls perto dali; na volta para casa, Bilbo e Gandalf o desenterraram. Fonte: O Hobbit, cap. 2 e 19.', 'Bilbo, Gandalf'],
       ['Ruínas nos morros', 'TorresTrolls', 'Restos de muros e de torres antigas no alto dos morros, que os hobbits acharam sombrios. Fonte: A Sociedade do Anel, livro I, cap. 12.', ''],
       ['Fontegris', 'Fontegris', 'O rio que desce das charnecas do norte e corta a Estrada Leste na Última Ponte. Fonte: A Sociedade do Anel, livro I, cap. 12.', '']]
integrate(pl('colinas_trolls', 'trolls'), SUB, 'ColinasTrolls', 16)
