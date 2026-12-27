"""Gondolin de perto, em Beleriand: a planície de Tumladen dentro das Echoriath, a colina Amon Gwareth e a cidade branca.
Parte do relevo de Beleriand (saídas do desenhar_beleriand.py) e grava o relevo e a textura do lugar em imagens/relevo/,
com a impressão digital no nome, mais um JSON com as construções e as árvores.
Uso: python3 perto_gondolin.py <pasta do desenhar_beleriand.py> <pasta imagens/relevo>"""
import numpy as np, cv2, json, os, sys, hashlib, math
SRC, DST = sys.argv[1], sys.argv[2]
HS, EX = 46.0, 1.35
X0, Y0, X1, Y1 = 249, 238, 319, 309
CX, CY = 0.355*800, 0.36*760          # centro do anel (o mesmo do desenho de Beleriand)
GR = 3.5
OA = 1.25*math.pi                      # direção do Caminho Escondido (noroeste, onde a serra é mais alta; desenho do Atlas)
R_DENTRO, R_SELA, R_FORA = 16.5, 20.5, 31.0
Z_SELA, Z_FORA = 0.45, 0.30
def curva(al):                          # o desfiladeiro serpenteia um pouco
    return 0.9*np.sin((al-R_SELA)*0.55)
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
    r = np.hypot(xs-CX, (ys-CY)*1.05)
    borda = np.clip(np.minimum.reduce([xs-X0, X1-xs, ys-Y0, Y1-ys])/6.0, 0, 1)
    # cristas mais finas nas montanhas (o desenho de fora tem só 2 pontos por unidade)
    mt = np.clip((base-0.30)/0.25, 0, 1)
    rid = (1-np.abs(ruido(w, h, 14, 4, seed)))**3
    # picos mais baixos e largos de perto (de longe eles afinam como agulhas)
    alto = np.clip((base-0.40)/0.10, 0, 1)
    hh = base-(base-0.40)*0.32*alto*borda+mt*rid*0.03*borda
    # Tumladen: planície lisa, com ondulação leve; Amon Gwareth: colina de lados íngremes e topo plano
    pl = np.clip((0.30-base)/0.03, 0, 1)*np.clip((22.0-r)/3.0, 0, 1)
    hh = hh*(1-pl)+(0.262+0.004*ruido(w, h, 6, 3, seed+1))*pl
    ag = 1-np.clip((r-3.8)/1.6, 0, 1); ag = ag*ag*(3-2*ag)
    hh = np.maximum(hh, 0.262+0.085*ag)
    # Orfalch Echor, o desfiladeiro do Caminho Escondido (12.175): sobe pelo noroeste através das Echoriath
    # até a sela no alto, onde ficava o Sétimo Portão, e desce para Tumladen. A direção é desenho do Atlas.
    ux, uy = math.cos(OA), math.sin(OA)
    al = (xs-CX)*ux+(ys-CY)*uy; ac = np.abs(-(xs-CX)*uy+(ys-CY)*ux-curva(al))
    chao = np.where(al > R_SELA, Z_SELA+(Z_FORA-Z_SELA)*np.clip((al-R_SELA)/(R_FORA-R_SELA), 0, 1),
                    0.262+(Z_SELA-0.262)*np.clip((al-R_DENTRO)/(R_SELA-R_DENTRO), 0, 1))
    dentro = (al > R_DENTRO-1.0)*(al < R_FORA+1.0)
    parede = chao+np.maximum(ac-0.8, 0)*0.16
    hh = np.where(dentro, np.minimum(hh, parede), hh)
    # emenda: perto da borda, o relevo desce até a altura que o motor usa no mapa de fora (400x380 pontos)
    hb = motor_base(xs, ys)
    bw = np.clip((np.minimum.reduce([xs-X0, X1-xs, ys-Y0, Y1-ys])-0.3)/6.0, 0, 1); bw = bw*bw*(3-2*bw)
    hh = hb*(1-bw)+hh*bw
    return hh.astype(np.float32), xs, ys, r
