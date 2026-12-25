"""Embute no index.html o globo de Arda gerado por desenhar_arda.py (textura arda_eq.webp e relevo arda_h.png).
Uso: rode desenhar_arda.py numa pasta e depois  python tools/relevo/embutir_arda.py <pasta>"""
import base64, os, re, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INDEX = os.path.join(REPO, 'index.html')
pasta = sys.argv[1]
s = open(INDEX, encoding='utf-8').read()
a = s.index('id="atlas-arda-script"'); b = s.index('</script>', a)
seg = s[a:b]
d = lambda f, t: 'data:image/' + t + ';base64,' + base64.b64encode(open(os.path.join(pasta, f), 'rb').read()).decode()
n1 = len(re.findall(r"TEX='data:image/webp;base64,[A-Za-z0-9+/=]+'", seg)); n2 = len(re.findall(r"HGT='data:image/png;base64,[A-Za-z0-9+/=]+'", seg))
assert n1 == 1 and n2 == 1, (n1, n2)
seg = re.sub(r"TEX='data:image/webp;base64,[A-Za-z0-9+/=]+'", lambda m: "TEX='" + d('arda_eq.webp', 'webp') + "'", seg)
seg = re.sub(r"HGT='data:image/png;base64,[A-Za-z0-9+/=]+'", lambda m: "HGT='" + d('arda_h.png', 'png') + "'", seg)
s = s[:a] + seg + s[b:]
open(INDEX, 'w', encoding='utf-8').write(s)
print('globo de Arda embutido; index.html %.2f MB' % (len(s.encode()) / 1e6))
