"""Nan-tathren de perto, em Beleriand: a Terra dos Salgueiros, onde o Narog encontra o Sirion, com prados floridos,
poças entre os braços dos rios e salgueiros na beira da água. Tuor e os que escaparam de Gondolin descansaram ali.
Desenho do Atlas. Uso: python3 perto_nan_tathren.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (312, 562, 360, 606)
_D = {}
def dagua(L, xs, ys):
    if 'd' not in _D:
        _D['d'] = cv2.distanceTransform((L.WAT < 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)/2.0
    return L.amostra(_D['d'], xs, ys)
POCAS = [(326.0, 590.0, 1.3), (340.0, 578.0, 1.0), (330.0, 596.5, 0.9), (346.0, 594.0, 1.1), (322.0, 582.0, 0.8)]
def pocas(xs, ys):
    m = np.zeros_like(xs)
    for x, y, r in POCAS: m = np.maximum(m, suave((r-np.hypot(xs-x, (ys-y)*1.3))/0.4))
    return m
def relevo(L, xs, ys, base, w, h):
    # o vale fica baixo e plano, com as poças rasas
    hh = np.minimum(base, 0.05+(base-0.05)*0.4)
    p = pocas(xs, ys); hh = hh*(1-p)+0.012*p
    return hh
def pinta(L, T):
    xs, ys, n1, n2 = T['xs'], T['ys'], T['n1'], T['n2']
    p = pocas(xs, ys)
    T['agua'] = np.maximum(T['agua'], p); T['agua_propria'] = p
    T['col'] = T['col']*(1-p[..., None])+C(62, 116, 130)*p[..., None]
    prado = (1-T['agua'])
    T['col'] = T['col']*(1-prado[..., None]*0.35)+C(118, 156, 72)*(1+n1*0.1)*prado[..., None]*0.35
    fl = prado*suave((ruido(L.TW, L.TH, 220, 2, 17)-0.3)/0.15)
    flc = np.where(ruido(L.TW, L.TH, 40, 2, 19)[..., None] > 0, C(214, 200, 90), C(210, 150, 190))
    T['col'] = T['col']*(1-fl[..., None]*0.55)+flc*fl[..., None]*0.55
    T['proprio'] = prado
def modelos(L):
    MOD = []; TOPS = []; TREES = []; rng = np.random.default_rng(31); t = 0
    while len(TREES) < 140 and t < 9000:
        t += 1; x = rng.uniform(RECT[0]+2, RECT[2]-2); y = rng.uniform(RECT[1]+2, RECT[3]-2)
        d = float(dagua(L, np.array([[x]], np.float32), np.array([[y]], np.float32))[0, 0])
        if pocas(np.array([[x]]), np.array([[y]]))[0, 0] > 0.05: continue
        dp = min(np.hypot(x-px, (y-py)*1.3)-r for px, py, r in POCAS)
        if not (0.8 < min(d, dp+0.6) < 3.2): continue
        # salgueiros: copa redonda, verde-amarelada
        TREES.append([round(x, 2), round(y, 2), round(float(rng.uniform(0.8, 1.25)), 2), 2, round(float(rng.uniform(0.34, 0.42)), 2), round(float(rng.uniform(0.46, 0.54)), 2), 0.16])
    _D['trees'] = TREES
    TOPS.append([334.4, 585.2, 0.3, 0.4])
    return MOD, TOPS, [334.4, 585.2]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'nan-tathren', 'Nan-tathren', RECT)
    d = L.fazer(relevo, pinta, modelos)
    d['trees'] = _D['trees']
    json.dump(d, open(os.path.join(sys.argv[1], 'perto_nan_tathren.json'), 'w'), separators=(',', ':'))
    print('salgueiros', len(_D['trees']))
