"""Verificação de integridade para a entrega linguística: só módulos autorizados."""
from pathlib import Path
import re
import subprocess
import sys

p=Path('index.html')
new=p.read_bytes()
old=subprocess.check_output(['git','show','HEAD:index.html'])
# Os módulos linguísticos podem evoluir; todo o restante deve permanecer idêntico.
modules=['atlas-linguas-script','atlas-lexico-dados','atlas-lexico-script','atlas-tengwar-script','atlas-tengwar-motor']
def strip(s):
    for name in modules:
        pattern=rb'<script\b[^>]*\bid="'+name.encode()+rb'"[^>]*>.*?</script>'
        s,n=re.subn(pattern,b'',s,flags=re.S)
        assert n==1,(name,n)
    return s
assert strip(new)==strip(old), 'Alteração fora dos módulos linguísticos autorizados'
assert re.findall(rb'data:image/[^"\s]+',new)==re.findall(rb'data:image/[^"\s]+',old), 'Imagens alteradas'
before,after=sys.argv[1:]
a=f"window.ATLAS_VERSAO='{before}'".encode()
b=f"window.ATLAS_VERSAO='{after}'".encode()
assert new.count(a)==1,(before,after)
p.write_bytes(new.replace(a,b,1))
Path('versao.json').write_text('{"versao":"'+after+'"}\n')
print('OK — Atlas preservado byte a byte fora dos módulos de línguas; imagens intactas.')
