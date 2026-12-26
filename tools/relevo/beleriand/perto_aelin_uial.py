"""Lagos do Crepúsculo de perto, em Beleriand: Aelin-uial, onde o Aros encontra o Sirion, com muitas lagoas rasas,
juncos e brejos entre os braços do rio, na beira de Doriath. Desenho do Atlas.
Uso: python3 perto_aelin_uial.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (338, 440, 386, 486)
_D = {}
def dagua(L, xs, ys):
    if 'd' not in _D:
        _D['d'] = cv2.distanceTransform((L.WAT < 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)/2.0
    return L.amostra(_D['d'], xs, ys)
def lagoas(L, xs, ys):
    # lagoas rasas espalhadas no brejo, só perto da água
    d = dagua(L, xs, ys)
    if 'n' not in _D:
        _D['n'] = ruido(400, 400, 14, 3, 31)
    n = cv2.remap(_D['n'], ((xs-RECT[0])/(RECT[2]-RECT[0])*399).astype(np.float32), ((ys-RECT[1])/(RECT[3]-RECT[1])*399).astype(np.float32), cv2.INTER_LINEAR)
    perto = suave((6.0-d)/2.5)
    return suave((n-0.18)/0.06)*perto*suave((d-0.4)/0.3)
def relevo(L, xs, ys, base, w, h):
    # margens em rampa suave até a água, em vez de barrancos de pé
    d = dagua(L, xs, ys)
    hh = np.minimum(base, 0.006+np.maximum(d-0.3, 0)*0.011)
    hh = np.where(base <= 0.004, base, hh)
    p = lagoas(L, xs, ys)
    return hh*(1-p)+np.minimum(hh, 0.012)*p
def pinta(L, T):
    xs, ys, n1, n2 = T['xs'], T['ys'], T['n1'], T['n2']
    d = dagua(L, xs, ys)
    p = lagoas(L, xs, ys)
    T['agua'] = np.maximum(T['agua'], p); T['agua_propria'] = p
    T['col'] = T['col']*(1-p[..., None])+C(84, 112, 124)*p[..., None]
    junco = suave((7.0-d)/3.0)*(1-T['agua'])
    T['col'] = T['col']*(1-junco[..., None]*0.45)+C(150, 150, 92)*(1+n2*0.12)*junco[..., None]*0.45
    T['proprio'] = np.maximum(p, junco)
def modelos(L):
    TREES = []; rng = np.random.default_rng(103); t = 0
    while len(TREES) < 120 and t < 9000:
        t += 1; x = rng.uniform(RECT[0]+2, RECT[2]-2); y = rng.uniform(RECT[1]+2, RECT[3]-2)
        X = np.array([[x]], np.float32); Y = np.array([[y]], np.float32)
        d = float(dagua(L, X, Y)[0, 0])
        if lagoas(L, X, Y)[0, 0] > 0.05 or not (0.8 < d < 5.0): continue
        TREES.append([round(x, 2), round(y, 2), round(float(rng.uniform(0.7, 1.1)), 2), 2, 0.36, 0.48, 0.2])
    _D['trees'] = TREES
    return [], [[361.6, 465.1, 0.3, 0.4]], [361.6, 465.1]
if __name__ == '__main__':
    import json
    L = Lugar(sys.argv[1], sys.argv[2], 'aelin-uial', 'Lagos do Crepúsculo', RECT)
    d = L.fazer(relevo, pinta, modelos)
    d['trees'] = _D['trees']
    json.dump(d, open(os.path.join(sys.argv[1], 'perto_aelin_uial.json'), 'w'), separators=(',', ':'))
    print('salgueiros', len(_D['trees']))
