"""Losgar de perto, em Beleriand: a praia na boca do Estreito de Drengist onde Fëanor queimou os navios dos Teleri,
com os cascos negros e queimados na água rasa e na areia, e o chão chamuscado na beira. Desenho do Atlas.
Uso: python3 perto_losgar.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (44, 110, 92, 158)
_D = {}
def dagua(L, xs, ys):
    if 'd' not in _D:
        _D['d'] = cv2.distanceTransform((L.WAT < 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)/2.0
        _D['t'] = cv2.distanceTransform((L.WAT >= 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)/2.0
    return L.amostra(_D['d'], xs, ys)
def relevo(L, xs, ys, base, w, h):
    # praia em rampa suave até a água, sem barranco
    d = dagua(L, xs, ys)
    hh = np.minimum(base, 0.006+np.maximum(d-0.3, 0)*0.011)
    return np.where(base <= 0.004, base, hh)
def pinta(L, T):
    xs, ys, n1, n2 = T['xs'], T['ys'], T['n1'], T['n2']
    d = dagua(L, xs, ys)
    zona = suave((70.0-xs)/6.0)*suave((xs-48.0)/3.0)
    praia = suave((1.6-d)/0.6)*(1-T['agua'])
    T['col'] = T['col']*(1-praia[..., None]*0.6)+C(176, 164, 132)*praia[..., None]*0.6
    # o chão chamuscado na praia do norte, onde os navios queimaram
    cinza = zona*suave((4.0-d)/1.5)*(1-T['agua'])*suave((ruido(L.TW, L.TH, 40, 3, 5)+0.2)/0.3)*suave((134.0-ys)/2.0)
    T['col'] = T['col']*(1-cinza[..., None]*0.7)+C(40, 36, 34)*cinza[..., None]*0.7
    T['proprio'] = np.maximum(praia, cinza)
def modelos(L):
    MOD = []
    rng = np.random.default_rng(107); n = 0; t = 0
    while n < 11 and t < 3000:
        t += 1; x = rng.uniform(50, 68); y = rng.uniform(127, 136)
        X = np.array([[x]], np.float32); Y = np.array([[y]], np.float32)
        a = float(L.amostra(L.WAT, X, Y)[0, 0]); d = float(dagua(L, X, Y)[0, 0])
        dt = float(L.amostra(_D['t'], X, Y)[0, 0])
        if not ((a > 0.5 and dt < 2.0) or (a <= 0.5 and d < 0.8)): continue
        # cascos queimados, sem vela, alguns tortos
        MOD.append(['boat', round(x, 2), round(y, 2), round(float(rng.uniform(-0.6, 0.6)+(0 if rng.random() < 0.7 else 3.14)), 2), '#2a2420', '#1c1816']); n += 1   # vela queimada como cor; o número 0 dava cor inválida (12.186)
    return MOD, [[58.0, 131.0, 0.5, 0.6]], [58.0, 131.0]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'losgar', 'Losgar', RECT)
    L.fazer(relevo, pinta, modelos)
