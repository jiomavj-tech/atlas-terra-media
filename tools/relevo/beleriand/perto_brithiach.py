"""Vau de Brithiach de perto, em Beleriand: o vau de pedras do Sirion ao norte de Brethil, no caminho entre Brethil e Dimbar.
A água corre larga e rasa sobre as pedras, e o caminho desce dos dois lados até a beira. Desenho do Atlas.
Uso: python3 perto_brithiach.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (322, 280, 366, 318)
_D = {}
def dagua(L, xs, ys):
    if 'd' not in _D:
        _D['d'] = cv2.distanceTransform((L.WAT < 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)/2.0
    return L.amostra(_D['d'], xs, ys)
VY = 300.0
def relevo(L, xs, ys, base, w, h):
    d = dagua(L, xs, ys)
    hh = np.minimum(base, 0.006+np.maximum(d-0.3, 0)*0.011)
    return np.where(base <= 0.004, base, hh)
def pinta(L, T):
    xs, ys, n1, n2 = T['xs'], T['ys'], T['n1'], T['n2']
    d = dagua(L, xs, ys)
    vau = suave((1.6-np.abs(ys-VY))/0.5)
    # a água rasa do vau, mais clara e cheia de pedras
    raso = vau*T['agua']
    T['col'] = T['col']*(1-raso[..., None]*0.5)+C(110, 140, 140)*raso[..., None]*0.5
    T['agua_propria'] = raso
    # o caminho, de leste (Dimbar) a oeste (Brethil), descendo até a beira
    cam = suave((0.45-np.abs(ys-VY-0.25*np.sin(xs*0.3)))/0.2)*(1-T['agua'])
    T['col'] = T['col']*(1-cam[..., None]*0.65)+C(150, 136, 104)*cam[..., None]*0.65
    praia = suave((1.2-d)/0.5)*(1-T['agua'])*vau
    T['col'] = T['col']*(1-praia[..., None]*0.5)+C(160, 152, 128)*praia[..., None]*0.5
    T['proprio'] = np.maximum(cam, praia)
def modelos(L):
    MOD = []; rng = np.random.default_rng(131); n = 0; t = 0
    while n < 40 and t < 4000:
        t += 1; x = rng.uniform(RECT[0]+3, RECT[2]-3); y = VY+rng.uniform(-1.3, 1.3)
        X = np.array([[x]], np.float32); Y = np.array([[y]], np.float32)
        if L.amostra(L.WAT, X, Y)[0, 0] < 0.5: continue
        z = L.gz(x, y); r = float(rng.uniform(0.1, 0.22))
        MOD.append(['blobA', round(x, 2), round(y, 2), round(z-0.05, 2), [[r, 0], [r*0.85, r*0.5], [0, r*0.8]], 6, '#8a8478']); n += 1
    return MOD, [[331.0, VY, 0.5, 0.6]], [331.0, VY]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'brithiach', 'Vau de Brithiach', RECT)
    L.fazer(relevo, pinta, modelos, {'seed': 137, 'arv': [160, 5.0, 22.0], 'tipos': [1, 2]})
