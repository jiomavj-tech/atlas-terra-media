"""Menegroth de perto, em Beleriand: as Mil Cavernas de Thingol, numa colina na margem do Esgalduin, com a ponte de pedra e as faias de Doriath.
Parte do relevo de Beleriand (saídas do desenhar_beleriand.py) e grava o relevo e a textura do lugar em imagens/relevo/,
com a impressão digital no nome, mais um JSON com as construções e as árvores.
Uso: python3 perto_gondolin.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import numpy as np, cv2, json, os, sys, hashlib, math
SRC, DST = sys.argv[1], sys.argv[2]
HS, EX = 46.0, 1.35
X0, Y0, X1, Y1 = 412, 350, 460, 398
CX, CY = 0.545*800, 0.492*760
WAT = np.load(os.path.join(SRC, 'water.npy'))
# o leito do Narog em cada linha: onde a água é mais forte, perto do x esperado
def rio_x(y):
    row = WAT[int(round(y*2))]; xs_ = np.arange(row.size)/2.0; w = row*np.exp(-((xs_-CX)/9.0)**2)
    return float((xs_*w**4).sum()/max(1e-6, (w**4).sum()))
RX = {int(y): rio_x(y) for y in range(Y0-2, Y1+3)}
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
    # a colina das cavernas na margem leste do Esgalduin, com a frente íngreme virada para o rio
    rx = np.interp(ys, list(RX.keys()), list(RX.values()))
    dx = xs-rx
    hx, hy = RX[int(round(CY))]+6.0, CY
    d = np.hypot((xs-hx)/1.2, ys-hy)
    col_ = np.clip((6.5-d)/3.0, 0, 1); col_ = col_*col_*(3-2*col_)
    # frente quase em pé, como um paredão onde as portas foram abertas (12.177)
    frente = np.clip((dx-2.95)/0.45, 0, 1); frente = frente*frente*(3-2*frente)
    rid = (1-np.abs(ruido(w, h, 12, 4, seed)))**2
    hh = base+col_*frente*(0.095+0.012*rid)
    tz = np.exp(-(((xs-(RX[int(round(CY))]+2.4))/1.2)**2+((ys-CY)/1.8)**2))
    hh = hh*(1-tz)+(base+0.008)*tz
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
tex0 = cv2.cvtColor(cv2.imread(os.path.join(SRC, 'blr_tex.webp')), cv2.COLOR_BGR2RGB).astype(np.float32)/255
cor = np.load(os.path.join(SRC, 'col.npy'))   # cores sem a luz, 1 ponto por unidade
col = cv2.resize(cor[Y0:Y1, X0:X1], (TW, TH), interpolation=cv2.INTER_CUBIC)*(1+n1*0.10+n2*0.06)
rocha = C(124, 118, 108)*(1+n2*0.10)
pedra = np.clip(inc*1.3-0.25, 0, 1)
col = col*(1-pedra[..., None])+rocha*pedra[..., None]
agua = cv2.resize(WAT[Y0*2:Y1*2, X0*2:X1*2], (TW, TH), interpolation=cv2.INTER_CUBIC)
agua = cv2.GaussianBlur(np.clip((agua-0.45)/0.1, 0, 1), (0, 0), 1.5)
col = col*(1-agua[..., None])+C(60, 112, 138)*agua[..., None]
rxx = np.interp(ys, list(RX.keys()), list(RX.values()))
ter = np.exp(-(((xs-(RX[int(round(CY))]+2.4))/1.2)**2+((ys-CY)/1.8)**2))
col = col*(1-ter[..., None]*0.7)+C(170, 162, 146)*ter[..., None]*0.7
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
bw = np.clip((np.minimum.reduce([xs-X0, X1-xs, ys-Y0, Y1-ys])-0.5)/8.0, 0, 1)[..., None]**1.5
out = out*bw+bt*(1-bw)
os.makedirs(DST, exist_ok=True)
def grava(nome, ext, dados):
    dig = hashlib.sha256(dados).hexdigest()[:10]; fn = 'beleriand-menegroth-%s-%s.%s' % (nome, dig, ext)
    open(os.path.join(DST, fn), 'wb').write(dados); return fn
ok, b1 = cv2.imencode('.png', cv2.cvtColor(hm, cv2.COLOR_RGB2BGR)); f_h = grava('relevo', 'png', b1.tobytes())
ok, b2 = cv2.imencode('.webp', cv2.cvtColor((out*255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 88]); f_t = grava('textura', 'webp', b2.tobytes())
# construções (alturas absolutas, como g(x,y) no motor)
def gz(x, y):
    fx = (x-X0)*GR; fy = (y-Y0)*GR; i = int(min(GW-2, max(0, fx))); j = int(min(GH-2, max(0, fy))); u = fx-i; v = fy-j
    return float(((hd[j, i]*(1-u)+hd[j, i+1]*u)*(1-v)+(hd[j+1, i]*(1-u)+hd[j+1, i+1]*u)*v)*HS*EX)
ST, DK = '#a8a296', '#2a2622'
MOD = []; TOPS = []
rx0 = RX[int(round(CY))]
xd, yd = rx0+3.05, CY; z = gz(rx0+2.4, yd)
# as portas na frente da colina e a ponte de pedra, a única entrada
MOD.append(['boxA', round(xd, 2), round(yd, 2), 0.35, 1.5, z-0.2, z+2.2, 0.0, ST, ST])
MOD.append(['boxA', round(xd-0.36, 2), round(yd, 2), 0.04, 0.75, z-0.1, z+1.6, 0.0, DK])
for sy in (-1, 1): MOD.append(['cylA', round(xd-0.45, 2), round(yd+sy*1.2, 2), z-0.2, z+2.0, 0.22, 0.2, 8, ST])
MOD.append(['bridge', round(rx0-2.2, 2), round(yd, 2), round(rx0+1.6, 2), round(yd, 2), 0.9, 3, ST])
# a fachada que os Anões de Belegost ajudaram a lavrar: verga com faixa dourada e lanternas dos lados (12.177)
MOD.append(['boxA', round(xd-0.4, 2), round(yd, 2), 0.18, 1.55, z+2.0, z+2.45, 0.0, ST, ST])
MOD.append(['boxA', round(xd-0.585, 2), round(yd, 2), 0.01, 1.4, z+2.12, z+2.24, 0.0, '#c8a040', None])
for sy in (-1, 1): MOD.append(['capA', round(xd-0.5, 2), round(yd+sy*0.95, 2), z+1.55, 0, 0.06, 8, [1.0, 0.8, 0.45, 1.0]])
TOPS.append([round(xd-0.4, 2), round(yd, 2), 2.4, 2.5])
TREES = []
def _c(o):
    if isinstance(o, (list, tuple, np.ndarray)): return [_c(v) for v in o]
    if isinstance(o, (np.floating, float)): return round(float(o), 3)
    if isinstance(o, np.integer): return int(o)
    return o
d = {'nome': 'Menegroth', 'rect': [X0, Y0, X1, Y1], 'hm': f_h, 'tex': f_t, 'models': _c(MOD), 'trees': [], 'tops': _c(TOPS), 'c': [round(CX, 2), round(CY, 2)], 'seed': 41, 'arv': [260, 8.0, 21.0], 'tipos': [1, 2]}
json.dump(d, open(os.path.join(SRC, 'perto_menegroth.json'), 'w'), separators=(',', ':'))
cv2.imwrite(os.path.join(SRC, 'menegroth_prev.jpg'), cv2.cvtColor((cv2.resize(out, (600, 600))*255).astype(np.uint8), cv2.COLOR_RGB2BGR))
print(f_h, len(b1), f_t, len(b2), 'modelos', len(MOD), 'árvores', len(TREES), 'grade', GW, GH, GW*GH)
