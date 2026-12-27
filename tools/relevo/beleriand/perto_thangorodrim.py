"""As Thangorodrim de perto, em Beleriand: as três torres de escória sobre Angband, os montes de cinza e os portões.
Parte do relevo de Beleriand (saídas do desenhar_beleriand.py) e grava o relevo e a textura do lugar em imagens/relevo/,
com a impressão digital no nome, mais um JSON com as construções e as árvores.
Uso: python3 perto_gondolin.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import numpy as np, cv2, json, os, sys, hashlib, math
SRC, DST = sys.argv[1], sys.argv[2]
HS, EX = 46.0, 1.35
X0, Y0, X1, Y1 = 350, 24, 418, 92
CX, CY = 0.48*800, 0.072*760          # centro das três torres (o mesmo do desenho de Beleriand)
TH3 = [(0.466*800, 0.072*760, 1.35), (0.48*800, 0.062*760, 1.55), (0.495*800, 0.074*760, 1.30)]
GATE = (0.48*800, 0.098*760)
GR = 3.5
GW, GH = int((X1-X0)*GR)+1, int((Y1-Y0)*GR)+1
PX = 20                                 # pontos de textura por unidade
TW, TH = (X1-X0)*PX, (Y1-Y0)*PX
hgt = np.load(os.path.join(SRC, 'hgt.npy'))   # 2 pontos por unidade
def amostra(a, xs, ys, sc=2.0):
    return cv2.remap(a, (xs*sc).astype(np.float32), (ys*sc).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def ruido(w, h, base, octv, seed):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1; t = 0
    for o in range(octv):
        n = r.standard_normal((int(base*2**o*h/w)+2, base*2**o+2)).astype(np.float32)
        out += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)*a; t += a; a *= .5
    return out/t
_hm = cv2.cvtColor(cv2.imread(os.path.join(SRC, 'blr_hm.png')), cv2.COLOR_BGR2RGB).astype(np.float32)
HB = (_hm[..., 0]*256+_hm[..., 1])/65535*1.25-0.05
def motor_base(xs, ys):
    fx = np.clip(xs/800*(HB.shape[1]-1), 0, HB.shape[1]-1.001); fy = np.clip(ys/760*(HB.shape[0]-1), 0, HB.shape[0]-1.001)
    return cv2.remap(HB.astype(np.float32), fx.astype(np.float32), fy.astype(np.float32), cv2.INTER_LINEAR)
def campo(w, h):
    xs = X0+np.arange(w, dtype=np.float32)*(X1-X0)/(w-1); ys = Y0+np.arange(h, dtype=np.float32)*(Y1-Y0)/(h-1)
    return np.meshgrid(xs, ys)
def relevo(w, h, seed=1):
    xs, ys = campo(w, h)
    base = amostra(hgt, xs, ys)
    # torres de escória mais finas e com cristas, sobre um monte largo de cinza; o resto como no desenho de fora
    rid = (1-np.abs(ruido(w, h, 16, 4, seed)))**2
    tor = np.zeros_like(base)
    for tx, ty, hh_ in TH3:
        d = np.hypot(xs-tx, ys-ty)
        tor = np.maximum(tor, np.exp(-d/5.2)*hh_*(0.82+0.3*rid))
    monte = np.exp(-((xs-CX)**2+(ys-CY-4)**2)/(2*16.0**2))*0.30
    hh = np.maximum(base*np.clip(1-np.exp(-np.hypot(xs-CX, ys-CY)/14.0)*1.2, 0.35, 1), np.maximum(tor, monte+0.08*rid*np.exp(-np.hypot(xs-CX, ys-CY)/20.0)))
    # emenda: perto da borda, o relevo desce até a altura que o motor usa no mapa de fora (400x380 pontos)
    hb = motor_base(xs, ys)
    bw = np.clip((np.minimum.reduce([xs-X0, X1-xs, ys-Y0, Y1-ys])-0.3)/6.0, 0, 1); bw = bw*bw*(3-2*bw)
    hh = hb*(1-bw)+hh*bw
    return hh.astype(np.float32), xs, ys, np.hypot(xs-CX, ys-CY)
hd, _, _, _ = relevo(GW, GH)
enc = np.clip((np.maximum(hd, -0.04)+0.05)/1.25, 0, 1)*65535
hm = np.dstack([(enc//256).astype(np.uint8), (enc % 256).astype(np.uint8), np.zeros(hd.shape, np.uint8)])
# textura
ht, xs, ys, r = relevo(TW, TH)
def C(a, b, c): return np.array([a, b, c], np.float32)/255
gy, gx = np.gradient(cv2.GaussianBlur(ht, (0, 0), 2)*HS*EX, 1/PX, 1/PX)
inc = np.clip(np.hypot(gx, gy)/1.6, 0, 1)
n1 = ruido(TW, TH, 30, 4, 7)[..., None]; n2 = ruido(TW, TH, 120, 3, 8)[..., None]
cinza = C(96, 90, 84)*(1+n1*0.10+n2*0.08)
escoria = C(40, 34, 33)*(1+n2*0.12)
col = cinza*np.ones((TH, TW, 1), np.float32)
esc = np.clip((ht-0.18)/0.25, 0, 1)*0.7+inc*0.5+np.exp(-r/18.0)*0.6
col = col*(1-np.clip(esc, 0, 1)[..., None])+escoria*np.clip(esc, 0, 1)[..., None]
# fendas de fogo perto dos portões e na base das torres
fogo = np.clip(np.exp(-np.hypot(xs-GATE[0], ys-GATE[1])/4.0)*1.6*np.clip(ruido(TW, TH, 60, 3, 9)+0.5, 0, 1), 0, 1)
fendas = np.clip((1-np.abs(ruido(TW, TH, 14, 3, 10)))**60*1.5, 0, 1)*np.exp(-r/14.0)*np.clip((0.45-ht)/0.2, 0, 1)
lava = np.clip(fogo+fendas*0.8, 0, 1)
col = col*(1-lava[..., None]*0.8)+C(214, 78, 22)*lava[..., None]*0.8
# luz (como nos lugares da Terra-média)
hf = cv2.GaussianBlur(ht, (0, 0), 3)*HS*1.05
gy_, gx_ = np.gradient(hf, 1/PX, 1/PX)
Lv = np.array([-0.62, -0.55, 0.56]); Lv /= np.linalg.norm(Lv)
nn = np.dstack([-gx_, -gy_, np.ones_like(hf)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
lam = np.clip(nn@Lv, 0, 1); flatL = float(Lv[2])
Lt = (0.62+0.55*(lam-flatL)+0.42*flatL)*np.clip(1-(cv2.GaussianBlur(hf, (0, 0), 30)-hf)*0.04, 0.65, 1)
cool = np.array([0.55, 0.62, 0.82]); warm = np.array([1.10, 1.02, 0.88]); mw = np.clip(Lt, 0, 1.2)[..., None]/1.2
out = np.clip(col*(cool*(1-mw)+warm*mw)*Lt[..., None], 0, 1)
out = np.clip(out*(1-lava[..., None]*0.5)+C(240, 110, 30)*lava[..., None]*0.5, 0, 1)   # o fogo não fica na sombra
# emenda com o mapa de fora nas últimas 8 unidades
tex = cv2.cvtColor(cv2.imread(os.path.join(SRC, 'blr_tex.webp')), cv2.COLOR_BGR2RGB).astype(np.float32)/255
bt = cv2.resize(tex[Y0*2:Y1*2, X0*2:X1*2], (TW, TH), interpolation=cv2.INTER_CUBIC)
# o mapa de fora é desenhado com a luz por cima (como no motor): a emenda usa a mesma conta, senão a borda aparece como um quadrado
lm = cv2.cvtColor(cv2.imread(os.path.join(SRC, 'blr_lm.png')), cv2.COLOR_BGR2RGB).astype(np.float32)/255
bl = cv2.resize(lm[Y0:Y1, X0:X1], (TW, TH), interpolation=cv2.INTER_CUBIC); Lb = bl[..., 0]*1.3; mb = np.clip(Lb, 0, 1.2)[..., None]/1.2
bt = bt*(cool*(1-mb)+warm*mb)*Lb[..., None]
bw = np.clip((np.minimum.reduce([xs-X0, X1-xs, ys-Y0, Y1-ys])-0.5)/16.0, 0, 1)[..., None]**1.5   # emenda larga: a cinza de perto some aos poucos no desenho de fora
out = out*bw+bt*(1-bw)
os.makedirs(DST, exist_ok=True)
def grava(nome, ext, dados):
    dig = hashlib.sha256(dados).hexdigest()[:10]; fn = 'beleriand-thangorodrim-%s-%s.%s' % (nome, dig, ext)
    open(os.path.join(DST, fn), 'wb').write(dados); return fn
ok, b1 = cv2.imencode('.png', cv2.cvtColor(hm, cv2.COLOR_RGB2BGR)); f_h = grava('relevo', 'png', b1.tobytes())
ok, b2 = cv2.imencode('.webp', cv2.cvtColor((out*255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 88]); f_t = grava('textura', 'webp', b2.tobytes())
# construções (alturas absolutas, como g(x,y) no motor)
def gz(x, y):
    fx = (x-X0)*GR; fy = (y-Y0)*GR; i = int(min(GW-2, max(0, fx))); j = int(min(GH-2, max(0, fy))); u = fx-i; v = fy-j
    return float(((hd[j, i]*(1-u)+hd[j, i+1]*u)*(1-v)+(hd[j+1, i]*(1-u)+hd[j+1, i+1]*u)*v)*HS*EX)
DK, FI = '#1e1a1a', [1.0, 0.45, 0.08, 1]
MOD = []; TOPS = []
gx_, gy_ = GATE; z = gz(gx_, gy_)
# os portões de Angband: muralha escura, duas torres e a boca de fogo
# muralha de topo reto, com ameias, encostada no paredão (antes tinha telhado e parecia uma casa; 12.180)
MOD.append(['boxA', round(gx_, 2), round(gy_-0.8, 2), 3.2, 1.0, z-0.5, z+4.2, 0.0, DK, None])
for k in range(9):
    MOD.append(['boxA', round(gx_-3.0+k*0.75, 2), round(gy_-0.25, 2), 0.18, 0.18, z+4.2, z+4.6, 0.0, DK, None])
for sx in (-1, 1): MOD.append(['cylA', round(gx_+sx*3.6, 2), round(gy_-0.6, 2), z-0.5, z+5.6, 0.95, 0.75, 6, DK]); MOD.append(['cylA', round(gx_+sx*3.6, 2), round(gy_-0.6, 2), z+5.6, z+7.2, 0.85, 0.0, 6, DK])
MOD.append(['boxA', round(gx_, 2), round(gy_+0.18, 2), 1.7, 0.06, z-0.2, z+3.1, 0.0, '#0c0a0a', None])
MOD.append(['boxA', round(gx_, 2), round(gy_+0.24, 2), 1.3, 0.05, z-0.2, z+2.7, 0.0, FI])
TOPS.append([round(CX, 2), round(CY, 2), 4.0, 9.0])
TREES = []
def _c(o):
    if isinstance(o, (list, tuple, np.ndarray)): return [_c(v) for v in o]
    if isinstance(o, (np.floating, float)): return round(float(o), 3)
    if isinstance(o, np.integer): return int(o)
    return o
d = {'nome': 'Thangorodrim', 'rect': [X0, Y0, X1, Y1], 'hm': f_h, 'tex': f_t, 'models': _c(MOD), 'trees': _c(TREES), 'tops': _c(TOPS)}
json.dump(d, open(os.path.join(SRC, 'perto_thangorodrim.json'), 'w'), separators=(',', ':'))
cv2.imwrite(os.path.join(SRC, 'thangorodrim_prev.jpg'), cv2.cvtColor((cv2.resize(out, (680, 680))*255).astype(np.uint8), cv2.COLOR_RGB2BGR))
print(f_h, len(b1), f_t, len(b2), 'modelos', len(MOD), 'árvores', len(TREES), 'grade', GW, GH, GW*GH)
