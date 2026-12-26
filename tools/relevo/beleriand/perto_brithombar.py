"""Brithombar de perto, em Beleriand: o porto do norte das Falas, na foz do Brithon, com os molhes, os navios e a torre.
Desenho do Atlas, o mesmo de Eglarest (perto_eglarest.py). Uso: python3 perto_brithombar.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_eglarest import porto
if __name__ == '__main__':
    porto('brithombar', 'Brithombar', (36, 378, 84, 420), {
        'c': (62.5, 392.0), 'rc': 4.4, 'boca': (60.0, 400.5), 'rp': 4.0, 'torre': (59.8, 395.8),
        'molhes': [[(58.2, 396.6), (57.2, 399.0), (57.6, 401.0)], [(65.0, 397.6), (64.0, 400.0), (62.6, 401.6)]],
        'navios': [(60.4, 399.4, 1.5), (61.8, 400.2, 1.3), (59.0, 401.6, 1.7)], 'casas': 44}, 37)
