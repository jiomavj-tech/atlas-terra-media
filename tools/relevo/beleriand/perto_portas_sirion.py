"""Portas do Sirion de perto, em Beleriand: o Sirion corre num desfiladeiro até um paredão e some numa caverna;
por cima passa a Andram, a Longa Muralha; ao pé dela, mais ao sul, o rio volta à luz por uma boca de pedra
e segue para o sul. Desenho do Atlas (o livro diz só que o rio mergulha sob a Andram e sai nas Portas do Sirion).
Parte do relevo de Beleriand (saídas do desenhar_beleriand.py) e grava o relevo e a textura do lugar em imagens/relevo/,
com a impressão digital no nome, mais um JSON com as construções e as árvores.
Uso: python3 perto_portas_sirion.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import numpy as np, cv2, json, os, sys, hashlib
SRC, DST = sys.argv[1], sys.argv[2]
HS, EX = 46.0, 1.35
X0, Y0, X1, Y1 = 342, 488, 388, 548
GR = 3.5
GW, GH = int((X1-X0)*GR)+1, int((Y1-Y0)*GR)+1
PX = 20
TW, TH = (X1-X0)*PX, (Y1-Y0)*PX
hgt = np.load(os.path.join(SRC, 'hgt.npy'))   # 2 pontos por unidade
WAT = np.load(os.path.join(SRC, 'water.npy'))
def amostra(a, xs, ys, sc=2.0):
    return cv2.remap(a.astype(np.float32), (xs*sc).astype(np.float32), (ys*sc).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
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
# o leito do Sirion ao norte (onde a água é mais forte em cada linha)
def rio_x(y, cx=364.0):
    row = WAT[int(round(y*2))]; xs_ = np.arange(row.size)/2.0; w = row*np.exp(-((xs_-cx)/6.0)**2)
    return float((xs_*w**4).sum()/max(1e-6, (w**4).sum()))
YG = 503.5                      # fim do desfiladeiro: o paredão e a caverna onde o rio some
RXN = {y: rio_x(y) for y in range(Y0-2, int(YG)+1)}
XG = RXN[int(YG)]
# a linha da Andram: em cada coluna, onde o terreno cai abaixo de 0,06 (fora do vale do rio); no vale, interpolada
def linha_andram():
    xs_ = np.arange(X0, X1+1, 0.5); yc = []
    for x in xs_:
        col = hgt[int(500*2):int(530*2), int(x*2)]
        i = np.where(col < 0.06)[0]; yc.append(500+i[0]/2 if len(i) and col[0] > 0.09 else np.nan)
    yc = np.array(yc); ok = ~np.isnan(yc); yc = np.interp(xs_, xs_[ok], yc[ok])
    return xs_, cv2.GaussianBlur(yc.reshape(1, -1).astype(np.float32), (0, 0), 3).ravel()
AX, AY = linha_andram()
YC = float(np.interp(XG, AX, AY))   # pé da Andram em cima do rio
XS = XG+0.3                          # a boca de saída
# o canal novo serpenteia até encontrar o leito que o mapa já tem (a partir de y=534) e segue por ele até a borda
_cy = np.arange(YC+0.4, 534.0, 0.5)
_cx = np.interp(_cy, [YC+0.4, YC+4, 516.5, 521, 526, 530.5, 534], [XS, XS-0.5, XS+0.6, XS-0.3, XS+0.5, 363.6, rio_x(534, 363.5)])
CANAL = list(zip(_cx, _cy))+[(rio_x(y, 362.0), float(y)) for y in range(535, Y1+3)]
CANAL = [(float(a), float(b)) for a, b in zip(cv2.GaussianBlur(np.array([c[0] for c in CANAL], np.float32).reshape(1, -1), (0, 0), 3).ravel(), [c[1] for c in CANAL])]
def dist_linha(xs, ys, pts):
    d = np.full(xs.shape, 1e9, np.float32)
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        vx, vy = bx-ax, by-ay; t = np.clip(((xs-ax)*vx+(ys-ay)*vy)/(vx*vx+vy*vy), 0, 1)
        d = np.minimum(d, np.hypot(xs-ax-t*vx, ys-ay-t*vy))
    return d
# o planalto sem o vale do rio: convolução normalizada do relevo de fora do vale, em volta do lugar
def _planalto():
    y0, y1, x0, x1 = (Y0-20)*2, (Y1+10)*2, (X0-20)*2, (X1+20)*2
    a = hgt[y0:y1, x0:x1].astype(np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1]/2.0
    m = ((np.abs(xx-XG) > 9.0) | (yy > YC+3.5) | (yy < YG-14)).astype(np.float32)
    P = a.copy()
    for sg in (3, 6, 10, 16):
        num = cv2.GaussianBlur(a*m, (0, 0), sg); den = cv2.GaussianBlur(m, (0, 0), sg)
        P = np.where(m > 0.5, a, np.where(den > 0.02, num/np.maximum(den, 1e-6), P))
        a = P; m = np.maximum(m, (den > 0.3).astype(np.float32))
    return P, x0, y0
_P, _px0, _py0 = _planalto()
def PLAT_(xs, ys):
    return cv2.remap(_P, (xs*2-_px0).astype(np.float32), (ys*2-_py0).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def relevo(w, h, seed=1):
    xs, ys = campo(w, h)
    base = amostra(hgt, xs, ys)
    # o planalto por cima do rio: em cada linha entre o paredão e a Andram, o fundo do vale sobe até a altura das margens
    # o planalto por cima do rio: o relevo de fora do vale, espalhado por cima dele (convolução normalizada)
    vm = np.clip((9.0-np.abs(xs-XG))/4.0, 0, 1); vm = vm*vm*(3-2*vm)
    NW = ruido(w, h, 10, 3, seed+4)
    # o paredão do fim do desfiladeiro: em planta é um U, mais ao norte nos lados; sobe em pouco mais de uma unidade
    dxw = xs-XG; yw = YG-1.2-0.20*dxw*dxw+NW*0.5
    sobe = np.clip((ys-yw)/1.3, 0, 1); sobe = sobe*sobe*(3-2*sobe)
    W = sobe*vm
    hh = np.maximum(base, base*(1-W)+PLAT_(xs, ys)*W)
    # pedras e degraus no paredão e na face da Andram
    rid = ruido(w, h, 14, 4, seed)
    face = np.clip(1-np.abs(ys-np.interp(xs, AX, AY))/2.5, 0, 1)
    hh = hh+face*rid*0.006
    # o canal ao sul: da boca de pedra até o leito que o mapa já tem
    dc = dist_linha(xs, ys, CANAL)
    larg = np.clip(0.9+(ys-YC)/30.0, 0.9, 1.7)
    leito = np.clip(1-dc/(larg+0.5), 0, 1); leito = leito*leito*(3-2*leito)
    ladeira = np.clip(1-dc/4.0, 0, 1)
    hh = np.where(ys > YC-0.2, hh*(1-leito)+(-0.004)*leito, hh)
    hh = np.where((ys > YC+1) & (ys < 541), np.minimum(hh, hh*(1-ladeira*0.4)+0.004*ladeira*0.4), hh)
    # a poça na boca, um pouco mais larga
    poca = np.clip(1-np.hypot((xs-XS)/2.2, (ys-(YC+1.6))/1.5), 0, 1)
    hh = hh*(1-poca)+(-0.005)*poca
    # emenda com o mapa de fora (400x380 pontos)
    hb = motor_base(xs, ys)
    bw = np.clip((np.minimum.reduce([xs-X0, X1-xs, ys-Y0, Y1-ys])-0.3)/6.0, 0, 1); bw = bw*bw*(3-2*bw)
    hh = hb*(1-bw)+hh*bw
    return hh.astype(np.float32), xs, ys, dc/larg, poca
hd, *_ = relevo(GW, GH)
enc = np.clip((np.maximum(hd, -0.04)+0.05)/1.25, 0, 1)*65535
hm = np.dstack([(enc//256).astype(np.uint8), (enc % 256).astype(np.uint8), np.zeros(hd.shape, np.uint8)])
# textura
ht, xs, ys, dc, poca = relevo(TW, TH)
def C(a, b, c): return np.array([a, b, c], np.float32)/255
gy, gx = np.gradient(cv2.GaussianBlur(ht, (0, 0), 2)*HS*EX, 1/PX, 1/PX)
inc = np.clip(np.hypot(gx, gy)/1.5, 0, 1)
n1 = ruido(TW, TH, 30, 4, 7)[..., None]; n2 = ruido(TW, TH, 140, 3, 8)[..., None]
cor = np.load(os.path.join(SRC, 'col.npy'))
col = cv2.resize(cor[Y0:Y1, X0:X1], (TW, TH), interpolation=cv2.INTER_CUBIC)*(1+n1*0.10+n2*0.06)
rocha = C(118, 112, 104)*(1+n2*0.14)
pedra = np.clip(inc*1.4-0.22, 0, 1)
col = col*(1-pedra[..., None])+rocha*pedra[..., None]
# água: ao norte a do mapa, só até o paredão; ao sul, o canal novo e a do mapa a partir dele
agua = cv2.resize(WAT[Y0*2:Y1*2, X0*2:X1*2], (TW, TH), interpolation=cv2.INTER_CUBIC)
agua = np.where(ys > YG-0.4, 0, agua)
can = np.clip((1.05-dc)/0.3, 0, 1)*(ys > YC+0.2)
agua = np.maximum(np.clip((agua-0.45)/0.1, 0, 1), np.maximum(can, np.clip((poca-0.15)/0.2, 0, 1)))
agua = cv2.GaussianBlur(agua.astype(np.float32), (0, 0), 1.3)
# espuma onde o rio some e onde volta à luz
esp = np.exp(-(((xs-XG)/1.6)**2+((ys-(YG-0.9))/0.8)**2))+np.exp(-(((xs-XS)/1.3)**2+((ys-(YC+0.9))/0.9)**2))*0.9
esp = np.clip(esp*(0.75+0.5*n2[..., 0]), 0, 1)*agua
aguac = C(56, 104, 130)*(1-esp[..., None])+C(205, 220, 225)*esp[..., None]
col = col*(1-agua[..., None])+aguac*agua[..., None]
# o fundo do desfiladeiro, junto ao paredão, fica escuro e úmido
fundo = np.exp(-(((xs-XG)/3.0)**2+((ys-(YG-2.0))/2.0)**2))*(1-agua)
col = col*(1-fundo[..., None]*0.35)
# luz
hf = cv2.GaussianBlur(ht, (0, 0), 3)*HS*1.05
gy_, gx_ = np.gradient(hf, 1/PX, 1/PX)
Lv = np.array([-0.62, -0.55, 0.56]); Lv /= np.linalg.norm(Lv)
nn = np.dstack([-gx_, -gy_, np.ones_like(hf)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
lam = np.clip(nn@Lv, 0, 1); flatL = float(Lv[2])
Lt = (0.62+0.55*(lam-flatL)+0.42*flatL)*np.clip(1-(cv2.GaussianBlur(hf, (0, 0), 30)-hf)*0.04, 0.65, 1)
cool = np.array([0.55, 0.62, 0.82]); warm = np.array([1.10, 1.02, 0.88]); mw = np.clip(Lt, 0, 1.2)[..., None]/1.2
out = np.clip(col*(cool*(1-mw)+warm*mw)*Lt[..., None], 0, 1)
tex = cv2.cvtColor(cv2.imread(os.path.join(SRC, 'blr_tex.webp')), cv2.COLOR_BGR2RGB).astype(np.float32)/255
bt = cv2.resize(tex[Y0*2:Y1*2, X0*2:X1*2], (TW, TH), interpolation=cv2.INTER_CUBIC)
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
    dig = hashlib.sha256(dados).hexdigest()[:10]; fn = 'beleriand-portas-sirion-%s-%s.%s' % (nome, dig, ext)
    open(os.path.join(DST, fn), 'wb').write(dados); return fn
ok, b1 = cv2.imencode('.png', cv2.cvtColor(hm, cv2.COLOR_RGB2BGR)); f_h = grava('relevo', 'png', b1.tobytes())
ok, b2 = cv2.imencode('.webp', cv2.cvtColor((out*255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 88]); f_t = grava('textura', 'webp', b2.tobytes())
def gz(x, y):
    fx = (x-X0)*GR; fy = (y-Y0)*GR; i = int(min(GW-2, max(0, fx))); j = int(min(GH-2, max(0, fy))); u = fx-i; v = fy-j
    return float(((hd[j, i]*(1-u)+hd[j, i+1]*u)*(1-v)+(hd[j+1, i]*(1-u)+hd[j+1, i+1]*u)*v)*HS*EX)
DK, PD, PC = '#1a1714', '#6f685e', '#8a8276'
MOD = []; TOPS = []
# a caverna onde o rio some: uma boca escura no pé do paredão, virada para o norte, com blocos caídos
zb = gz(XG, YG-1.6)
MOD.append(['boxA', round(XG, 2), round(YG-1.05, 2), 1.45, 0.08, zb-0.3, zb+1.15, 0.0, DK])
MOD.append(['boxA', round(XG, 2), round(YG-1.0, 2), 1.9, 0.35, zb+1.1, zb+1.75, 0.0, PD, None])   # verga reta, sem telhado (12.181)
# a boca de saída, as Portas: mais larga, no pé da Andram, virada para o sul
zs = gz(XS, YC+1.0)
MOD.append(['boxA', round(XS, 2), round(YC+0.25, 2), 1.7, 0.08, zs-0.3, zs+1.5, 0.0, DK])
MOD.append(['boxA', round(XS, 2), round(YC+0.2, 2), 2.2, 0.4, zs+1.45, zs+2.2, 0.0, PD, None])
for sx in (-1, 1): MOD.append(['boxA', round(XS+sx*1.95, 2), round(YC+0.3, 2), 0.35, 0.4, zs-0.3, zs+1.9, 0.0, PC, PC])
rng = np.random.default_rng(5)
def pedras(cx, cy, n, r):
    for _ in range(n):
        a = rng.uniform(0, 6.283); rr = rng.uniform(0.6, 1)*r; x = cx+np.cos(a)*rr; y = cy+np.sin(a)*rr*0.6
        s = rng.uniform(0.18, 0.42); z = gz(x, y)
        MOD.append(['blobA', round(x, 2), round(y, 2), round(z-0.05, 2), [[s, 0], [s*0.9, s*0.6], [s*0.45, s*1.05], [0.02, s*1.25]], 6, PC if rng.random() < 0.5 else PD])
pedras(XG, YG-2.2, 9, 2.4); pedras(XS, YC+2.6, 8, 2.8)
TOPS.append([round(XS, 2), round(YC+0.5, 2), 3.0, 3.0])
TOPS.append([round(XG, 2), round(YG-1.2, 2), 2.0, 2.0])
def _c(o):
    if isinstance(o, (list, tuple, np.ndarray)): return [_c(v) for v in o]
    if isinstance(o, (np.floating, float)): return round(float(o), 3)
    if isinstance(o, np.integer): return int(o)
    return o
d = {'nome': 'Portas do Sirion', 'rect': [X0, Y0, X1, Y1], 'hm': f_h, 'tex': f_t, 'models': _c(MOD), 'trees': [], 'tops': _c(TOPS),
     'c': [round(XS, 2), round(YC, 2)], 'seed': 53}
json.dump(d, open(os.path.join(SRC, 'perto_portas_sirion.json'), 'w'), separators=(',', ':'))
cv2.imwrite(os.path.join(SRC, 'portas_sirion_prev.jpg'), cv2.cvtColor((cv2.resize(out, (460, 600))*255).astype(np.uint8), cv2.COLOR_RGB2BGR))
print(f_h, len(b1), f_t, len(b2), 'modelos', len(MOD), 'grade', GW, GH, GW*GH, 'YG', YG, 'XG', round(XG, 2), 'YC', round(YC, 2))
