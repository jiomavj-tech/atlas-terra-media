"""Desenha o mapa de fundo de Beleriand (Primeira Era) para o 3D: altura, cores, matas, água.
Desenho próprio do Atlas; as posições seguem, de um lugar para o outro, o mapa do livro O Silmarillion.
Uso: python3 desenhar_beleriand.py <pasta de saída>   (gera hgt.npy, water.npy, forest.npy, snow.npy, col.npy, blr_tex.webp)"""
import numpy as np, cv2, sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/blr'
os.makedirs(OUT, exist_ok=True)
W, H = 1600, 1520          # textura: 2x o espaço 800x760 do motor
def P(pts): return np.array([[x*W, y*H] for x, y in pts], np.int32)
def noise(base, octv=5, seed=0, w=W, h=H):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1; t = 0
    for o in range(octv):
        n = r.standard_normal((int(base*2**o*h/w)+2, base*2**o+2)).astype(np.float32)
        out += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)*a; t += a; a *= .5
    return out/t
mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
U, V = mx/W, my/H
DX = noise(9, 6, 101)*22+noise(60, 3, 103)*5; DY = noise(9, 6, 102)*22+noise(60, 3, 104)*5
def warp(m, k=1.0): return cv2.remap(m, mx+DX*k, my+DY*k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def poly(pts, blur=2):
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [P(pts)], 1.0); return cv2.GaussianBlur(m, (0, 0), blur)
def line(pts, w, blur=None):
    m = np.zeros((H, W), np.float32); cv2.polylines(m, [P(pts)], False, 1.0, max(1, int(w)), cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), blur or max(1, w*0.5))
def blob(u, v, r, h=1.0, sx=1.0, sy=1.0):
    return np.exp(-(((mx-u*W)/sx)**2+((my-v*H)/sy)**2)/(2*(r*W)**2))*h
def C(r, g, b): return np.array([r, g, b], np.float32)/255
# ---------------- terra e mar ----------------
LAND = [(0.11, -0.06), (1.06, -0.06), (1.06, 1.06), (0.83, 1.06), (0.795, 1.0), (0.76, 0.98), (0.72, 0.955), (0.68, 0.932), (0.62, 0.912),
 (0.55, 0.892), (0.49, 0.878), (0.445, 0.88), (0.415, 0.872), (0.385, 0.862), (0.36, 0.848), (0.335, 0.83), (0.31, 0.808),
 (0.275, 0.785), (0.235, 0.762), (0.195, 0.742), (0.155, 0.722), (0.12, 0.70), (0.095, 0.684), (0.082, 0.664),
 (0.083, 0.64), (0.078, 0.61), (0.072, 0.575), (0.066, 0.54), (0.062, 0.50), (0.055, 0.46), (0.048, 0.42), (0.04, 0.38),
 (0.032, 0.35), (0.018, 0.33), (0.016, 0.31), (0.03, 0.292), (0.038, 0.26), (0.042, 0.23), (0.047, 0.20),
 (0.052, 0.183), (0.09, 0.178), (0.125, 0.174), (0.138, 0.171), (0.124, 0.167), (0.09, 0.164), (0.05, 0.16),
 (0.045, 0.13), (0.052, 0.10), (0.064, 0.065), (0.08, 0.035), (0.095, 0.012), (0.10, -0.06)]
land = warp(poly(LAND, 3))
land = np.maximum(land, warp(poly([(0.245, 0.885), (0.29, 0.872), (0.33, 0.888), (0.335, 0.93), (0.31, 0.965), (0.265, 0.968), (0.238, 0.935)], 3), 0.8))  # Balar
LAKES = {'Mithrim': [(0.259, 0.138), (0.272, 0.131), (0.287, 0.139), (0.291, 0.152), (0.286, 0.166), (0.274, 0.172), (0.262, 0.166), (0.257, 0.152)],
 'Ivrin': [(0.243, 0.346), (0.256, 0.344), (0.259, 0.356), (0.248, 0.362)],
 'Helevorn': [(0.866, 0.272), (0.884, 0.270), (0.889, 0.288), (0.872, 0.294)],
 'Linaewen': [(0.08, 0.25), (0.105, 0.245), (0.11, 0.265), (0.088, 0.272)],
 'Aeluin': [(0.566, 0.249), (0.574, 0.248), (0.575, 0.256), (0.567, 0.257)],
 'Aelin-uial 1': [(0.443, 0.598), (0.455, 0.596), (0.458, 0.612), (0.446, 0.614)],
 'Aelin-uial 2': [(0.452, 0.618), (0.463, 0.617), (0.466, 0.632), (0.454, 0.634)]}
