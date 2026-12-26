"""Validação de segurança editorial dos lotes noturnos contra o commit-base."""
import re, subprocess, sys, json
from pathlib import Path
base=sys.argv[1] if len(sys.argv)>1 else "HEAD"
ant=subprocess.check_output(["git","show",base+":index.html"]).decode()
novo=Path("index.html").read_text()
for pattern in (r'data:image/[^"\s]+',r'imagens/(?:relevo|retratos)/[^"\s]+'):
    assert re.findall(pattern,ant)==re.findall(pattern,novo),f"Imagens foram alteradas: {pattern}"
# Private files must not enter the website or its published content.
for private in ('chatgpt.com/library?file_id=','libfile_'):
    assert novo.count(private)<=ant.count(private),f"Referência privada: {private}"
def section_ids(s):
    return set(re.findall(r'<section[^>]+id="([^"]+)"',s))
assert section_ids(ant)<=section_ids(novo), "Uma seção anterior sumiu"
def faith(s):
    b=s.index('id="atlas-fe-script"')
    m=re.search(r'const DATA=(\[\[.*?\]\]);',s[b:],re.S)
    if not m:raise ValueError('Base de estudos não localizada')
    return json.loads(m.group(1))
old=faith(ant); new=faith(novo)
assert {r[0] for r in old}<={r[0] for r in new}, "Ficha de Fé removida"
assert len({r[0] for r in new})==len(new), "IDs de Fé duplicados"
ver=re.search(r"window\.ATLAS_VERSAO='([^']+)'",novo)[1]
assert json.loads(Path('versao.json').read_text())['versao']==ver,"Versões divergentes"
print(f"OK: {len(old)} → {len(new)} estudos de Fé; {len(section_ids(ant))} seções preservadas; imagens idênticas; versão {ver}.")
