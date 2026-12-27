"""Nan Elmoth de perto, em Beleriand: a floresta mais escura de Beleriand, a leste de Doriath, onde Thingol encontrou
Melian e onde depois morou Eöl, o Elfo Escuro, que fugia do sol. Árvores altas e cerradas, de copa escura, e numa
clareira pequena a casa de Eöl e a forja onde ele fez o galvorn e a espada Anglachel. Desenho do Atlas.
Uso: python3 perto_nan_elmoth.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (508, 360, 552, 404)
CASA = (531.0, 384.0)
_D = {}
def relevo(L, xs, ys, base, w, h):
    return base
def pinta(L, T):
    xs, ys, n1 = T['xs'], T['ys'], T['n1']
    m = 1-T['agua']
    cor = C(30, 44, 34)*(1+n1*0.12)
    T['col'] = T['col']*(1-m[..., None]*0.7)+cor*m[..., None]*0.7
    d = np.hypot(xs-CASA[0], ys-CASA[1])
    cl = suave((2.2-d)/0.8)*m
    T['col'] = T['col']*(1-cl[..., None]*0.6)+C(66, 70, 50)*(1+n1*0.1)*cl[..., None]*0.6
    T['proprio'] = m
def modelos(L):
    rng = np.random.default_rng(161); TREES = []
    while len(TREES) < 560:
        x = rng.uniform(RECT[0]+1, RECT[2]-1); y = rng.uniform(RECT[1]+1, RECT[3]-1)
        if np.hypot(x-CASA[0], y-CASA[1]) < 2.4: continue
        g = float(rng.uniform(0.09, 0.17))
        # árvores de folha larga, altas e escuras (faias e carvalhos sombrios)
        TREES.append([round(x, 2), round(y, 2), round(float(rng.uniform(1.0, 1.6)), 2), int(rng.integers(1, 3)), round(g*0.7, 3), round(g, 3), round(g*0.8, 3)])
    _D['trees'] = TREES
    x, y = CASA; z = L.gz(x, y)
    MOD = [
        ['boxA', x, y, 0.55, 0.36, z-0.05, z+0.42, 0.3, '#2e2a28', '#1e1c1c'],          # a casa de Eöl, de pedra escura
        ['boxA', x+0.85, y+0.45, 0.28, 0.24, z-0.05, z+0.3, 0.3, '#3a3430', '#24201e'],  # a forja
        ['cylA', x+0.98, y+0.5, z+0.28, z+0.62, 0.06, 0.05, 6, '#2a2624'],              # chaminé
        ['capA', x+0.98, y+0.5, z+0.64, 0, 0.07, 8, [1.0, 0.45, 0.15, 1.0]],            # brasa da forja
        ['capA', x+0.62, y+0.38, z+0.05, 0, 0.05, 8, [1.0, 0.55, 0.2, 0.9]],
    ]
    return MOD, [[x, y, 0.6, 0.8]], [x, y]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'nan-elmoth', 'Nan Elmoth', RECT)
    d = L.fazer(relevo, pinta, modelos)
    d['trees'] = _D['trees']
    json.dump(d, open(os.path.join(sys.argv[1], 'perto_nan_elmoth.json'), 'w'), separators=(',', ':'))
