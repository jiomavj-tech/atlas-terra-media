"""Amon Ereb de perto, em Beleriand: a colina solitária no leste, onde Denethor, senhor dos Elfos Verdes, morreu na primeira
batalha de Beleriand. No alto há um monte de pedras e um círculo de pedras em pé em memória dele, que é desenho do Atlas.
Uso: python3 perto_amon_ereb.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (564, 486, 612, 534)
def relevo(L, xs, ys, base, w, h):
    return base
def pinta(L, T):
    xs, ys, n1 = T['xs'], T['ys'], T['n1']
    # a colina fica com a cor do mapa; só o monte de pedras e o círculo são novos
    return
def modelos(L):
    MOD = []; TOPS = []
    ys, xs = np.unravel_index(np.argmax(cv2.GaussianBlur(L.hgt, (0, 0), 2)[972:1068, 1128:1224]), (96, 96))
    cx, cy = (xs+1128)/2.0, (ys+972)/2.0
    z = L.gz(cx, cy)
    MOD.append(['blobA', round(cx, 2), round(cy, 2), z-0.05, [[0.8, 0], [0.7, 0.3], [0.45, 0.6], [0, 0.75]], 8, '#8a867c'])
    rng = np.random.default_rng(83)
    for a in np.linspace(0, 2*np.pi, 8, endpoint=False):
        x, y = cx+np.cos(a)*2.0, cy+np.sin(a)*2.0; zz = L.gz(x, y)
        MOD.append(['boxA', round(x, 2), round(y, 2), 0.12, 0.08, zz-0.05, zz+float(rng.uniform(0.5, 0.75)), round(float(a), 2), '#7e7a72'])
    TOPS.append([round(cx, 2), round(cy, 2), 0.5, 0.6])
    return MOD, TOPS, [round(cx, 2), round(cy, 2)]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'amon-ereb', 'Amon Ereb', RECT)
    L.fazer(relevo, pinta, modelos, {'seed': 89, 'arv': [140, 5.0, 24.0], 'tipos': [1, 2]})
