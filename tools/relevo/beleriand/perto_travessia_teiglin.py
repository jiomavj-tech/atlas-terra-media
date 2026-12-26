"""Travessia do Teiglin de perto, em Beleriand: o vau raso do Teiglin na estrada do sul, com as pedras do vau,
e o túmulo de Finduilas, Haudh-en-Elleth, num morrinho de grama ao lado. Desenho do Atlas.
Uso: python3 perto_travessia_teiglin.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
VX, VY = 276.8, 318.2            # o vau
MX, MY = 271.5, 323.5            # o túmulo
EST = [(290.0, 305.0), (283.0, 312.0), (VX, VY), (270.0, 326.0), (264.0, 336.0), (259.0, 350.0)]   # a estrada, do nordeste ao sudoeste
def dseg(xs, ys, P):
    d = np.full(xs.shape, 1e9, np.float32)
    for (ax, ay), (bx, by) in zip(P[:-1], P[1:]):
        vx, vy = bx-ax, by-ay; t = np.clip(((xs-ax)*vx+(ys-ay)*vy)/(vx*vx+vy*vy), 0, 1)
        d = np.minimum(d, np.hypot(xs-ax-t*vx, ys-ay-t*vy))
    return d
def relevo(L, xs, ys, base, w, h):
    dm = np.hypot(xs-MX, ys-MY)
    monte = suave((1.6-dm)/1.3)
    hh = base+monte*0.018
    # o vau: o leito fica raso e largo no lugar da estrada
    dv = np.hypot(xs-VX, (ys-VY)*1.2)
    vau = suave((2.2-dv)/1.2)*(L.amostra(L.WAT, xs, ys) > 0.3)
    hh = np.maximum(hh, hh*(1-vau)+0.055*vau)
    return hh
def pinta(L, T):
    xs, ys, n2, n1 = T['xs'], T['ys'], T['n2'], T['n1']
    de = dseg(xs, ys, EST)
    est = suave((0.55-de)/0.25)*(1-T['agua'])
    est = est*(0.75+0.25*n1[..., 0])
    T['col'] = T['col']*(1-est[..., None]*0.6)+C(150, 132, 100)*(1+n2*0.08)*est[..., None]*0.6
    dv = np.hypot(xs-VX, (ys-VY)*1.2)
    raso = suave((2.0-dv)/0.8)*T['agua']
    T['col'] = T['col']*(1-raso[..., None]*0.45)+C(120, 140, 130)*raso[..., None]*0.45
    dm = np.hypot(xs-MX, ys-MY)
    monte = suave((1.5-dm)/0.4)
    T['col'] = T['col']*(1-monte[..., None]*0.6)+C(96, 142, 70)*(1+n1*0.1)*monte[..., None]*0.6
    T['proprio'] = np.maximum(est, monte)
def modelos(L):
    MOD = []; TOPS = []
    rng = np.random.default_rng(14)
    # as pedras do vau, atravessando o rio na linha da estrada
    for k in range(9):
        f = k/8.0; x = VX+1.9-f*3.8+rng.uniform(-0.1, 0.1); y = VY-1.7+f*3.4+rng.uniform(-0.1, 0.1); s = rng.uniform(0.15, 0.22)
        MOD.append(['blobA', round(x, 2), round(y, 2), round(L.gz(x, y)-0.05, 2), [[s, 0], [s*0.95, s*0.35], [s*0.5, s*0.6], [0.02, s*0.65]], 7, '#8a847a'])
    # a pedra em pé no alto do túmulo
    z = L.gz(MX, MY); MOD.append(['boxA', MX, MY, 0.14, 0.08, z-0.1, z+0.7, 0.3, '#a09a8e', '#a09a8e'])
    TOPS.append([VX, VY, 0.4, 0.5])
    return MOD, TOPS, [VX, VY]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'travessia-teiglin', 'Travessia do Teiglin', (248, 312, 288, 346))
    L.fazer(relevo, pinta, modelos, {'seed': 67, 'arv': [140, 5.0, 26.0]})
