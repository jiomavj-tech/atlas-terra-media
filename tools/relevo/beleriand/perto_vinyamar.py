"""Vinyamar de perto, em Beleriand: os salões de Turgon em Nevrast, num terraço ao pé do monte Taras, virados para o mar,
onde Tuor achou as armas deixadas para ele e Ulmo veio do mar. Desenho do Atlas.
Parte do relevo de Beleriand (saídas do desenhar_beleriand.py) e grava o relevo e a textura do lugar em imagens/relevo/,
com a impressão digital no nome, mais um JSON com as construções e as árvores.
Uso: python3 perto_vinyamar.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import numpy as np, cv2, json, os, sys, hashlib, math
SRC, DST = sys.argv[1], sys.argv[2]
HS, EX = 46.0, 1.35
X0, Y0, X1, Y1 = 10, 206, 56, 256
IX, IY = 37.0, 227.0      # o terraço dos salões
IR = 3.4
WAT = np.load(os.path.join(SRC, 'water.npy'))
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
    d = np.hypot(xs-IX, (ys-IY)*1.05)
    # o monte Taras mais baixo e largo de perto (de longe ele afina como uma agulha)
    alto = cv2.GaussianBlur(base, (0, 0), 1.5*w/(X1-X0))
    base = np.where(alto > 0.22, 0.22+(alto-0.22)*0.32, base*(1-np.clip((alto-0.16)/0.06, 0, 1))+alto*np.clip((alto-0.16)/0.06, 0, 1))
    base = base+(1-np.abs(ruido(w, h, 18, 4, seed+2)))**2*np.clip((base-0.15)/0.2, 0, 1)*0.02
    # o terraço: chão plano na encosta, com um degrau de pedra na frente (oeste)
    H0 = float(amostra(hgt, np.array([[IX]], np.float32), np.array([[IY]], np.float32))[0, 0])
    plano = np.clip((IR-d)/1.0, 0, 1); plano = plano*plano*(3-2*plano)
    hh = base*(1-plano)+H0*plano
    hb = motor_base(xs, ys)
    bw = np.clip((np.minimum.reduce([xs-X0, X1-xs, ys-Y0, Y1-ys])-0.3)/6.0, 0, 1); bw = bw*bw*(3-2*bw)
    hh = hb*(1-bw)+hh*bw
    return hh.astype(np.float32), xs, ys, d
hd, _, _, _ = relevo(GW, GH)
enc = np.clip((np.maximum(hd, -0.04)+0.05)/1.25, 0, 1)*65535
hm = np.dstack([(enc//256).astype(np.uint8), (enc % 256).astype(np.uint8), np.zeros(hd.shape, np.uint8)])
# textura
ht, xs, ys, r = relevo(TW, TH)
def C(a, b, c): return np.array([a, b, c], np.float32)/255
gy, gx = np.gradient(cv2.GaussianBlur(ht, (0, 0), 2)*HS*EX, 1/PX, 1/PX)
inc = np.clip(np.hypot(gx, gy)/1.6, 0, 1)
n1 = ruido(TW, TH, 30, 4, 7)[..., None]; n2 = ruido(TW, TH, 120, 3, 8)[..., None]
tex0 = cv2.cvtColor(cv2.imread(os.path.join(SRC, 'blr_tex.webp')), cv2.COLOR_BGR2RGB).astype(np.float32)/255
cor = np.load(os.path.join(SRC, 'col.npy'))   # cores sem a luz, 1 ponto por unidade
col = cv2.resize(cor[Y0:Y1, X0:X1], (TW, TH), interpolation=cv2.INTER_CUBIC)*(1+n1*0.10+n2*0.06)
rocha = C(124, 118, 108)*(1+n2*0.10)
pedra = np.clip(inc*1.3-0.25, 0, 1)
col = col*(1-pedra[..., None])+rocha*pedra[..., None]
agua = cv2.resize(WAT[Y0*2:Y1*2, X0*2:X1*2], (TW, TH), interpolation=cv2.INTER_CUBIC)
agua = cv2.GaussianBlur(np.clip((agua-0.45)/0.1, 0, 1), (0, 0), 1.5)
col = col*(1-agua[..., None])+C(60, 112, 138)*agua[..., None]
patio = np.clip((IR*0.95-r)/0.3, 0, 1)
col = col*(1-patio[..., None]*0.85)+C(184, 178, 164)*(1+n2*0.05)*patio[..., None]*0.85
cam = np.clip(1-np.abs(ys-IY-(xs-IX)*0.15-np.sin(xs*0.9)*0.5)/0.35, 0, 1)*(xs < IX-IR+0.6)*(xs > 20.8)*(1-agua)
col = col*(1-cam[..., None]*0.55)+C(196, 186, 160)*cam[..., None]*0.55
# luz (como nos lugares da Terra-média)
hf = cv2.GaussianBlur(ht, (0, 0), 3)*HS*1.05
gy_, gx_ = np.gradient(hf, 1/PX, 1/PX)
Lv = np.array([-0.62, -0.55, 0.56]); Lv /= np.linalg.norm(Lv)
nn = np.dstack([-gx_, -gy_, np.ones_like(hf)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
lam = np.clip(nn@Lv, 0, 1); flatL = float(Lv[2])
Lt = (0.62+0.55*(lam-flatL)+0.42*flatL)*np.clip(1-(cv2.GaussianBlur(hf, (0, 0), 30)-hf)*0.04, 0.65, 1)
cool = np.array([0.55, 0.62, 0.82]); warm = np.array([1.10, 1.02, 0.88]); mw = np.clip(Lt, 0, 1.2)[..., None]/1.2
out = np.clip(col*(cool*(1-mw)+warm*mw)*Lt[..., None], 0, 1)
# emenda com o mapa de fora nas últimas 8 unidades
tex = cv2.cvtColor(cv2.imread(os.path.join(SRC, 'blr_tex.webp')), cv2.COLOR_BGR2RGB).astype(np.float32)/255
bt = cv2.resize(tex[Y0*2:Y1*2, X0*2:X1*2], (TW, TH), interpolation=cv2.INTER_CUBIC)
# o mapa de fora é desenhado com a luz por cima (como no motor): a emenda usa a mesma conta, senão a borda aparece como um quadrado
lm = cv2.cvtColor(cv2.imread(os.path.join(SRC, 'blr_lm.png')), cv2.COLOR_BGR2RGB).astype(np.float32)/255
bl = cv2.resize(lm[Y0:Y1, X0:X1], (TW, TH), interpolation=cv2.INTER_CUBIC); Lb = bl[..., 0]*1.3; mb = np.clip(Lb, 0, 1.2)[..., None]/1.2
bt = bt*(cool*(1-mb)+warm*mb)*Lb[..., None]
# o tom geral acompanha o mapa de fora (senão o retângulo aparece mais claro ou mais escuro): razão das cores médias, longe da água e da pedra
_wm = ((1-np.clip(agua, 0, 1))*(1-np.clip(pedra, 0, 1)))[..., None]+1e-3
_sg = 6*PX
_ra = cv2.GaussianBlur((bt*_wm).astype(np.float32), (0, 0), _sg)/cv2.GaussianBlur((out*_wm).astype(np.float32), (0, 0), _sg)
out = np.clip(out*np.clip(_ra, 0.7, 1.35), 0, 1)
bw = np.clip((np.minimum.reduce([xs-X0, X1-xs, ys-Y0, Y1-ys])-0.5)/8.0, 0, 1)[..., None]**1.5
out = out*bw+bt*(1-bw)
os.makedirs(DST, exist_ok=True)
def grava(nome, ext, dados):
    dig = hashlib.sha256(dados).hexdigest()[:10]; fn = 'beleriand-vinyamar-%s-%s.%s' % (nome, dig, ext)
    open(os.path.join(DST, fn), 'wb').write(dados); return fn
ok, b1 = cv2.imencode('.png', cv2.cvtColor(hm, cv2.COLOR_RGB2BGR)); f_h = grava('relevo', 'png', b1.tobytes())
ok, b2 = cv2.imencode('.webp', cv2.cvtColor((out*255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 88]); f_t = grava('textura', 'webp', b2.tobytes())
# construções (alturas absolutas, como g(x,y) no motor)
def gz(x, y):
    fx = (x-X0)*GR; fy = (y-Y0)*GR; i = int(min(GW-2, max(0, fx))); j = int(min(GH-2, max(0, fy))); u = fx-i; v = fy-j
    return float(((hd[j, i]*(1-u)+hd[j, i+1]*u)*(1-v)+(hd[j+1, i]*(1-u)+hd[j+1, i+1]*u)*v)*HS*EX)
ST, ST2, TE = '#d8d3c6', '#b3ad9f', '#4f5d6b'
MOD = []; TOPS = []
z = gz(IX, IY)
# o salão grande, comprido, com o telhado alto e a frente para o mar (oeste)
MOD.append(['boxA', round(IX+0.5, 2), round(IY, 2), 1.5, 0.95, z-0.2, z+1.5, 0.0, ST, TE])
MOD.append(['boxA', round(IX+0.5, 2), round(IY, 2), 1.35, 0.6, z+1.5, z+2.3, 0.0, TE, TE])
# a colunata da frente
for k in range(6):
    y = IY-1.05+k*0.42
    MOD.append(['cylA', round(IX-1.25, 2), round(y, 2), z-0.1, z+1.45, 0.09, 0.08, 8, ST])
MOD.append(['boxA', round(IX-1.25, 2), round(IY, 2), 0.18, 1.25, z+1.45, z+1.62, 0.0, ST2, ST2])
# alas menores dos lados
for sy in (-1, 1):
    MOD.append(['boxA', round(IX+0.9, 2), round(IY+sy*1.75, 2), 0.8, 0.55, z-0.2, z+1.0, 0.0, ST2, TE])
# o muro baixo do terraço e a escada para o caminho
anel = [[round(IX+np.cos(a)*IR*0.92, 2), round(IY+np.sin(a)*IR*0.92/1.05, 2)] for a in np.linspace(0.5, 2*np.pi-0.5, 20)]
MOD.append(['wall', anel, 0.3, ST2, 0.12])
for k in range(3):
    MOD.append(['boxA', round(IX-IR*0.92-0.25-k*0.35, 2), round(IY-0.08-k*0.05, 2), 0.18, 0.5, z-0.3-k*0.25, z-0.05-k*0.25, 0.0, ST2, ST2])
TOPS.append([round(IX, 2), round(IY, 2), 2.6, 2.8])
TREES = []
def _c(o):
    if isinstance(o, (list, tuple, np.ndarray)): return [_c(v) for v in o]
    if isinstance(o, (np.floating, float)): return round(float(o), 3)
    if isinstance(o, np.integer): return int(o)
    return o
d = {'nome': 'Vinyamar', 'rect': [X0, Y0, X1, Y1], 'hm': f_h, 'tex': f_t, 'models': _c(MOD), 'trees': [], 'tops': _c(TOPS), 'c': [round(IX, 2), round(IY, 2)], 'seed': 71}
json.dump(d, open(os.path.join(SRC, 'perto_vinyamar.json'), 'w'), separators=(',', ':'))
cv2.imwrite(os.path.join(SRC, 'vinyamar_prev.jpg'), cv2.cvtColor((cv2.resize(out, (600, 600))*255).astype(np.uint8), cv2.COLOR_RGB2BGR))
print(f_h, len(b1), f_t, len(b2), 'modelos', len(MOD), 'árvores', len(TREES), 'grade', GW, GH, GW*GH)
