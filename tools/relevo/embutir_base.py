"""Põe no index.html a altura (HM) e a luz (LM) do mapa de fundo do 3D, a partir de height_hi.png e light_hi.png
gerados por desenhar_terra_media.py + assar_terra_media.py (pasta /tmp/claude-0/me/). A textura (TEX) fica como está.
Uso: python3 tools/relevo/embutir_base.py [pasta]"""
import base64, re, sys, os
ME = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/me/'
AQUI = os.path.dirname(os.path.abspath(__file__))
IDX = os.path.join(AQUI, '..', '..', 'index.html')
s = open(IDX, encoding='utf-8').read()
a = s.find('<script id="atlas-v86-relevo">'); b = s.find('</script>', a)
eng = s[a:b]
for nome, arq in (('HM', 'height_hi.png'), ('LM', 'light_hi.png')):
    novo = base64.b64encode(open(os.path.join(ME, arq), 'rb').read()).decode()
    eng, n = re.subn(nome + r"='data:image/png;base64,[A-Za-z0-9+/=]+'", lambda m: nome + "='data:image/png;base64," + novo + "'", eng, count=1)
    assert n == 1, nome
s = s[:a] + eng + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('index.html: %.2f MB' % (len(s.encode()) / 1e6))