lakes = np.zeros((H, W), np.float32)
for L_ in LAKES.values():
    # contorno arredondado: o polígono vira uma mancha suave, cortada no meio da borda e ondulada pelo ruído
    m = cv2.GaussianBlur(poly(L_, 1), (0, 0), 5)
    m = np.clip((m-0.5+noise(60, 3, 160)*0.12)*6+0.5, 0, 1)
    lakes = np.maximum(lakes, warp(m, 0.3))
# Tol Sirion: o rio se abre num lago estreito em volta da ilha
lakes = np.maximum(lakes, blob(0.398, 0.29, 0.010, 1.0, 1.0, 1.6) > 0.5)
lakes = np.where(blob(0.398, 0.29, 0.0042, 1.0, 1.0, 1.5) > 0.5, 0, lakes).astype(np.float32)
RIV = {
 'Sirion': ([(0.353, 0.248), (0.368, 0.262), (0.384, 0.276), (0.398, 0.29), (0.404, 0.318), (0.41, 0.355), (0.415, 0.395), (0.42, 0.435), (0.424, 0.47),
             (0.43, 0.51), (0.438, 0.55), (0.446, 0.585), (0.452, 0.605), (0.458, 0.625), (0.458, 0.648), (0.456, 0.664)], [2, 6]),
 'Sirion-sul': ([(0.455, 0.700), (0.452, 0.72), (0.442, 0.748), (0.428, 0.772), (0.418, 0.80), (0.41, 0.83), (0.405, 0.865), (0.402, 0.885)], [6, 9]),
 'Narog': ([(0.251, 0.358), (0.254, 0.40), (0.259, 0.45), (0.264, 0.50), (0.27, 0.545), (0.275, 0.585), (0.284, 0.625), (0.298, 0.665),
            (0.322, 0.71), (0.355, 0.745), (0.39, 0.765), (0.424, 0.778)], [2, 6]),
 'Ginglith': ([(0.17, 0.43), (0.205, 0.48), (0.24, 0.525), (0.268, 0.553)], [1, 2.5]),
 'Ringwil': ([(0.232, 0.385), (0.245, 0.40), (0.256, 0.412)], [1, 1.5]),
 'Teiglin': ([(0.298, 0.333), (0.315, 0.375), (0.335, 0.415), (0.362, 0.448), (0.39, 0.472), (0.41, 0.485), (0.425, 0.49)], [1.5, 4]),
 'Brithon': ([(0.175, 0.39), (0.145, 0.43), (0.115, 0.475), (0.088, 0.512), (0.067, 0.532)], [1.5, 4]),
 'Nenning': ([(0.205, 0.51), (0.17, 0.555), (0.135, 0.59), (0.105, 0.612), (0.085, 0.624)], [1.5, 4]),
 'Esgalduin': ([(0.518, 0.335), (0.522, 0.385), (0.53, 0.43), (0.54, 0.47), (0.545, 0.492), (0.535, 0.52), (0.505, 0.555), (0.475, 0.582), (0.45, 0.596)], [1.5, 4]),
 'Mindeb': ([(0.478, 0.33), (0.472, 0.37), (0.462, 0.41), (0.445, 0.445), (0.428, 0.468)], [1, 2.5]),
 'Aros': ([(0.598, 0.30), (0.622, 0.335), (0.635, 0.385), (0.642, 0.44), (0.646, 0.50), (0.64, 0.56), (0.612, 0.598), (0.565, 0.618), (0.515, 0.626), (0.468, 0.626)], [1.5, 5]),
 'Celon': ([(0.676, 0.235), (0.68, 0.30), (0.685, 0.38), (0.69, 0.45), (0.686, 0.52), (0.668, 0.572), (0.632, 0.596)], [1.5, 3.5]),
 'Gelion Menor': ([(0.718, 0.215), (0.745, 0.27), (0.772, 0.325), (0.785, 0.362)], [1.5, 3]),
 'Gelion Maior': ([(0.876, 0.212), (0.858, 0.262), (0.83, 0.31), (0.802, 0.345), (0.785, 0.365)], [1.5, 3]),
 'Gelion': ([(0.785, 0.365), (0.781, 0.42), (0.786, 0.468), (0.781, 0.53), (0.776, 0.60), (0.771, 0.67), (0.766, 0.74), (0.758, 0.81), (0.745, 0.87), (0.728, 0.93), (0.72, 0.956)], [4, 8]),
 'Ascar': ([(0.93, 0.395), (0.89, 0.418), (0.85, 0.438), (0.81, 0.455), (0.786, 0.466)], [1.5, 3]),
 'Thalos': ([(0.935, 0.475), (0.895, 0.49), (0.85, 0.505), (0.815, 0.512), (0.782, 0.52)], [1.5, 3]),
 'Legolin': ([(0.94, 0.55), (0.9, 0.565), (0.855, 0.578), (0.815, 0.585), (0.777, 0.59)], [1.5, 3]),
 'Brilthor': ([(0.942, 0.625), (0.905, 0.635), (0.86, 0.645), (0.815, 0.652), (0.772, 0.657)], [1.5, 3]),
 'Duilwen': ([(0.946, 0.70), (0.905, 0.705), (0.86, 0.712), (0.815, 0.716), (0.769, 0.72)], [1.5, 3]),
 'Adurant': ([(0.948, 0.775), (0.91, 0.78), (0.895, 0.778), (0.875, 0.772), (0.855, 0.778), (0.815, 0.787), (0.762, 0.795)], [1.5, 3]),
 'Adurant-sul': ([(0.895, 0.778), (0.875, 0.80), (0.855, 0.778)], [1.5, 1.5]),
}
rivers = np.zeros((H, W), np.float32)
_rj = np.random.default_rng(77)
for k, (pts, (w0, w1)) in RIV.items():
    # curvas: cada ponto do meio sai um pouco da linha reta (o mesmo a cada vez que roda)
    pts = [pts[0]]+[(x+_rj.uniform(-0.006, 0.006), y+_rj.uniform(-0.006, 0.006)) for x, y in pts[1:-1]]+[pts[-1]]
    dens = []
    for i in range(len(pts)-1):
        dens.append(pts[i]); a, b = pts[i], pts[i+1]
        mxp, myp = (a[0]+b[0])/2, (a[1]+b[1])/2; dx, dy = b[0]-a[0], b[1]-a[1]
        o = _rj.uniform(-0.18, 0.18); dens.append((mxp-dy*o, myp+dx*o))
    dens.append(pts[-1]); pts = dens
    n = len(pts)
    for i in range(n-1):
        w = w0+(w1-w0)*i/max(1, n-2)
        seg = np.zeros((H, W), np.float32)
        cv2.line(seg, tuple(P([pts[i]])[0]), tuple(P([pts[i+1]])[0]), 1.0, max(1, int(round(w*1.3))), cv2.LINE_AA); rivers = np.maximum(rivers, seg)
