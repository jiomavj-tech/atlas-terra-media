"""Lago de Mithrim de perto, em Beleriand: o grande lago do leste de Hithlum, com os dois acampamentos dos Noldor,
o de Fingolfin na margem norte e o dos filhos de Fëanor na margem sul, com tendas e estandartes. Desenho do Atlas.
Uso: python3 perto_mithrim.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (194, 94, 248, 142)
_D = {}
def dagua(L, xs, ys):
    if 'd' not in _D:
        _D['d'] = cv2.distanceTransform((L.WAT < 0.5).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)/2.0
    return L.amostra(_D['d'], xs, ys)
def relevo(L, xs, ys, base, w, h):
    return base
def pinta(L, T):
    xs, ys, n2 = T['xs'], T['ys'], T['n2']
    d = dagua(L, xs, ys)
    # a praia: uma faixa clara de seixos em volta do lago
    praia = suave((1.0-d)/0.5)*(1-T['agua'])
    T['col'] = T['col']*(1-praia[..., None]*0.6)+C(160, 152, 128)*(1+n2*0.1)*praia[..., None]*0.6
    T['proprio'] = praia
def acampamento(L, MOD, lado, cor, rng):
    # tendas espalhadas numa faixa de 1,5 a 4 unidades da água, na margem do lado pedido (norte: y menor)
    x0, y0, x1, y1 = RECT; n = 0; t = 0
    while n < 34 and t < 4000:
        t += 1; x = rng.uniform(x0+6, x1-6); y = rng.uniform(y0+5, y1-5)
        if (lado == 'norte' and y > 112) or (lado == 'sul' and y < 124): continue
        d = float(dagua(L, np.array([[x]], np.float32), np.array([[y]], np.float32))[0, 0])
        if not (1.5 < d < 4.5): continue
        z = L.gz(x, y); r = rng.uniform(0.18, 0.28)
        MOD.append(['cylA', round(x, 2), round(y, 2), round(z-0.05, 2), round(z+r*2.2, 2), round(r, 2), 0.02, 6, '#e8e2d0' if rng.random() < 0.7 else cor]); n += 1
        if n % 7 == 0:
            MOD.append(['cylA', round(x+0.4, 2), round(y, 2), round(z-0.05, 2), round(z+1.4, 2), 0.02, 0.02, 4, '#5a4a38'])
            MOD.append(['boxA', round(x+0.55, 2), round(y, 2), 0.15, 0.02, round(z+1.05, 2), round(z+1.35, 2), 0.0, cor])
def modelos(L):
    MOD = []; TOPS = []; rng = np.random.default_rng(23)
    acampamento(L, MOD, 'norte', '#3c5a9a', rng)    # Fingolfin: azul
    acampamento(L, MOD, 'sul', '#9a3a32', rng)      # filhos de Fëanor: vermelho
    TOPS.append([221.0, 117.0, 0.3, 0.4])
    return MOD, TOPS, [221.0, 117.0]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'mithrim', 'Mithrim', RECT)
    L.fazer(relevo, pinta, modelos, {'seed': 29, 'arv': [80, 18.0, 30.0], 'tipos': [0, 2]})
