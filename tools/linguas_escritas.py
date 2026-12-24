"""Amplia os transcritores, sem alterar os dados de outras seções."""
from pathlib import Path
p=Path('index.html')
b=p.read_bytes()
if b'const CIRTH_MODES=' in b:
    print('Escritas já integradas.')
    raise SystemExit(0)
a=b.index(b'<script id="atlas-linguas-script">')
z=b.index(b'</script>',a)+len(b'</script>')
f=b[a:z].decode('utf-8')
def one(old,new):
    global f
    assert f.count(old)==1,(old[:100],f.count(old))
    f=f.replace(old,new,1)
one('function cirth(text){let input=',"function cirth(text,map=CIRTH){const keys=Object.keys(map).sort((a,b)=>b.length-a.length);let input=")
one('const k=cirthKeys.find(k=>input.startsWith(k,i));if(k){result.push(String(CIRTH[k]));','const k=keys.find(k=>input.startsWith(k,i));if(k){result.push(String(map[k]));')
one("let current='Línguas';",Path('tools/cirth/modos.js').read_text()+"\nlet current='Línguas';")
start=f.index("const a=entry('Cirth — Angerthas Moria'")
end=f.index("const t=entry('Tengwar — sinais de Fëanor'",start)
f=f[:start]+'cirthModePanel();\n'+f[end:]
# Sarati integrated separately when documented data is available.
language=b[:a]+f.encode()+b[z:]
assert language[:a]==b[:a] and language[a+len(f.encode()):]==b[z:]
a=language.index(b'<script id="atlas-tengwar-script">')
z=language.index(b'</script>',a)+len(b'</script>')
f=language[a:z].decode()
one("const res=node('div','',a);",Path('tools/tengwar/opcoes.js').read_text()+"\n  const res=node('div','',a);")
one("r=window.AtlasTengwar.transcrever(inp.value,modo,lingua?{language:lingua}:{})","const op=lingua?{language:lingua}:{};if(modo==='general-use'&&lingua!=='black-speech')Object.entries(avancadas).forEach(([key,c])=>op[key]=c.checked);r=window.AtlasTengwar.transcrever(inp.value,modo,op)")
one("inp.addEventListener('input',go);sel.addEventListener('change',go);go();","function syncOptions(){variants.hidden=sel.value.split('|')[0]!=='general-use'||sel.value.includes('black-speech');go()}inp.addEventListener('input',go);sel.addEventListener('change',syncOptions);syncOptions();")
p.write_bytes(language[:a]+f.encode()+language[z:])
print('Cirth ampliado para Moria, Daeron e Erebor; variantes gráficas Tengwar integradas.')
