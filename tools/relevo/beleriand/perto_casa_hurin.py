"""Casa de Húrin de perto, em Beleriand: a casa de Húrin e Morwen em Dor-lómin, onde Túrin nasceu,
com o salão de madeira, os anexos, a cerca, os campos e o riacho Nen Lalaith que desce das montanhas. Desenho do Atlas.
Uso: python3 perto_casa_hurin.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (146, 166, 194, 214)
CX, CY = 168.0, 192.0
RIO = [(176.0, 210.0), (174.0, 202.0), (171.5, 196.5), (170.6, 193.0), (166.0, 186.0), (160.0, 178.0), (154.0, 170.0)]
def drio(xs, ys):
    # o riacho serpenteia um pouco
    xs = xs+0.55*np.sin(ys*0.9)+0.25*np.sin(ys*2.3+1.0)
    d = np.full_like(xs, 99.0)
    for (ax, ay), (bx, by) in zip(RIO[:-1], RIO[1:]):
        vx, vy = bx-ax, by-ay
        t = np.clip(((xs-ax)*vx+(ys-ay)*vy)/(vx*vx+vy*vy), 0, 1)
        d = np.minimum(d, np.hypot(xs-ax-t*vx, ys-ay-t*vy))
    return d
def relevo(L, xs, ys, base, w, h):
    r = suave((0.55-drio(xs, ys))/0.35)
    return base*(1-r*0.25)
def pinta(L, T):
    xs, ys, n1, n2 = T['xs'], T['ys'], T['n1'], T['n2']
    r = suave((0.5-drio(xs, ys))/0.3)
    T['agua'] = np.maximum(T['agua'], r); T['agua_propria'] = r
    T['col'] = T['col']*(1-r[..., None])+C(70, 120, 140)*r[..., None]
    # campos em faixas perto da casa
    d = np.hypot(xs-CX, (ys-CY)*1.2)
    campo = suave((7.0-d)/2.0)*(1-r)
    faixa = (np.sin((xs*0.9+ys*0.4)*2.2) > 0).astype(np.float32)
    cc = np.where(faixa[..., None] > 0, C(170, 160, 92), C(118, 140, 70))
    T['col'] = T['col']*(1-campo[..., None]*0.6)+cc*(1+n2*0.08)*campo[..., None]*0.6
    T['proprio'] = np.maximum(r, campo)
def modelos(L):
    MAD, TE, PE = '#7a5a3a', '#4e3e2c', '#8c8478'
    MOD = []; TOPS = []
    z = L.gz(CX, CY)
    # o salão comprido de Húrin, com base de pedra, e dois anexos
    MOD.append(['boxA', CX, CY, 0.9, 0.36, z-0.1, z+0.15, 0.5, PE])
    MOD.append(['boxA', CX, CY, 0.85, 0.32, z+0.15, z+0.6, 0.5, MAD, TE])
    for dx, dy, a in ((1.3, 0.9, 2.0), (-1.2, 0.8, 0.5)):
        x, y = CX+dx, CY+dy; zz = L.gz(x, y)
        MOD.append(['boxA', round(x, 2), round(y, 2), 0.35, 0.2, zz-0.05, zz+0.35, a, MAD, TE])
    # a cerca do terreiro
    pts = [[CX-2.2, CY-1.4], [CX+2.4, CY-1.4], [CX+2.4, CY+1.8], [CX-2.2, CY+1.8], [CX-2.2, CY-1.4]]
    MOD.append(['wall', pts, 0.18, MAD, 0.06])
    TOPS.append([CX, CY, 0.8, 1.0])
    return MOD, TOPS, [CX, CY]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'casa-hurin', 'Casa de Húrin', RECT)
    L.fazer(relevo, pinta, modelos, {'seed': 79, 'arv': [120, 6.0, 24.0], 'tipos': [1, 2]})
