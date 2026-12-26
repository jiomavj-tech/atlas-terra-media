"""Põe Beleriand no index.html: os dados dos lugares, o visualizador, o estilo e o botão no mapa 3D.
Roda de novo sem duplicar (troca os blocos que já existem).
Uso: python3 integrar_beleriand.py <arquivos.json do assar_beleriand.py> [index.html]"""
import sys, os, json
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from lugares import P, MW, MH
from fichas import F, CAPS, EXTRA_P
ARQ = json.load(open(sys.argv[1]))
IDX = sys.argv[2] if len(sys.argv) > 2 else os.path.join(AQUI, '..', '..', '..', 'index.html')
s = open(IDX, encoding='utf-8').read()
POS = dict(P); POS.update(EXTRA_P)
lug = [{'k': k, 'nome': n, 'outros': o, 'tipo': t, 'n': nv, 'txt': tx, 'caps': c, 'u': round(POS[k][0], 4), 'v': round(POS[k][1], 4)} for k, n, o, t, nv, tx, c in F]
dados = {'MW': MW, 'MH': MH, 'arquivos': ARQ, 'caps': {str(k): v for k, v in CAPS.items()}, 'lugares': lug}
js = open(os.path.join(AQUI, 'beleriand.js'), encoding='utf-8').read()
css = open(os.path.join(AQUI, 'beleriand.css'), encoding='utf-8').read()
bloco = ('<style id="atlas-beleriand-css">\n' + css + '</style>\n'
         '<script id="atlas-beleriand-dados">window.ATLAS_BELERIAND=' + json.dumps(dados, ensure_ascii=False, separators=(',', ':')) + ';</script>\n'
         '<script id="atlas-beleriand-script">\n' + js + '</script>\n')
if '<style id="atlas-beleriand-css">' in s:
    a = s.index('<style id="atlas-beleriand-css">'); b = s.index('</script>', s.index('<script id="atlas-beleriand-script">'))+len('</script>\n')
    s = s[:a]+bloco+s[b:]
else:
    k = s.index('<script id="atlas-dias-dados">'); s = s[:k]+bloco+s[k:]
BT = '<button type="button" id="m3BtnBeleriand" title="Beleriand da Primeira Era, de O Silmarillion">🌊 Beleriand</button>'
if 'id="m3BtnBeleriand"' not in s:
    old = '<button type="button" id="m3BtnArda">🌐 Ver Arda</button>'
    assert s.count(old) == 1; s = s.replace(old, old+BT)
open(IDX, 'w', encoding='utf-8').write(s)
print('Beleriand integrado: %d lugares; index.html %.2f MB' % (len(lug), len(s.encode())/1e6))
