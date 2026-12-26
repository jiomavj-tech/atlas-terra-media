"""Ilha de Balar de perto, em Beleriand: os portos que Círdan fez na ilha depois da queda de Eglarest e Brithombar,
onde moraram ele e Ereinion Gil-galad, com molhes, navios, casas e a torre. Desenho do Atlas, com o mesmo desenho de porto
de Eglarest (perto_eglarest.py). Uso: python3 perto_balar.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_eglarest import porto
if __name__ == '__main__':
    porto('balar', 'Ilha de Balar', (246, 666, 296, 712), {
        'c': (267.0, 689.0), 'rc': 4.4, 'boca': (276.0, 688.5), 'rp': 3.5, 'torre': (269.6, 691.6),
        'molhes': [[(271.3, 685.2), (274.0, 684.6), (276.4, 685.6)], [(272.6, 692.5), (275.2, 693.2), (277.4, 691.8)]],
        'navios': [(275.2, 688.2, 0.1), (276.6, 690.0, -0.3), (274.2, 689.8, 0.2), (281.0, 690.0, 1.2)], 'casas': 50}, 47)