rivers = cv2.remap(cv2.GaussianBlur(rivers, (0, 0), 0.8), mx+noise(40, 4, 151)*6+DX*0.3, my+noise(40, 4, 152)*6+DY*0.3, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
L = np.clip(land, 0, 1)*(1-np.clip(lakes, 0, 1))
water_all = np.maximum(1-L, np.clip(rivers*1.4, 0, 1)*L)
landB = (L > 0.5).astype(np.float32)
# ---------------- altura ----------------
ridgeN = (1-np.abs(noise(28, 5, 105)))**2
def rng_(pts, w, h, blur=None, k=0.6): return warp(line(pts, w*W/800*2.0, blur), k)*h
MT = [
 # Ered Engrin, as Montanhas de Ferro, no alto do mapa
 ([(0.0, 0.012), (0.10, 0.02), (0.2, 0.03), (0.3, 0.022), (0.4, 0.032), (0.47, 0.03), (0.55, 0.024), (0.65, 0.02), (0.75, 0.03), (0.85, 0.024), (1.0, 0.03)], 18, 0.6),
 # Ered Wethrin: muro leste de Hithlum, depois muro sul, até o encontro com as Ered Lómin
 ([(0.31, 0.04), (0.317, 0.09), (0.325, 0.14), (0.334, 0.19), (0.343, 0.235), (0.349, 0.27), (0.338, 0.292), (0.31, 0.31), (0.27, 0.322), (0.23, 0.328), (0.19, 0.33), (0.16, 0.326)], 14, 0.8),
 # Ered Lómin, as Montanhas do Eco, a oeste de Hithlum (cortadas pelo fiorde de Drengist)
 ([(0.13, 0.03), (0.134, 0.08), (0.138, 0.13), (0.142, 0.158)], 10, 0.6), ([(0.145, 0.185), (0.15, 0.23), (0.152, 0.28), (0.155, 0.32)], 10, 0.6),
 # Montanhas de Mithrim
 ([(0.232, 0.07), (0.236, 0.12), (0.236, 0.17), (0.242, 0.215)], 6, 0.33),
 # Ered Gorgoroth: o paredão ao sul de Dorthonion
 ([(0.44, 0.318), (0.48, 0.326), (0.52, 0.33), (0.56, 0.328), (0.60, 0.318), (0.625, 0.305)], 6, 0.62),
 # Ered Luin, as Montanhas Azuis
 ([(0.93, 0.04), (0.934, 0.12), (0.93, 0.2), (0.935, 0.28), (0.938, 0.36), (0.942, 0.45), (0.946, 0.54), (0.95, 0.63), (0.952, 0.72), (0.955, 0.81), (0.96, 0.9), (0.965, 1.0)], 14, 0.72),
 # Monte Rerir e a crista que o liga às Ered Luin
 ([(0.885, 0.2), (0.905, 0.205), (0.928, 0.21)], 7, 0.55),
 # colinas de Himring até o Passo de Maglor
 ([(0.66, 0.21), (0.69, 0.205), (0.72, 0.2), (0.75, 0.198), (0.775, 0.196)], 6, 0.32),
]
mount = np.zeros((H, W), np.float32)
for pts, w, h in MT: mount = np.maximum(mount, rng_(pts, w, h))
# Echoriath: o anel de montanhas em volta da planície de Tumladen; os Crissaegrim ao sul
ang = np.arctan2((my-0.36*H), (mx-0.355*W)); rad = np.hypot(mx-0.355*W, (my-0.36*H)*1.05)/W
anel = np.exp(-((rad-0.032)/0.010)**2)*(0.50+0.08*np.sin(ang*7)+0.05*np.sin(ang*13+1))*(0.85+0.3*ridgeN)
anel = warp(anel.astype(np.float32), 0.25)
mount = np.maximum(mount, anel)
cris = np.maximum(np.maximum(blob(0.36, 0.402, 0.008, 0.58), blob(0.385, 0.395, 0.007, 0.52)), blob(0.335, 0.398, 0.007, 0.5))
tumladen = np.clip((0.024-rad)/0.006, 0, 1)
HILLS = [  # (u, v, raio, altura)
 (0.672, 0.225, 0.012, 0.62),   # Himring
 (0.355, 0.555, 0.006, 0.48),   # Amon Rûdh
 (0.392, 0.462, 0.010, 0.20),   # Amon Obel, em Brethil
 (0.735, 0.672, 0.012, 0.36),   # Amon Ereb
 (0.232, 0.52, 0.016, 0.24), (0.236, 0.56, 0.018, 0.28), (0.24, 0.60, 0.015, 0.24),   # Taur-en-Faroth
 (0.03, 0.312, 0.01, 0.85),     # Monte Taras
 (0.94, 0.415, 0.012, 1.10),    # Monte Dolmed
 (0.885, 0.205, 0.012, 0.85),   # Monte Rerir
 (0.27, 0.20, 0.06, 0.10), (0.21, 0.24, 0.04, 0.10),   # Hithlum alto e frio
 (0.555, 0.43, 0.06, 0.05), (0.85, 0.60, 0.08, 0.06), (0.30, 0.48, 0.06, 0.05), (0.10, 0.10, 0.04, 0.06),
]
hills = np.zeros((H, W), np.float32)
for u, v, r, h in HILLS: hills = np.maximum(hills, blob(u, v, r, h))
hills *= 0.8+0.4*np.clip(noise(40, 4, 108)*0.5+0.5, 0, 1)
# Dorthonion: planalto alto de pinheiros, cheio de morros, com o lago Aeluin
DOR = warp(poly([(0.415, 0.24), (0.44, 0.198), (0.52, 0.185), (0.6, 0.19), (0.64, 0.225), (0.635, 0.275), (0.6, 0.31), (0.52, 0.318), (0.45, 0.312), (0.425, 0.285)], 18), 1.2)
dorhill = DOR*(0.24+0.16*np.clip(noise(30, 4, 110)*0.5+0.5, 0, 1)+0.08*ridgeN)
# Thangorodrim: três torres de escória, a do meio a mais alta, e o monte de cinza em volta
TH = [(0.466, 0.072, 0.0085, 1.35), (0.48, 0.062, 0.010, 1.55), (0.495, 0.074, 0.0085, 1.30)]
thang = np.zeros((H, W), np.float32)
for u, v, r, h in TH:
    d = np.sqrt((mx-u*W)**2+(my-v*H)**2)/(r*W)
    thang = np.maximum(thang, np.exp(-d*1.05)*h*(0.85+0.3*ridgeN))
thang = np.maximum(thang, blob(0.48, 0.072, 0.035, 0.30))
# Andram, a Longa Muralha: o terreno ao norte fica mais alto e cai de uma vez ao longo da linha
AND = [(0.285, 0.645), (0.32, 0.655), (0.37, 0.662), (0.42, 0.664), (0.47, 0.665), (0.52, 0.667), (0.58, 0.666), (0.64, 0.666), (0.70, 0.668), (0.735, 0.672)]
norte = poly([(0.27, 0.40)]+AND+[(0.76, 0.672), (0.76, 0.40)], 2.5)
norte = warp(norte, 0.9)*np.clip((V-0.48)/0.12, 0, 1)*np.clip((U-0.27)/0.03, 0, 1)*np.clip((0.76-U)/0.03, 0, 1)
base = 0.05+0.035*noise(6, 4, 106)
hgt = landB*(base+hills+dorhill+norte*0.12+mount*(0.45+0.55*ridgeN)+cris*(0.5+0.4*ridgeN))
hgt = np.maximum(hgt, thang*landB)
hgt = hgt*(1-tumladen)+tumladen*0.26*landB
hgt = np.maximum(hgt, blob(0.355, 0.36, 0.0035, 0.33)*landB)   # Amon Gwareth, a colina de Gondolin
hgt = cv2.GaussianBlur(hgt, (0, 0), 1.0)
# vales dos rios (como na Terra-média, 12.70)
rvc = np.clip(rivers*1.4, 0, 1)*landB
leito = cv2.dilate((rvc > 0.3).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
vale = np.clip(cv2.GaussianBlur(leito, (0, 0), 4)*1.6, 0, 1)
tend = cv2.GaussianBlur(hgt, (0, 0), 30)
fundo = 0.03+np.clip(tend-0.05, 0, None)*0.3
dagua = cv2.distanceTransform((L > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
fundo = np.minimum(fundo, -0.004+dagua*0.0006)
hgt = hgt*(1-vale)+np.minimum(hgt, fundo)*vale
sea = 1-L; dist = cv2.distanceTransform((sea > 0.5).astype(np.uint8), cv2.DIST_L2, 5); depth = np.clip(dist/110, 0, 1)
hgt0 = hgt.copy()
from scipy import ndimage as _nd
wb = L <= 0.5
lab, nlab = _nd.label(wb)
borda = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))-{0}
WL = np.where(wb, -(0.006+0.094*depth), 0).astype(np.float32)
anel_k = np.ones((7, 7), np.uint8)
for k, sl in enumerate(_nd.find_objects(lab), 1):
    if k in borda or sl is None: continue
    y0, y1 = max(0, sl[0].start-6), min(H, sl[0].stop+6); x0, x1 = max(0, sl[1].start-6), min(W, sl[1].stop+6)
    cm = (lab[y0:y1, x0:x1] == k)
    an = (cv2.dilate(cm.astype(np.uint8), anel_k) > 0) & ~wb[y0:y1, x0:x1]
    nv = float(np.percentile(hgt0[y0:y1, x0:x1][an], 20))-0.004 if an.any() else -0.006
    WL[y0:y1, x0:x1][cm] = nv
dl, (iy, ix) = _nd.distance_transform_edt(~wb, return_indices=True)
wln = WL[iy, ix]; rampa = np.clip(dl/8.0, 0, 1); rampa = rampa*rampa*(3-2*rampa)
hgt = np.where(wb, WL, wln+0.003+(hgt0-wln-0.003)*rampa)
# ---------------- cores ----------------
def soft(pts, b=30): return warp(poly(pts, b), 2.0)
reg = [
 (np.ones((H, W), np.float32), C(102, 132, 74), 1.0),                                                                # Beleriand verde
 (soft([(0.0, 0.0), (1.0, 0.0), (1.0, 0.07), (0.0, 0.06)], 30), C(96, 90, 84), 0.9),                               # pé das Ered Engrin
 (soft([(0.33, 0.055), (0.70, 0.055), (0.71, 0.17), (0.64, 0.19), (0.44, 0.195), (0.39, 0.23), (0.355, 0.235), (0.345, 0.15)], 22), C(128, 116, 98), 0.92),  # Anfauglith, poeira e cinza
 (soft([(0.66, 0.06), (0.88, 0.06), (0.88, 0.17), (0.79, 0.19), (0.70, 0.19)], 22), C(150, 146, 102), 0.75),     # Lothlann
 (soft([(0.15, 0.03), (0.31, 0.03), (0.34, 0.27), (0.16, 0.32)], 24), C(94, 116, 92), 0.7),                      # Hithlum, frio e de névoa
 (soft([(0.04, 0.03), (0.13, 0.03), (0.14, 0.17), (0.05, 0.17)], 18), C(120, 124, 110), 0.65),                   # Lammoth
 (soft([(0.46, 0.335), (0.62, 0.325), (0.6, 0.37), (0.47, 0.375)], 10), C(70, 74, 64), 0.8),                     # Nan Dungortheb
 (soft([(0.79, 0.38), (0.93, 0.37), (0.94, 0.85), (0.79, 0.86)], 30), C(78, 142, 62), 0.6),                       # Ossiriand
 (soft([(0.78, 0.22), (0.93, 0.21), (0.93, 0.37), (0.79, 0.37)], 25), C(110, 128, 76), 0.5),                      # Thargelion
 (soft([(0.27, 0.40), (0.37, 0.42), (0.38, 0.58), (0.28, 0.58)], 25), C(124, 138, 80), 0.55),                     # Talath Dirnen
 (soft([(0.05, 0.40), (0.20, 0.42), (0.20, 0.68), (0.08, 0.68)], 25), C(118, 140, 82), 0.5),                      # Falas
 (soft([(0.27, 0.68), (0.78, 0.69), (0.78, 1.0), (0.27, 1.0)], 40), C(96, 136, 66), 0.45),                        # sul da Andram
 (soft([(0.43, 0.34), (0.48, 0.34), (0.47, 0.41), (0.43, 0.41)], 10), C(128, 132, 84), 0.55),                     # Dimbar
]
col = np.zeros((H, W, 3), np.float32)
for m, c, s in reg:
    m = np.clip(m, 0, 1)[..., None]*s; col = col*(1-m)+c[None, None]*m
vn = noise(50, 5, 109)[..., None]; col *= 1+vn*0.10
# Anfauglith: manchas de cinza e dunas de poeira
anf = soft([(0.33, 0.055), (0.70, 0.055), (0.71, 0.17), (0.64, 0.19), (0.44, 0.195), (0.39, 0.23), (0.355, 0.235), (0.345, 0.15)], 22)
du = (np.sin(mx/11+noise(20, 3, 122)*7)*0.5+0.5)*anf; col *= (1-du[..., None]*0.08)
FOR = {  # nome: (polígono, cor, densidade)
 'Dorthonion': ([(0.425, 0.25), (0.445, 0.205), (0.52, 0.192), (0.6, 0.198), (0.633, 0.228), (0.628, 0.27), (0.6, 0.302), (0.52, 0.31), (0.452, 0.305)], C(34, 64, 42), 1.0),
 'Neldoreth': ([(0.468, 0.385), (0.505, 0.37), (0.54, 0.375), (0.555, 0.41), (0.556, 0.46), (0.538, 0.488), (0.505, 0.49), (0.48, 0.47), (0.465, 0.43)], C(54, 92, 44), 1.0),
 'Region': ([(0.552, 0.462), (0.6, 0.445), (0.632, 0.47), (0.636, 0.53), (0.625, 0.575), (0.585, 0.598), (0.54, 0.585), (0.515, 0.56), (0.545, 0.515)], C(42, 82, 40), 1.0),
 'Brethil': ([(0.37, 0.432), (0.398, 0.42), (0.418, 0.44), (0.426, 0.47), (0.418, 0.505), (0.392, 0.512), (0.372, 0.49), (0.362, 0.458)], C(70, 104, 52), 1.0),
 'Nan Elmoth': ([(0.652, 0.475), (0.676, 0.462), (0.684, 0.505), (0.676, 0.552), (0.66, 0.565), (0.65, 0.53)], C(22, 40, 32), 1.0),
 'Taur-im-Duinath': ([(0.48, 0.705), (0.6, 0.70), (0.74, 0.705), (0.75, 0.8), (0.735, 0.865), (0.64, 0.885), (0.54, 0.87), (0.48, 0.82), (0.47, 0.76)], C(44, 84, 40), 0.95),
 'Nan-tathren': ([(0.395, 0.752), (0.435, 0.75), (0.445, 0.79), (0.425, 0.81), (0.395, 0.795)], C(98, 146, 72), 0.6),
 'Núath': ([(0.165, 0.37), (0.235, 0.375), (0.238, 0.42), (0.17, 0.425)], C(56, 92, 48), 0.8),
 'Taur-en-Faroth': ([(0.215, 0.5), (0.25, 0.5), (0.258, 0.6), (0.24, 0.625), (0.218, 0.6)], C(48, 86, 44), 0.85),
 'Ossiriand': ([(0.8, 0.42), (0.925, 0.4), (0.935, 0.84), (0.8, 0.85)], C(62, 116, 50), 0.55),
 'Arvernien': ([(0.31, 0.78), (0.37, 0.80), (0.38, 0.84), (0.33, 0.825)], C(70, 108, 54), 0.5),
}
fm = np.zeros((H, W), np.float32); fcol = np.zeros((H, W, 3), np.float32); fw = np.zeros((H, W), np.float32)
for k, (pp, c, d) in FOR.items():
    m = warp(poly(pp, 4), 0.9)*d
    fm = np.maximum(fm, m); fcol += m[..., None]*c[None, None]; fw += m
fcol = fcol/np.maximum(fw, 1e-4)[..., None]
fm = np.clip(fm*(0.75+0.5*np.clip(noise(70, 3, 112)*0.5+0.5, 0, 1)), 0, 1)*landB*(1-np.clip(mount*1.2, 0, 1))
fcol = fcol*(1+noise(150, 2, 113)[..., None]*0.25)
col = col*(1-fm[..., None]*0.85)+fcol*fm[..., None]*0.85
# rocha, a escória das Thangorodrim, as Montanhas de Ferro escuras, neve
m = np.clip((hgt-0.30)/0.35, 0, 1)[..., None]; col = col*(1-m)+C(116, 110, 102)[None, None]*m
ferro = np.clip((0.09-V)/0.05, 0, 1)*np.clip((hgt-0.15)/0.3, 0, 1); col = col*(1-ferro[..., None]*0.75)+C(54, 50, 50)[None, None]*ferro[..., None]*0.75
esc = np.clip(blob(0.48, 0.07, 0.05, 1.6), 0, 1)*landB; col = col*(1-esc[..., None]*0.85)+C(40, 34, 33)[None, None]*esc[..., None]*0.85
lava = np.clip(blob(0.48, 0.096, 0.006, 1.0)*np.clip(noise(90, 3, 121)+0.6, 0, 1)*1.4, 0, 1)
col = col*(1-lava[..., None]*0.7)+C(200, 70, 24)[None, None]*lava[..., None]*0.7
snow = np.clip((hgt-0.66)/0.2, 0, 1)*(1-np.clip(blob(0.48, 0.07, 0.07, 2.0), 0, 1))*(1-np.clip((0.06-V)/0.03, 0, 1)*0.7)
col = col*(1-snow[..., None])+C(236, 238, 244)[None, None]*snow[..., None]
# Amon Rûdh: o alto da colina vermelho de seregon
ru = np.clip(blob(0.355, 0.555, 0.004, 1.4), 0, 1); col = col*(1-ru[..., None]*0.6)+C(150, 58, 40)[None, None]*ru[..., None]*0.6
# sombreamento
gy, gx = np.gradient(hgt*140); n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
lv = np.array([-0.62, -0.55, 0.56]); lv /= np.linalg.norm(lv); shd = np.clip(n@lv, 0, 1)
base_l = float(np.array([0, 0, 1])@lv)
col_l = col*(0.78+0.45*(shd-base_l))[..., None]
# água; no noroeste, o gelo do Helcaraxë
shallow = C(70, 128, 140); deep = C(18, 52, 92)
seac = shallow[None, None]*(1-depth[..., None])+deep[None, None]*depth[..., None]
seac = seac+noise(120, 2, 130)[..., None]*0.03
gelo = np.clip(1-np.hypot(U/0.16, V/0.17), 0, 1)**0.6*np.clip(noise(30, 4, 131)*0.6+0.9, 0, 1)
gelo = np.clip(gelo*1.6, 0, 1)[..., None]*(1-landB[..., None])
seac = seac*(1-gelo*0.85)+C(226, 236, 244)[None, None]*gelo*0.85
img = np.where(L[..., None] > 0.5, col_l, seac)
lk = np.clip(lakes, 0, 1)[..., None]; img = img*(1-lk)+C(45, 95, 125)[None, None]*lk
rv = np.clip(rivers*1.6, 0, 1)[..., None]*landB[..., None]; img = img*(1-rv)+C(60, 115, 140)[None, None]*rv
coast = cv2.morphologyEx((L > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
beach = np.clip(1-cv2.distanceTransform((L > 0.5).astype(np.uint8), cv2.DIST_L2, 5)/6, 0, 1)*landB*(1-np.clip(mount, 0, 1))
img = img*(1-beach[..., None]*0.35)+C(200, 186, 140)[None, None]*beach[..., None]*0.35
img = img*(1-coast[..., None]*0.4)
img = np.clip(img+noise(300, 2, 140)[..., None]*0.02, 0, 1)
out = (img*255).astype(np.uint8)
cv2.imwrite(os.path.join(OUT, 'blr_tex.webp'), cv2.cvtColor(out, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 86])
cv2.imwrite(os.path.join(OUT, 'blr_prev.png'), cv2.cvtColor(cv2.resize(out, (800, 760), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR))
np.save(os.path.join(OUT, 'hgt.npy'), hgt.astype(np.float32)); np.save(os.path.join(OUT, 'water.npy'), np.clip(water_all, 0, 1).astype(np.float32))
np.save(os.path.join(OUT, 'forest.npy'), fm.astype(np.float32)); np.save(os.path.join(OUT, 'snow.npy'), snow.astype(np.float32))
np.save(os.path.join(OUT, 'col.npy'), cv2.resize(col, (800, 760)).astype(np.float32))
print('textura', os.path.getsize(os.path.join(OUT, 'blr_tex.webp')))
