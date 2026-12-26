"""Acrescenta árvores do mapa de fora onde uma floresta cresceu no desenho (v12.86: Lórien maior), sem mexer nas
árvores que já existem (refazer todas mudaria a posição de todas as árvores do mapa, porque o sorteio é um só).
Uso: python3 tools/relevo/arvores_novas_florestas.py <pasta do desenho antigo> <pasta do desenho novo>
(as pastas com forest.npy, water.npy e col.npy de desenhar_terra_media.py)."""
import sys, os, re, json
import numpy as np, cv2
VELHO, NOVO = sys.argv[1], sys.argv[2]
IDX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
f0 = np.load(os.path.join(VELHO, 'forest.npy')); f1 = np.load(os.path.join(NOVO, 'forest.npy'))
W, H = 984, 877
f0 = cv2.resize(f0, (W, H), interpolation=cv2.INTER_AREA); f1 = cv2.resize(f1, (W, H), interpolation=cv2.INTER_AREA)
wat = cv2.resize(np.load(os.path.join(NOVO, 'water.npy')), (W, H), interpolation=cv2.INTER_AREA)
col = np.load(os.path.join(NOVO, 'col.npy'))
rng = np.random.default_rng(86)
novo = []
# mesma conta do assar_terra_media.py, só onde a floresta é nova
for x, y in rng.random((140000, 2)) * [W, H]:
    xi, yi = int(x), int(y)
    if f1[yi, xi] > 0.35 and f0[yi, xi] <= 0.35 and rng.random() < f1[yi, xi] ** 1.3 * 0.5 and wat[yi, xi] < 0.2:
        c = col[yi, xi] * [0.6, 0.7, 0.6]
        novo.append([round(float(x), 1), round(float(y), 1), round(float(c[0]), 2), round(float(c[1]), 2), round(float(c[2]), 2)])
s = open(IDX, encoding='utf-8').read()
a = s.index('<script id="atlas-v86-relevo">'); b = s.index('</script>', a); seg = s[a:b]
m = re.search(r'TREES=(\[\[.*?\]\])', seg)
T = json.loads(m.group(1)); n0 = len(T)
chave = {(t[0], t[1]) for t in T}
T += [t for t in novo if (t[0], t[1]) not in chave]
# as árvores da Floresta Dourada são mallorns: copa dourada, como as do lugar de perto
LOR = np.array([(0.482,0.432),(0.515,0.428),(0.534,0.448),(0.538,0.478),(0.522,0.494),(0.496,0.488),(0.484,0.465)]) * [W, H]
dentro = lambda x, y: cv2.pointPolygonTest(LOR.astype(np.float32).reshape(-1, 1, 2), (float(x), float(y)), True) > -3
for t in T:
    if 470 < t[0] < 535 and 370 < t[1] < 440 and dentro(t[0], t[1]):
        h = (int(t[0] * 7919 + t[1] * 104729) % 100) / 100.0
        t[2], t[3], t[4] = round(0.60 + 0.12 * h, 2), round(0.50 + 0.10 * h, 2), round(0.20 + 0.04 * h, 2)
seg = seg[:m.start(1)] + json.dumps(T, separators=(',', ':')) + seg[m.end(1):]
# no bosque miúdo de perto (mapa_limpo/arvores_perto2.py), copa dourada vira copa redonda: mallorn não é pinheiro
seg = seg.replace('if((h>>>3)%3)ring(xx,yy,z-0.02,z+0.95*sz,0.28*sz,0,5,c2)', 'if(t[2]<0.5&&(h>>>3)%3)ring(xx,yy,z-0.02,z+0.95*sz,0.28*sz,0,5,c2)')
s = s[:a] + seg + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('árvores do mapa de fora: %d -> %d' % (n0, len(T)))
