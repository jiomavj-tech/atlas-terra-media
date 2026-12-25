"""v12.66: nomes de perto de Annúminas e do lago Vesperturvo (Evendim), lugar novo em 3D.
Rodar depois de tools/relevo/refazer_regioes.py. Uma vez só (confere se já existe)."""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reg import integrate, INDEX

SAIDA = '/tmp/claude-0/refazer/x1/'
pl = json.load(open(os.path.join(SAIDA, 'annuminas', 'annuminas.json')))['places']
s = open(INDEX, encoding='utf-8').read()
a = 'A antiga capital de Arnor, à beira do lago Evendim, abandonada havia muito tempo.'
if a in s:
    s = s.replace(a, 'A antiga capital de Arnor, à beira do lago Vesperturvo (Evendim), abandonada havia muito tempo.')
    open(INDEX, 'w', encoding='utf-8').write(s)
SUB = [['Ruínas de Annúminas', 'RuinasAnnuminas', 'O que sobrou da cidade dos reis de Arnor: muralhas e torres partidas na ponta sul do lago, tomadas pelo capim. Já estava deserta muito antes da Guerra do Anel; Aragorn a reconstruiu depois. Fonte: O Retorno do Rei, Apêndice A.', 'Elendil, Aragorn'],
       ['Lago Vesperturvo', 'LagoVesperturvo', 'O lago Evendim (Nenuial), nas colinas do norte de Eriador. Annúminas ficava na sua margem sul, e dele nasce o rio Brandevin. Fonte: O Retorno do Rei, Apêndice A, e o mapa de O Senhor dos Anéis.', '']]
integrate(pl, SUB, 'Annuminas', 16)