hd, _, _, _ = relevo(GW, GH)
enc = np.clip((np.maximum(hd, -0.04)+0.05)/1.25, 0, 1)*65535
hm = np.dstack([(enc//256).astype(np.uint8), (enc % 256).astype(np.uint8), np.zeros(hd.shape, np.uint8)])
# textura
ht, xs, ys, r = relevo(TW, TH)
def C(a, b, c): return np.array([a, b, c], np.float32)/255
gy, gx = np.gradient(cv2.GaussianBlur(ht, (0, 0), 2)*HS*EX, 1/PX, 1/PX)
inc = np.clip(np.hypot(gx, gy)/1.6, 0, 1)
n1 = ruido(TW, TH, 30, 4, 7)[..., None]; n2 = ruido(TW, TH, 120, 3, 8)[..., None]
grama = C(104, 146, 78)*(1+n1*0.12+n2*0.06)
rocha = C(122, 116, 108)*(1+n2*0.10)
col = grama*np.ones((TH, TW, 1), np.float32)
pedra = np.clip((ht-0.30)/0.12, 0, 1)*0.6+inc*0.7
col = col*(1-np.clip(pedra, 0, 1)[..., None])+rocha*np.clip(pedra, 0, 1)[..., None]
neve = np.clip((ht-0.60)/0.12, 0, 1)*(1-inc*0.5)
col = col*(1-neve[..., None])+C(236, 238, 244)*neve[..., None]
# a cidade: pedra branca no alto da colina, e as encostas de rocha clara
alto = np.clip((4.9-r)/0.4, 0, 1)
encosta = np.clip((6.2-r)/1.2, 0, 1)*(1-alto)
col = col*(1-encosta[..., None]*0.7)+C(176, 172, 162)*encosta[..., None]*0.7
col = col*(1-alto[..., None])+C(226, 222, 212)*(1+n2*0.04)*alto[..., None]
# ruas: quatro ruas do centro até o muro, e a praça do rei
for a in (0.0, math.pi/2, math.pi, 3*math.pi/2):
    m = np.zeros((TH, TW), np.float32)
    p0 = ((CX-X0)*PX, (CY-Y0)*PX); p1 = ((CX+math.cos(a)*4.6-X0)*PX, (CY+math.sin(a)*4.6-Y0)*PX)
    cv2.line(m, tuple(int(v) for v in p0), tuple(int(v) for v in p1), 1.0, 5, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 1)
    col = col*(1-m[..., None]*0.5)+C(196, 188, 168)*m[..., None]*0.5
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
# fora do anel das Echoriath, o desenho de perto passa a ser o mesmo do mapa de fora (senão os cantos do retângulo aparecem mais claros)
_k = np.clip((r-28.0)/5.0, 0, 1)[..., None]; _k = _k*_k*(3-2*_k)
out = out*(1-_k)+bt*_k
bw = np.clip((np.minimum.reduce([xs-X0, X1-xs, ys-Y0, Y1-ys])-0.5)/8.0, 0, 1)[..., None]**1.5
out = out*bw+bt*(1-bw)
os.makedirs(DST, exist_ok=True)
def grava(nome, ext, dados):
    dig = hashlib.sha256(dados).hexdigest()[:10]; fn = 'beleriand-gondolin-%s-%s.%s' % (nome, dig, ext)
    open(os.path.join(DST, fn), 'wb').write(dados); return fn
ok, b1 = cv2.imencode('.png', cv2.cvtColor(hm, cv2.COLOR_RGB2BGR)); f_h = grava('relevo', 'png', b1.tobytes())
ok, b2 = cv2.imencode('.webp', cv2.cvtColor((out*255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 88]); f_t = grava('textura', 'webp', b2.tobytes())
# construções (alturas absolutas, como g(x,y) no motor)
def gz(x, y):
    fx = (x-X0)*GR; fy = (y-Y0)*GR; i = int(min(GW-2, max(0, fx))); j = int(min(GH-2, max(0, fy))); u = fx-i; v = fy-j
    return float(((hd[j, i]*(1-u)+hd[j, i+1]*u)*(1-v)+(hd[j+1, i]*(1-u)+hd[j+1, i+1]*u)*v)*HS*EX)
WH, RF, GO = '#e8e4da', '#7f93a8', '#d8b45a'
MOD = []; TOPS = []
# os Sete Portões do Orfalch Echor: de madeira, de pedra, de bronze, de ferro retorcido, de prata, de ouro e de aço
PORT = [('#7a5232', '#5a3c24'), ('#8e8a82', '#6e6a64'), ('#b07a3a', '#8a5a2a'), ('#3a3836', '#24221f'),
        ('#c8ccd2', '#a8acb2'), ('#d8b04a', '#b08a2a'), ('#8a96a4', '#6a7684')]
for k, (cp, cl) in enumerate(PORT):
    rr = R_FORA-1.6-k*(R_FORA-1.6-R_SELA)/6.0
    rot = OA+math.pi/2; cv_ = float(curva(rr)); x, y = CX+math.cos(OA)*rr+math.cos(rot)*cv_, CY+math.sin(OA)*rr+math.sin(rot)*cv_; z = gz(x, y)
    for sd in (-1, 1):
        px, py = x+math.cos(rot)*sd*0.92, y+math.sin(rot)*sd*0.92
        MOD.append(['boxA', round(px, 2), round(py, 2), 0.3, 0.3, z-0.3, z+1.6+0.1*k, round(OA, 3), '#cfc9bc', '#cfc9bc'])
    MOD.append(['boxA', round(x, 2), round(y, 2), 0.95, 0.2, z+1.3+0.1*k, z+1.7+0.1*k, round(rot, 3), '#cfc9bc', '#cfc9bc'])
    for sd in (-1, 1):
        px, py = x+math.cos(rot)*sd*0.36, y+math.sin(rot)*sd*0.36
        MOD.append(['boxA', round(px, 2), round(py, 2), 0.35, 0.05, z-0.05, z+1.25+0.1*k, round(rot, 3), cp, cl])
TOPS.append([round(CX+math.cos(OA)*R_SELA, 2), round(CY+math.sin(OA)*R_SELA, 2), 0.8, 0.8])
zt = gz(CX, CY)
rng = np.random.default_rng(23)
MOD.append(['wall', [[CX+math.cos(a)*4.7, CY+math.sin(a)*4.7] for a in np.linspace(0, 2*math.pi, 49)], 0.9, WH, 0.22])
for k in range(10):
    a = k/10*2*math.pi+0.15; x, y = CX+math.cos(a)*4.7, CY+math.sin(a)*4.7; z = gz(x, y)
    MOD.append(['cylA', round(x, 2), round(y, 2), z-0.3, z+1.7, 0.32, 0.3, 8, WH]); MOD.append(['cylA', round(x, 2), round(y, 2), z+1.7, z+2.3, 0.36, 0.0, 8, RF])
# as casas e as árvores de Tumladen são sorteadas no aparelho (casas, arv), para não pesar no index.html
# palácio e a Torre do Rei; no pátio, as imagens das Duas Árvores (Glingal, dourada, e Belthil, prateada)
MOD.append(['boxA', CX-0.3, CY+0.2, 0.9, 0.6, zt-0.1, zt+1.1, 0.0, WH, RF])
MOD.append(['cylA', CX+0.55, CY-0.35, zt-0.1, zt+5.6, 0.5, 0.42, 10, WH])
MOD.append(['cylA', CX+0.55, CY-0.35, zt+5.6, zt+6.6, 0.55, 0.0, 10, GO])
MOD.append(['treeW', CX-0.6, CY-0.7, zt, 3.0])
MOD.append(['cylA', CX+0.2, CY-0.9, zt, zt+0.5, 0.05, 0.04, 5, '#8a6a3a']); MOD.append(['blobA', CX+0.2, CY-0.9, zt+0.4, [[0.3, 0], [0.42, 0.2], [0.34, 0.45], [0, 0.55]], 8, GO])
TOPS.append([round(CX, 2), round(CY, 2), 2.0, 5.0])
TREES = []
def _c(o):
    if isinstance(o, (list, tuple, np.ndarray)): return [_c(v) for v in o]
    if isinstance(o, (np.floating, float)): return round(float(o), 3)
    if isinstance(o, np.integer): return int(o)
    return o
d = {'nome': 'Gondolin', 'rect': [X0, Y0, X1, Y1], 'hm': f_h, 'tex': f_t, 'models': _c(MOD), 'trees': [], 'tops': _c(TOPS), 'c': [round(CX, 2), round(CY, 2)], 'seed': 23, 'casas': [70, 4.1], 'arv': [160, 6.5, 18.5]}
json.dump(d, open(os.path.join(SRC, 'perto_gondolin.json'), 'w'), separators=(',', ':'))
cv2.imwrite(os.path.join(SRC, 'gondolin_prev.jpg'), cv2.cvtColor((cv2.resize(out, (700, 710))*255).astype(np.uint8), cv2.COLOR_RGB2BGR))
print(f_h, len(b1), f_t, len(b2), 'modelos', len(MOD), 'árvores', len(TREES), 'grade', GW, GH, GW*GH)
