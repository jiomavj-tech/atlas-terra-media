"""Base comum dos lugares de perto de Beleriand (desde a 12.112): relevo, textura com luz, emenda com o mapa de fora,
tom igual ao do mapa em volta e gravação dos arquivos. Cada perto_<lugar>.py só diz o que o lugar tem de próprio.
Uso num lugar: L = Lugar(SRC, DST, 'himring', 'Himring', (x0, y0, x1, y1)); L.fazer(relevo, pinta, modelos)"""
import numpy as np, cv2, json, os, hashlib
HS, EX = 46.0, 1.35
def C(a, b, c): return np.array([a, b, c], np.float32)/255
def ruido(w, h, base, octv, seed):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1; t = 0
    for o in range(octv):
        n = r.standard_normal((int(base*2**o*h/w)+2, base*2**o+2)).astype(np.float32)
        out += cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)*a; t += a; a *= .5
    return out/t
def suave(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
class Lugar:
    def __init__(self, src, dst, slug, nome, rect, GR=3.5, PX=20):
        self.src, self.dst, self.slug, self.nome = src, dst, slug, nome
        self.X0, self.Y0, self.X1, self.Y1 = rect; self.GR, self.PX = GR, PX
        self.GW, self.GH = int((self.X1-self.X0)*GR)+1, int((self.Y1-self.Y0)*GR)+1
        self.TW, self.TH = (self.X1-self.X0)*PX, (self.Y1-self.Y0)*PX
        self.hgt = np.load(os.path.join(src, 'hgt.npy')); self.WAT = np.load(os.path.join(src, 'water.npy'))
        self.cor = np.load(os.path.join(src, 'col.npy'))
        _hm = cv2.cvtColor(cv2.imread(os.path.join(src, 'blr_hm.png')), cv2.COLOR_BGR2RGB).astype(np.float32)
        self.HB = (_hm[..., 0]*256+_hm[..., 1])/65535*1.25-0.05
    def amostra(self, a, xs, ys, sc=2.0):
        return cv2.remap(a.astype(np.float32), (xs*sc).astype(np.float32), (ys*sc).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    def motor_base(self, xs, ys):
        HB = self.HB
        fx = np.clip(xs/800*(HB.shape[1]-1), 0, HB.shape[1]-1.001); fy = np.clip(ys/760*(HB.shape[0]-1), 0, HB.shape[0]-1.001)
        return cv2.remap(HB.astype(np.float32), fx.astype(np.float32), fy.astype(np.float32), cv2.INTER_LINEAR)
    def campo(self, w, h):
        xs = self.X0+np.arange(w, dtype=np.float32)*(self.X1-self.X0)/(w-1); ys = self.Y0+np.arange(h, dtype=np.float32)*(self.Y1-self.Y0)/(h-1)
        return np.meshgrid(xs, ys)
    def borda(self, xs, ys, larg, folga=0.3):
        return np.clip((np.minimum.reduce([xs-self.X0, self.X1-xs, ys-self.Y0, self.Y1-ys])-folga)/larg, 0, 1)
    def _relevo(self, fn, w, h):
        xs, ys = self.campo(w, h); base = self.amostra(self.hgt, xs, ys)
        hh = fn(self, xs, ys, base, w, h)
        bw = suave(self.borda(xs, ys, 6.0))
        return (self.motor_base(xs, ys)*(1-bw)+hh*bw).astype(np.float32), xs, ys
    def gz(self, x, y):
        hd, GR = self.hd, self.GR
        fx = (x-self.X0)*GR; fy = (y-self.Y0)*GR; i = int(min(self.GW-2, max(0, fx))); j = int(min(self.GH-2, max(0, fy))); u = fx-i; v = fy-j
        return float(((hd[j, i]*(1-u)+hd[j, i+1]*u)*(1-v)+(hd[j+1, i]*(1-u)+hd[j+1, i+1]*u)*v)*HS*EX)
    def fazer(self, relevo, pinta, modelos, extra=None):
        X0, Y0, X1, Y1, PX, TW, TH = self.X0, self.Y0, self.X1, self.Y1, self.PX, self.TW, self.TH
        self.hd, _, _ = self._relevo(relevo, self.GW, self.GH)
        enc = np.clip((np.maximum(self.hd, -0.04)+0.05)/1.25, 0, 1)*65535
        hm = np.dstack([(enc//256).astype(np.uint8), (enc % 256).astype(np.uint8), np.zeros(self.hd.shape, np.uint8)])
        ht, xs, ys = self._relevo(relevo, TW, TH)
        gy, gx = np.gradient(cv2.GaussianBlur(ht, (0, 0), 2)*HS*EX, 1/PX, 1/PX)
        inc = np.clip(np.hypot(gx, gy)/1.6, 0, 1)
        n1 = ruido(TW, TH, 30, 4, 7)[..., None]; n2 = ruido(TW, TH, 120, 3, 8)[..., None]
        col = cv2.resize(self.cor[Y0:Y1, X0:X1], (TW, TH), interpolation=cv2.INTER_CUBIC)*(1+n1*0.10+n2*0.06)
        # pedra só nas encostas bem íngremes, e com um pouco da cor do lugar, para não acinzentar morros inteiros (12.152)
        pedra = np.clip(inc*1.2-0.42, 0, 1)
        rocha = C(124, 118, 108)*(1+n2*0.10)*0.55+col*0.9*0.45
        col = col*(1-pedra[..., None])+rocha*pedra[..., None]
        agua = cv2.resize(self.WAT[Y0*2:Y1*2, X0*2:X1*2], (TW, TH), interpolation=cv2.INTER_CUBIC)
        agua = cv2.GaussianBlur(np.clip((agua-0.45)/0.1, 0, 1), (0, 0), 1.5)
        col = col*(1-agua[..., None])+C(60, 112, 138)*agua[..., None]
        agua0 = agua.copy()
        T = dict(xs=xs, ys=ys, ht=ht, inc=inc, n1=n1, n2=n2, col=col, pedra=pedra, agua=agua)
        pinta(self, T)
        col, pedra, agua = T['col'], T['pedra'], T['agua']
        hf = cv2.GaussianBlur(ht, (0, 0), 3)*HS*1.05
        gy_, gx_ = np.gradient(hf, 1/PX, 1/PX)
        Lv = np.array([-0.62, -0.55, 0.56]); Lv /= np.linalg.norm(Lv)
        nn = np.dstack([-gx_, -gy_, np.ones_like(hf)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True)
        lam = np.clip(nn@Lv, 0, 1); flatL = float(Lv[2])
        Lt = (0.62+0.55*(lam-flatL)+0.42*flatL)*np.clip(1-(cv2.GaussianBlur(hf, (0, 0), 30)-hf)*0.04, 0.65, 1)
        cool = np.array([0.55, 0.62, 0.82]); warm = np.array([1.10, 1.02, 0.88]); mw = np.clip(Lt, 0, 1.2)[..., None]/1.2
        out = np.clip(col*(cool*(1-mw)+warm*mw)*Lt[..., None], 0, 1)
        tex = cv2.cvtColor(cv2.imread(os.path.join(self.src, 'blr_tex.webp')), cv2.COLOR_BGR2RGB).astype(np.float32)/255
        bt = cv2.resize(tex[Y0*2:Y1*2, X0*2:X1*2], (TW, TH), interpolation=cv2.INTER_CUBIC)
        lm = cv2.cvtColor(cv2.imread(os.path.join(self.src, 'blr_lm.png')), cv2.COLOR_BGR2RGB).astype(np.float32)/255
        bl = cv2.resize(lm[Y0:Y1, X0:X1], (TW, TH), interpolation=cv2.INTER_CUBIC); Lb = bl[..., 0]*1.3; mb = np.clip(Lb, 0, 1.2)[..., None]/1.2
        bt0 = bt.copy()
        bt = bt*(cool*(1-mb)+warm*mb)*Lb[..., None]
        # como o motor pinta o mapa de fora: neve (canal verde da luz) e água (canal azul) por cima da cor com luz
        neve = bl[..., 1][..., None]; aguaL = bl[..., 2][..., None]
        bt = bt*(1-neve*0.75)+np.array([0.94, 0.96, 1.0])*(0.55+0.5*Lb[..., None])*neve*0.75
        sky = np.array([0.62, 0.70, 0.76])
        _s = np.clip((Lb[..., None]-0.75)/0.35, 0, 1)
        wc = bt0*0.55*(1-0.45)+sky*0.85*0.45+np.array([0.10, 0.12, 0.12])*_s*_s*(3-2*_s)
        bt = bt*(1-aguaL*0.8)+wc*aguaL*0.8
        # o tom geral acompanha o mapa de fora (razão das cores médias, longe da água, da pedra e do que o lugar marcou como próprio)
        proprio = T.get('proprio', np.zeros_like(agua))
        _wm = ((1-np.clip(agua, 0, 1))*(1-0.5*np.clip(pedra, 0, 1))*(1-np.clip(proprio, 0, 1)))[..., None]+1e-3
        _ra = cv2.GaussianBlur((bt*_wm).astype(np.float32), (0, 0), 6*PX)/cv2.GaussianBlur((out*_wm).astype(np.float32), (0, 0), 6*PX)
        out = np.clip(out*np.clip(_ra, 0.7, 1.35), 0, 1)
        # onde o mapa de fora já tem água (mar, rios, lagos), a cor da água é a dele, senão aparece um quadrado no mar
        if T.get('agua_mapa', True):
            ab = cv2.GaussianBlur(agua0*(1-T.get('agua_propria', np.zeros_like(agua0))), (0, 0), 2)[..., None]
            out = out*(1-ab)+bt*ab
        bw = self.borda(xs, ys, 8.0, 0.5)[..., None]**1.5
        out = out*bw+bt*(1-bw)
        os.makedirs(self.dst, exist_ok=True)
        def grava(nome, ext, dados):
            dig = hashlib.sha256(dados).hexdigest()[:10]; fn = 'beleriand-%s-%s-%s.%s' % (self.slug, nome, dig, ext)
            open(os.path.join(self.dst, fn), 'wb').write(dados); return fn
        ok, b1 = cv2.imencode('.png', cv2.cvtColor(hm, cv2.COLOR_RGB2BGR)); f_h = grava('relevo', 'png', b1.tobytes())
        ok, b2 = cv2.imencode('.webp', cv2.cvtColor((out*255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_WEBP_QUALITY, 88]); f_t = grava('textura', 'webp', b2.tobytes())
        MOD, TOPS, c = modelos(self)
        def _c(o):
            if isinstance(o, (list, tuple, np.ndarray)): return [_c(v) for v in o]
            if isinstance(o, (np.floating, float)): return round(float(o), 3)
            if isinstance(o, np.integer): return int(o)
            return o
        d = {'nome': self.nome, 'rect': [X0, Y0, X1, Y1], 'hm': f_h, 'tex': f_t, 'models': _c(MOD), 'trees': [], 'tops': _c(TOPS), 'c': _c(c)}
        d.update(extra or {})
        # (12.192) as árvores sorteadas no navegador não nascem dentro da água: máscara de 24x24 casas, 1 = pode
        if d.get('arv'):
            G = 24; Wr = self.WAT[Y0*2:Y1*2, X0*2:X1*2]
            if Wr.size and Wr.max() > 0.4:
                H_, W_ = Wr.shape; rows = []
                for gy in range(G):
                    bits = ''.join('0' if Wr[gy*H_//G:max((gy+1)*H_//G, gy*H_//G+1), gx*W_//G:max((gx+1)*W_//G, gx*W_//G+1)].max() > 0.4 else '1' for gx in range(G))
                    rows.append('%06x' % int(bits, 2))
                d['arvx'] = ''.join(rows)
        nome_json = self.slug.replace('-', '_')
        json.dump(d, open(os.path.join(self.src, 'perto_%s.json' % nome_json), 'w'), separators=(',', ':'))
        cv2.imwrite(os.path.join(self.src, '%s_prev.jpg' % nome_json), cv2.cvtColor((cv2.resize(out, (int(600*TW/max(TW, TH)), int(600*TH/max(TW, TH))))*255).astype(np.uint8), cv2.COLOR_RGB2BGR))
        print(f_h, len(b1), f_t, len(b2), 'modelos', len(MOD), 'grade', self.GW, self.GH, self.GW*self.GH)
        return d
