"""Tol Galen de perto, em Beleriand: a ilha verde no rio Adurant, em Ossiriand, onde Beren e Lúthien viveram
depois de voltar dos mortos e onde nasceu Dior. Desenho do Atlas.
Uso: python3 perto_tol_galen.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
from scipy import ndimage as nd
RECT = (676, 576, 720, 620)
_I = {}
def ilha(L, xs, ys):
    if 'm' not in _I:
        x0, y0, x1, y1 = [v*2 for v in RECT]
        w = L.WAT[y0:y1, x0:x1] > 0.5
        f = nd.binary_fill_holes(w) & ~w
        lab, n = nd.label(f); big = (lab == (np.bincount(lab.ravel())[1:].argmax()+1)) if n else f
        m = np.zeros_like(L.WAT, np.float32); m[y0:y1, x0:x1] = big
        _I['m'] = cv2.GaussianBlur(m, (0, 0), 1.0)
        yy, xx = np.nonzero(big); _I['c'] = (float(xx.mean()/2+RECT[0]), float(yy.mean()/2+RECT[1]))
    return L.amostra(_I['m'], xs, ys)
def relevo(L, xs, ys, base, w, h):
    m = suave((ilha(L, xs, ys)-0.2)/0.5)
    rid = ruido(w, h, 14, 3, 9)
    return base+m*(0.012+rid*0.004)
def pinta(L, T):
    xs, ys, n1, n2 = T['xs'], T['ys'], T['n1'], T['n2']
    m = suave((ilha(L, xs, ys)-0.35)/0.3)
    verde = C(92, 150, 64)*(1+n1*0.12+n2*0.06)
    T['col'] = T['col']*(1-m[..., None])+verde*m[..., None]
    # flores claras espalhadas
    fl = m*suave((ruido(L.TW, L.TH, 200, 2, 13)-0.35)/0.15)
    T['col'] = T['col']*(1-fl[..., None]*0.5)+C(230, 226, 170)*fl[..., None]*0.5
    T['proprio'] = m
def modelos(L):
    ilha(L, np.zeros((1, 1)), np.zeros((1, 1)))
    cx, cy = _I['c']
    MOD = []; TOPS = []; z = L.gz(cx, cy)
    # a casa de Beren e Lúthien: pequena, de madeira e telhado de palha
    MOD.append(['boxA', round(cx, 2), round(cy, 2), 0.55, 0.38, z-0.1, z+0.55, 0.5, '#9c7a52', '#b49a5a'])
    MOD.append(['boxA', round(cx, 2), round(cy, 2), 0.45, 0.3, z+0.55, z+0.8, 0.5, '#b49a5a', '#b49a5a'])
    TREES = []
    rng = np.random.default_rng(3); t = 0
    while len(TREES) < 40 and t < 3000:
        t += 1; x = cx+rng.uniform(-6, 6); y = cy+rng.uniform(-9, 9)
        if ilha(L, np.array([[x]], np.float32), np.array([[y]], np.float32))[0, 0] < 0.7 or np.hypot(x-cx, y-cy) < 1.3: continue
        TREES.append([round(x, 2), round(y, 2), round(float(rng.uniform(0.8, 1.2)), 2), int(rng.integers(0, 3)), 0.2, 0.42, 0.18])
    _I['trees'] = TREES
    TOPS.append([round(cx, 2), round(cy, 2), 0.9, 1.0])
    return MOD, TOPS, [cx, cy]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'tol-galen', 'Tol Galen', RECT)
    d = L.fazer(relevo, pinta, modelos)
    import json
    d['trees'] = _I['trees']
    json.dump(d, open(os.path.join(sys.argv[1], 'perto_tol_galen.json'), 'w'), separators=(',', ':'))
    print('centro', _I['c'], 'árvores', len(_I['trees']))
