"""Taur-nu-Fuin de perto, em Beleriand: a Floresta sob a Noite, que Dorthonion virou depois da Dagor Bragollach.
Pinheiros escuros e cerrados, chão quase preto e clareiras mortas, onde Gwindor achou Beleg e onde Beleg morreu
pela mão de Túrin. Desenho do Atlas. Uso: python3 perto_taur_nu_fuin.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (380, 160, 428, 208)
_D = {}
def relevo(L, xs, ys, base, w, h):
    return base
def pinta(L, T):
    xs, ys, n1, n2 = T['xs'], T['ys'], T['n1'], T['n2']
    m = 1-T['agua']
    cor = C(32, 40, 34)*(1+n1*0.12)
    T['col'] = T['col']*(1-m[..., None]*0.7)+cor*m[..., None]*0.7
    clareira = suave((ruido(L.TW, L.TH, 25, 2, 21)-0.32)/0.1)*m
    T['col'] = T['col']*(1-clareira[..., None]*0.5)+C(70, 64, 56)*clareira[..., None]*0.5
    T['proprio'] = m
def modelos(L):
    rng = np.random.default_rng(127); TREES = []
    while len(TREES) < 520:
        x = rng.uniform(RECT[0]+1, RECT[2]-1); y = rng.uniform(RECT[1]+1, RECT[3]-1)
        g = float(rng.uniform(0.05, 0.12))
        # pinheiros escuros, quase pretos, alguns tortos
        TREES.append([round(x, 2), round(y, 2), round(float(rng.uniform(0.9, 1.5)), 2), 0, round(g*0.8, 3), round(g, 3), round(g*0.85, 3)])
    _D['trees'] = TREES
    return [], [[404.0, 184.0, 1.0, 1.0]], [404.0, 184.0]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'taur-nu-fuin', 'Taur-nu-Fuin', RECT)
    d = L.fazer(relevo, pinta, modelos)
    d['trees'] = _D['trees']
    json.dump(d, open(os.path.join(sys.argv[1], 'perto_taur_nu_fuin.json'), 'w'), separators=(',', ':'))
