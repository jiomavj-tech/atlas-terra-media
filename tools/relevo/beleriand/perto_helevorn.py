"""Lago Helevorn de perto, em Beleriand: o lago fundo e escuro ao pé do Monte Rerir, onde Caranthir morou,
com margens altas e matas escuras e a casa fortificada dele na margem norte. Desenho do Atlas.
Uso: python3 perto_helevorn.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, suave, C
RECT = (682, 186, 730, 234)
_D = {}
def dagua(L, xs, ys):
    if 'd' not in _D:
        _D['d'] = cv2.distanceTransform((L.WAT < 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)/2.0
    return L.amostra(_D['d'], xs, ys)
def relevo(L, xs, ys, base, w, h):
    d = dagua(L, xs, ys)
    # margens altas em volta do lago, mais altas ao norte, do lado do Monte Rerir
    norte = suave((212.0-ys)/14.0)
    anel = suave((d-0.4)/2.5)*np.exp(-np.maximum(d-4.0, 0)/8.0)
    return base+anel*(0.012+0.035*norte)*(base > 0.0)
def pinta(L, T):
    xs, ys, n1 = T['xs'], T['ys'], T['n1']
    lago = T['agua']
    # a água funda e escura
    T['col'] = T['col']*(1-lago[..., None]*0.75)+C(22, 34, 46)*lago[..., None]*0.75
    T['agua_propria'] = lago
    d = dagua(L, xs, ys)
    mata = suave((d-0.8)/1.0)*suave((6.0-d)/2.0)*(1-lago)
    T['col'] = T['col']*(1-mata[..., None]*0.45)+C(38, 62, 40)*(1+n1*0.1)*mata[..., None]*0.45
    T['proprio'] = np.maximum(lago, mata)
def modelos(L):
    PE, TE = '#8a8276', '#4a3c34'
    MOD = []; TOPS = []
    cx, cy = 706.0, 200.4
    z = L.gz(cx, cy)
    # o salão de Caranthir, com muro em volta e uma torre olhando o lago
    MOD.append(['boxA', cx, cy, 1.1, 0.45, z-0.1, z+0.8, 0.0, PE, TE])
    MOD.append(['wall', [[cx-2.0, cy-1.3], [cx+2.0, cy-1.3], [cx+2.0, cy+1.2], [cx-2.0, cy+1.2], [cx-2.0, cy-1.3]], 0.4, PE, 0.25])
    tx, ty = cx+1.5, cy+0.8; zt = L.gz(tx, ty)
    MOD.append(['cylA', tx, ty, zt-0.1, zt+2.0, 0.32, 0.28, 8, PE])
    MOD.append(['cylA', tx, ty, zt+2.0, zt+2.7, 0.34, 0.03, 8, TE])
    TOPS.append([cx, cy, 2.8, 3.0])
    return MOD, TOPS, [706.0, 212.0]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'helevorn', 'Helevorn', RECT)
    L.fazer(relevo, pinta, modelos, {'seed': 53, 'arv': [220, 9.0, 22.0], 'tipos': [0, 1]})
