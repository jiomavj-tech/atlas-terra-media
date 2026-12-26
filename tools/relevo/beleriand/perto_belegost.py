"""Belegost de perto, em Beleriand: o portão dos anões de Belegost, a Grande Fortaleza, na encosta leste das Montanhas Azuis,
com o mesmo desenho de portão de Nogrod (perto_nogrod.py). O desenho do portão é do Atlas.
Uso: python3 perto_belegost.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_nogrod import portao
if __name__ == '__main__':
    portao('belegost', 'Belegost', (736, 250, 784, 298), {'porta': (760.5, 274.0), 'ang': 0.0, 'estrada': 14.0}, 101)
