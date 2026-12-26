"""Hírilorn de perto, em Beleriand: a mata de faias de Neldoreth, ao norte de Doriath, e a maior das suas árvores,
a faia de três troncos onde Thingol mandou fazer uma casa nos galhos para prender Lúthien. Desenho do Atlas.
Parte do relevo de Beleriand (saídas do desenhar_beleriand.py) e grava o relevo e a textura do lugar em imagens/relevo/,
com a impressão digital no nome, mais um JSON com as construções e as árvores.
Uso: python3 perto_hirilorn.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import numpy as np, cv2, json, os, sys, hashlib, math
SRC, DST = sys.argv[1], sys.argv[2]
HS, EX = 46.0, 1.35
X0, Y0, X1, Y1 = 380, 292, 408, 340
IX, IY = 391.0, 310.0     # Hírilorn, no meio da clareira
IR = 3.2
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
    # ondulações suaves do chão da mata
    hh = base+ruido(w, h, 10, 4, seed)*0.004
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
# chão da mata de faias: folhas secas cor de cobre entre o verde, e a clareira de grama em volta da Hírilorn
folha = np.clip(0.55+n1[..., 0]*0.9, 0, 1)*np.clip((r-IR*0.8)/1.5, 0, 1)
col = col*(1-folha[..., None]*0.25)+C(92, 74, 44)*(1+n2*0.12)*folha[..., None]*0.25
clara = np.clip((IR-r)/1.2, 0, 1)
col = col*(1-clara[..., None]*0.6)+C(98, 140, 70)*(1+n2*0.06)*clara[..., None]*0.6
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
    dig = hashlib.sha256(dados).hexdigest()[:10]; fn = 'beleriand-hirilorn-%s-%s.%s' % (nome, dig, ext)
    open(os.path.join(DST, fn), 'wb').write(dados); return fn
ok, b1 = cv2.imencode('.png', cv2.cvtColor(hm, cv2.COLOR_RGB2BGR)); f_h = grava('relevo', 'png', b1.tobytes())
ok, b2 = cv2.imencode('.webp', cv2.cvtColor((out*255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 88]); f_t = grava('textura', 'webp', b2.tobytes())
# construções (alturas absolutas, como g(x,y) no motor)
def gz(x, y):
    fx = (x-X0)*GR; fy = (y-Y0)*GR; i = int(min(GW-2, max(0, fx))); j = int(min(GH-2, max(0, fy))); u = fx-i; v = fy-j
    return float(((hd[j, i]*(1-u)+hd[j, i+1]*u)*(1-v)+(hd[j+1, i]*(1-u)+hd[j+1, i+1]*u)*v)*HS*EX)
CASCA, FOLHA, FOLHA2, MAD = '#9a978c', '#4e7a38', '#5f8a42', '#7a5a38'
MOD = []; TOPS = []
z = gz(IX, IY)
# três troncos lisos e cinzentos, juntos na base e abrindo para cima, cada um com a sua copa
TOPO = []
for k, a in enumerate((0.3, 2.4, 4.5)):
    for t in range(5):
        r0 = 0.12+t*0.2; x = IX+np.cos(a)*r0; y = IY+np.sin(a)*r0
        MOD.append(['cylA', round(x, 2), round(y, 2), z-0.2+t*0.95, z+t*0.95+1.0, 0.24-t*0.03, 0.21-t*0.03, 9, CASCA])
    TOPO.append((IX+np.cos(a)*1.1, IY+np.sin(a)*1.1))
# a casa nos galhos, entre os três troncos, abaixo das copas
MOD.append(['boxA', round(IX, 2), round(IY, 2), 0.8, 0.8, z+2.85, z+3.0, 0.3, MAD, MAD])
MOD.append(['boxA', round(IX, 2), round(IY, 2), 0.52, 0.52, z+3.0, z+3.6, 0.3, MAD, '#5d4630'])
# as copas: uma sobre cada tronco e uma no meio, mais alta
for (x, y), cc in zip(TOPO, (FOLHA, FOLHA2, FOLHA)):
    MOD.append(['blobA', round(x, 2), round(y, 2), round(z+4.1, 2), [[0.5, 0], [1.5, 0.45], [1.75, 1.15], [1.45, 1.85], [0.7, 2.25], [0.1, 2.4]], 11, cc])
MOD.append(['blobA', round(IX, 2), round(IY, 2), round(z+5.0, 2), [[0.6, 0], [1.6, 0.5], [1.7, 1.3], [1.1, 2.0], [0.15, 2.3]], 11, FOLHA2])
TOPS.append([round(IX, 2), round(IY, 2), 7.4, 7.6])
TREES = []
def _c(o):
    if isinstance(o, (list, tuple, np.ndarray)): return [_c(v) for v in o]
    if isinstance(o, (np.floating, float)): return round(float(o), 3)
    if isinstance(o, np.integer): return int(o)
    return o
d = {'nome': 'Hírilorn', 'rect': [X0, Y0, X1, Y1], 'hm': f_h, 'tex': f_t, 'models': _c(MOD), 'trees': [], 'tops': _c(TOPS), 'c': [round(IX, 2), round(IY, 2)], 'seed': 83, 'arv': [200, 4.2, 30.0], 'tipos': [1, 2]}
json.dump(d, open(os.path.join(SRC, 'perto_hirilorn.json'), 'w'), separators=(',', ':'))
cv2.imwrite(os.path.join(SRC, 'hirilorn_prev.jpg'), cv2.cvtColor((cv2.resize(out, (600, 600))*255).astype(np.uint8), cv2.COLOR_RGB2BGR))
print(f_h, len(b1), f_t, len(b2), 'modelos', len(MOD), 'árvores', len(TREES), 'grade', GW, GH, GW*GH)
