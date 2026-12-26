"""Bocas do Sirion de perto, em Beleriand: o porto na foz do Sirion onde viveram Elwing e os que escaparam de Doriath
e de Gondolin, e de onde Eärendil partiu para o Oeste: molhes, navios, casas e a torre. Desenho do Atlas,
com o mesmo desenho de porto de Eglarest (perto_eglarest.py). Uso: python3 perto_bocas_sirion.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_eglarest import porto
if __name__ == '__main__':
    porto('bocas-sirion', 'Bocas do Sirion', (300, 634, 352, 680), {
        'c': (339.5, 655.5), 'rc': 4.2, 'boca': (331.0, 664.0), 'rp': 4.5, 'torre': (335.8, 659.6),
        'molhes': [[(335.0, 661.8), (334.0, 664.4), (332.6, 666.4)], [(344.0, 663.6), (341.2, 666.0), (338.6, 667.2)]],
        'navios': [(330.6, 663.4, 1.4), (332.4, 666.0, 1.6), (336.4, 665.4, 1.2), (328.6, 667.0, 1.9)], 'casas': 44}, 43)
