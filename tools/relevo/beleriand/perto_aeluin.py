"""Tarn Aeluin de perto, em Beleriand: o lago no alto de Dorthonion, de água clara, que Melian tinha abençoado.
Ali Barahir e os seus doze companheiros se esconderam, entre pedras e urzes, até serem traídos. Desenho do Atlas.
Uso: python3 perto_aeluin.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (432, 168, 480, 216)
_D = {}
def dagua(L, xs, ys):
    if 'd' not in _D:
        _D['d'] = cv2.distanceTransform((L.WAT < 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)/2.0
    return L.amostra(_D['d'], xs, ys)
PEDRAS = [(451.0, 187.5, 0.9), (462.2, 190.0, 0.7), (461.0, 197.5, 1.0), (450.0, 196.0, 0.6), (455.5, 200.0, 0.8), (447.5, 191.5, 0.7)]
def pedras(xs, ys):
    m = np.zeros_like(xs)
    for x, y, r in PEDRAS: m = np.maximum(m, suave((r-np.hypot(xs-x, ys-y))/0.6))
    return m
def relevo(L, xs, ys, base, w, h):
    # a charneca em volta do lago fica mais suave: de perto as encostas da borda viravam paredes cinzentas
    sg = 2.2*w/(RECT[2]-RECT[0])
    lisa = cv2.GaussianBlur(base, (0, 0), sg)
    d = dagua(L, xs, ys)
    k = suave((14.0-d)/6.0)*suave((d-0.3)/0.4)
    hh = base*(1-k)+np.minimum(base, lisa)*k
    # o lago fica no alto da charneca, quase rente ao chão em volta, e a margem desce em rampa contínua até a água
    L0 = 0.275
    hh = np.maximum(np.minimum(hh, L0+0.004+np.maximum(d-0.3, 0)*0.012), L0+0.003)
    hh = np.where(d <= 0.05, L0, hh)
    return hh+0.006*pedras(xs, ys)   # o relevo das pedras bem baixo: os blocos de pedra fazem o volume (12.188)
def pinta(L, T):
    xs, ys, n1, n2 = T['xs'], T['ys'], T['n1'], T['n2']
    lago = T['agua']
    # a água clara e azul do lago abençoado
    T['col'] = T['col']*(1-lago[..., None]*0.7)+C(70, 128, 176)*lago[..., None]*0.7
    T['agua_propria'] = lago
    # urzes roxas em manchas pela charneca, e as pedras cinzentas
    urze = suave((ruido(L.TW, L.TH, 60, 3, 7)-0.1)/0.2)*(1-lago)
    T['col'] = T['col']*(1-urze[..., None]*0.18)+C(120, 84, 112)*(1+n2*0.1)*urze[..., None]*0.18
    p = pedras(xs, ys)
    T['col'] = T['col']*(1-p[..., None]*0.8)+C(128, 126, 120)*(1+n1*0.12)*p[..., None]*0.8
    T['proprio'] = np.maximum(lago, p)
def modelos(L):
    MOD = []; TOPS = []
    # o abrigo dos proscritos: três abrigos de galhos junto das pedras a nordeste do lago
    for x, y, a in ((460.6, 188.2, 0.4), (461.8, 189.6, 1.2), (459.6, 189.8, 2.2)):
        z = L.gz(x, y)
        MOD.append(['boxA', x, y, 0.62, 0.44, z-0.05, z+0.5, a, '#6a5a42', '#4a5a34'])
    # a fogueira pequena no meio dos abrigos (12.188)
    z = L.gz(460.7, 189.3)
    MOD.append(['blobA', 460.7, 189.3, z-0.02, [[0.14, 0], [0.1, 0.12], [0.05, 0.24], [0.0, 0.32]], 8, '#ff8a2a'])
    MOD.append(['capA', 460.7, 189.3, z+0.01, 0, 0.26, 10, '#4a3a2a'])
    # pedras grandes, como blocos soltos: mais baixas e largas, como rochas de charneca (12.188)
    rng = np.random.default_rng(61)
    for x, y, r in PEDRAS:
        z = L.gz(x, y)
        MOD.append(['blobA', x, y, z-0.08, [[r*0.55, 0], [r*0.58, 0.12], [r*0.48, 0.24], [r*0.28, 0.33], [0, 0.36]], 7, '#8a8780'])
    # juncos em tufos na beira da água (12.188)
    n = 0
    for _ in range(900):
        if n >= 70: break
        x = float(rng.uniform(445, 467)); y = float(rng.uniform(183, 203))
        d = float(np.ravel(dagua(L, np.array([x]), np.array([y])))[0])
        if not (0.15 < d < 0.9): continue
        z = L.gz(x, y); hh = float(rng.uniform(0.22, 0.4))
        MOD.append(['cylA', round(x, 2), round(y, 2), z-0.03, z+hh, 0.07, 0.015, 5, '#6a7a3a' if n % 3 else '#8a7a4a'])
        n += 1
    TOPS.append([456.0, 193.0, 0.3, 0.4])
    return MOD, TOPS, [456.0, 193.0]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'aeluin', 'Tarn Aeluin', RECT)
    L.fazer(relevo, pinta, modelos, {'seed': 67, 'arv': [200, 6.0, 24.0], 'tipos': [0]})
