"""Só para medir (não vai para o app): quanto a abertura ganharia se as partes
pesadas não fossem montadas na abertura. Gera uma cópia do index.html com os
retratos, as regiões 3D, o relevo, as línguas e a Fé desligados e mede as duas."""
import re, subprocess, sys
from pathlib import Path
h = Path('index.html').read_text(encoding='utf-8')
ids = ['atlas-v50-characters-script', 'atlas-v86-relevo', 'atlas-linguas-script', 'atlas-fe-script']
n = 0
for i in ids:
    old = f'<script id="{i}">'
    if old in h:
        h = h.replace(old, f'<script id="{i}" type="text/plain">', 1); n += 1
h, k = re.subn(r'<script id="(atlas-detail-[^"]+)">', r'<script id="\1" type="text/plain">', h)
Path('/tmp/variante.html').write_text(h, encoding='utf-8')
print(f'desligados: {n} scripts pesados + {k} regiões 3D')
print('ORIGINAL:'); subprocess.run([sys.executable, 'tools/medir_abertura.py', 'index.html'])
print('SEM AS PARTES PESADAS:'); subprocess.run([sys.executable, 'tools/medir_abertura.py', '/tmp/variante.html'])
