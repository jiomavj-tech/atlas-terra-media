"""Cabed-en-Aras e Ephel Brandir de perto, em Beleriand: o desfiladeiro fundo e estreito do Teiglin, de paredes de pedra,
onde Túrin matou Glaurung e onde Nienor e depois o próprio Túrin morreram, e no alto de Amon Obel a aldeia cercada de Ephel Brandir, onde Túrin morou como Turambar.
Desenho do Atlas.
Uso: python3 perto_cabed_en_aras.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perto_base import Lugar, ruido, suave, C
RECT = (290, 330, 334, 378)
VX, VY, VR = 316.0, 349.0, 2.1
_DT = {}
def dagua(L, xs, ys):
    """distância (em unidades) até a água do mapa; 0 dentro dela"""
    if 'd' not in _DT:
        m = (L.WAT < 0.5).astype(np.uint8)
        _DT['d'] = cv2.distanceTransform(m, cv2.DIST_L2, 5).astype(np.float32)/2.0
    return L.amostra(_DT['d'], xs, ys)
GARGANTA = (342.5, 358)   # trecho de y onde o rio corre fundo entre as colinas
def relevo(L, xs, ys, base, w, h):
    d = dagua(L, xs, ys)+0.3
    trecho = suave((ys-GARGANTA[0])/3.0)*suave((GARGANTA[1]-ys)/3.0)*suave((xs-303)/3.0)*suave((327-xs)/2.0)
    rid = ruido(w, h, 24, 3, 8)
    # paredes de pedra quase a prumo dos dois lados e o leito estreito lá embaixo
    beira = np.maximum(base, 0.16+rid*0.01)
    perfil = suave((d-0.55)/1.1)
    garg = 0.0+perfil*(beira-0.0)
    k = trecho*suave((4.0-d)/1.5)
    hh = base*(1-k)+garg*k
    return hh
def pinta(L, T):
    xs, ys, n2 = T['xs'], T['ys'], T['n2']
    d = dagua(L, xs, ys)+0.3
    trecho = suave((ys-GARGANTA[0])/3.0)*suave((GARGANTA[1]-ys)/3.0)*suave((xs-303)/3.0)*suave((327-xs)/2.0)
    leito = suave((0.55-d)/0.25)*trecho
    T['agua'] = np.maximum(T['agua']*(1-trecho), leito)
    T['agua_propria'] = leito
    paredes = suave((2.0-d)/0.8)*(1-leito)*trecho
    T['col'] = T['col']*(1-paredes[..., None])+C(96, 90, 84)*(1+n2*0.14)*paredes[..., None]
    T['col'] = T['col']*(1-leito[..., None])+C(58, 98, 116)*leito[..., None]
    esp = leito*suave((ruido(L.TW, L.TH, 90, 2, 12)+0.1)/0.3)*0.5
    T['col'] = T['col']*(1-esp[..., None])+C(200, 214, 220)*esp[..., None]
    T['pedra'] = np.maximum(T['pedra'], paredes)
    # Ephel Brandir: a clareira da aldeia no alto de Amon Obel
    dv = np.hypot(xs-VX, ys-VY)
    clareira = suave((VR+0.5-dv)/0.6)*(1-T['agua'])
    T['col'] = T['col']*(1-clareira[..., None]*0.75)+C(176, 164, 104)*(1+n2*0.1)*clareira[..., None]*0.75
    T['proprio'] = np.maximum(T.get('proprio', 0*clareira), clareira)
def modelos(L):
    MOD = []; TOPS = []
    rng = np.random.default_rng(4)
    ys_, xs_ = np.where(L.WAT[int(GARGANTA[0]*2)+4:int(GARGANTA[1]*2)-4, 606:670] > 0.5)
    pts = np.stack([xs_/2.0+303, ys_/2.0+GARGANTA[0]+2], 1)
    for i in rng.choice(len(pts), 12, replace=False):
        x, y = pts[i]; s = rng.uniform(0.12, 0.26)
        MOD.append(['blobA', round(float(x), 2), round(float(y), 2), round(L.gz(x, y)-0.05, 2), [[s, 0], [s*0.9, s*0.6], [s*0.4, s*1.0], [0.02, s*1.1]], 6, '#6f6a62'])
    cx, cy = pts.mean(0)
    TOPS.append([round(float(cx), 2), round(float(cy), 2), 0.5, 0.6])
    # Ephel Brandir, a aldeia dos Homens de Brethil no alto de Amon Obel: paliçada, o salão de Brandir e casas de madeira
    MAD, TE = '#7a5e3e', '#5a4a30'
    MOD.append(['wall', [[round(VX+np.cos(a)*VR, 2), round(VY+np.sin(a)*VR, 2)] for a in np.linspace(0, 2*np.pi, 25)], 0.45, MAD, 0.12])
    z = L.gz(VX, VY)
    MOD.append(['boxA', VX, VY, 0.55, 0.28, z-0.05, z+0.5, 0.3, MAD, TE])
    rv = np.random.default_rng(71)
    for i in range(12):
        a = rv.uniform(0, 2*np.pi); r = rv.uniform(0.9, VR-0.35)
        x, y = VX+np.cos(a)*r, VY+np.sin(a)*r; z = L.gz(x, y)
        MOD.append(['boxA', round(x, 2), round(y, 2), 0.2, 0.14, z-0.05, z+0.28, round(float(a), 2), MAD, TE])
    TOPS.append([VX, VY, 0.8, 1.0])
    # as árvores sorteadas ficam em volta da aldeia, fora da paliçada
    return MOD, TOPS, [VX, VY]
if __name__ == '__main__':
    L = Lugar(sys.argv[1], sys.argv[2], 'cabed-en-aras', 'Cabed-en-Aras', RECT)
    L.fazer(relevo, pinta, modelos, {'seed': 47, 'arv': [320, 3.0, 22.0], 'tipos': [1, 2]})
