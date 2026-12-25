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
print('ORIGINAL:'); sys.stdout.flush(); subprocess.run([sys.executable, 'tools/medir_abertura.py', 'index.html'])
print('SEM AS PARTES PESADAS:'); sys.stdout.flush(); subprocess.run([sys.executable, 'tools/medir_abertura.py', '/tmp/variante.html'])

# Caminho B (imagens fora do arquivo): troca cada imagem embutida por um texto curto, só para medir
h2 = re.sub(r'data:image/(webp|png);base64,[A-Za-z0-9+/=]+', 'retratos/x.webp', Path('index.html').read_text(encoding='utf-8'))
Path('/tmp/sem_imagens.html').write_text(h2, encoding='utf-8')
print(f'SEM AS IMAGENS EMBUTIDAS ({len(h2.encode())/1e6:.1f} MB):'); sys.stdout.flush()
subprocess.run([sys.executable, 'tools/medir_abertura.py', '/tmp/sem_imagens.html'])
