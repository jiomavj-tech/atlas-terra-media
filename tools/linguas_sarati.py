"""Incorpora os arquivos originais de Sarati Eldamar v2, com documentação íntegra."""
from pathlib import Path
import zipfile,base64,hashlib,sys,io
path=Path('index.html')
html=path.read_bytes()
if b'const SARATI_FONT=' in html:
    print('Sarati já integrado.')
    raise SystemExit(0)
archive=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(archive).hexdigest()=='59130f510777446a183bbd527be467d68594d51631a8688126ef24058f2873cf','Arquivo original diferente do verificado'
with zipfile.ZipFile(io.BytesIO(archive)) as z:
    font=z.read('saraelb_.ttf')
    assert hashlib.sha256(font).hexdigest()=='6e7aae7719465c9f39c89f6f35e4490ec8bd6d3e13741d7c92c867876ee51e0d'
    sem=z.read('sarael__.ttf')
    assert hashlib.sha256(z.read('saratieldamar.pdf')).hexdigest()=='b92f6324387324da46c799624587f9baa18d66d2a43bf8ceb5c3473a1451b751'
script=Path('tools/sarati/painel.js').read_text()
script=script.replace('__SARATI_FONT__',base64.b64encode(font).decode()).replace('__SARATI_FONT_SEM__',base64.b64encode(sem).decode()).replace('__SARATI_ZIP__',base64.b64encode(archive).decode())
a=html.index(b'<script id="atlas-linguas-script">');z=html.index(b'</script>',a)+len(b'</script>')
s=html[a:z].decode()
marker="let current='Línguas';"
assert s.count(marker)==1
s=s.replace(marker,script+'\n'+marker,1)
old="const sr=entry('Sarati',['Escrita de Rúmil. Quadro e transcrição interna pendentes.']);const ref=node('a','Consultar Amanyë Tenceli — Sarati',sr);ref.href='https://at.boktypografen.se/sarati.htm';ref.target='_blank';ref.rel='noopener noreferrer';"
assert s.count(old)==1
s=s.replace(old,'saratiPanel();',1)
path.write_bytes(html[:a]+s.encode()+html[z:])
print('Sarati histórico integrado; ZIP original completo incluído para distribuição.')
