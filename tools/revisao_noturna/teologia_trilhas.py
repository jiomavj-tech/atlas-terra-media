#!/usr/bin/env python3
"""Trilhas de estudo da Fé: painel independente; não muda render/open/showStudy.
Uso: python tools/revisao_noturna/teologia_trilhas.py [index.html]
"""
from pathlib import Path
import json,re,sys
ROOT=Path(__file__).resolve().parents[2]
FILE=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'index.html'
here=Path(__file__).parent

def once(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:100])
    return s.replace(a,b,1)
def main():
    text=FILE.read_text(encoding='utf-8')
    a=text.index('<script id="atlas-fe-script">')
    b=text.index('</script>',a)
    seg=text[a:b]
    m=re.search(r'const DATA\s*=\s*',seg)
    data=json.JSONDecoder().raw_decode(seg[m.end():])[0]
    ids={r[0] for r in data}
    tracks=json.loads((here/'teologia_trilhas.json').read_text(encoding='utf-8'))
    assert len({t['id'] for t in tracks})==len(tracks) and tracks
    covered=set()
    for t in tracks:
        keys=t['ids']
        assert len(keys)==len(set(keys)) and set(keys)<=ids,(t['id'],set(keys)-ids)
        covered.update(keys)
        assert keys and all(t[k].strip() for k in ('id','title','group','description','guide'))
        assert all(len(x)==2 and x[1].startswith('https://') for x in t['references'])
    assert covered==ids,('fichas sem trilha',ids-covered)
    markup=(here/'teologia_trilhas.html').read_text(encoding='utf-8').rstrip()
    style=(here/'teologia_trilhas.css').read_text(encoding='utf-8')
    script=(here/'teologia_trilhas.js').read_text(encoding='utf-8')
    script=once(script,'__TRILHAS_JSON__',json.dumps(tracks,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
    newstyle='<style id="atlas-fe-trilhas-css">\n'+style+'</style>\n'
    newscript='<script id="atlas-fe-trilhas-script">\n'+script+'</script>\n'
    if 'id="atlasFeTrailPanel"' in text:
        text,n=re.subn(r'<details id="atlasFeTrailPanel">.*?</details>\n?',lambda _:markup+'\n',text,flags=re.S)
        assert n==1
        text,n=re.subn(r'<style id="atlas-fe-trilhas-css">.*?</style>\n?',lambda _:newstyle,text,flags=re.S)
        assert n==1
        text,n=re.subn(r'<script id="atlas-fe-trilhas-script">.*?</script>\n?',lambda _:newscript,text,flags=re.S)
        assert n==1
    else:
        text=once(text,'<div id="afIndexPanel">','<div id="afIndexPanel">'+markup+'\n')
        text=once(text,'</head>',newstyle+'</head>')
        a=text.index('<script id="atlas-fe-script">')
        b=text.index('</script>',a)+len('</script>')
        text=text[:b]+'\n'+newscript+text[b:]
    if text!=FILE.read_text(encoding='utf-8'):FILE.write_text(text,encoding='utf-8')
    print(f'{len(tracks)} trilhas; {len(covered)} estudos cobertos; {sum(len(t["ids"]) for t in tracks)} etapas; sem alteração na leitura e seu progresso.')
if __name__=='__main__':main()

