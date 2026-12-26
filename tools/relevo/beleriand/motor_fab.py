"""Ensina o motor do relevo (script atlas-v86-relevo) a montar um segundo mapa, sem mudar a Terra-média:
o corpo do motor vira uma fábrica, window.AtlasRelevoFab({HM,LM,TEX,MW,MH,...}), e window.AtlasRelevo
continua sendo a Terra-média de sempre. Roda mais de uma vez sem estragar (confere se já foi feito).
Uso: python3 motor_fab.py [index.html]"""
import sys, os
IDX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'index.html')
s = open(IDX, encoding='utf-8').read()
a = s.index('<script id="atlas-v86-relevo">'); b = s.index('</script>', a); e = s[a:b]
if 'AtlasRelevoFab' in e:
    print('motor já é fábrica'); sys.exit(0)
def rep(old, new, n=1):
    global e
    assert e.count(old) == n, (old[:80], e.count(old)); e = e.replace(old, new)
rep('const MW=984,MH=877,', 'const FAB=(HM,LM,TEX,TREES,OPT)=>{\nconst MW=OPT.MW,MH=OPT.MH,')
rep('vec2(984.0,877.0)', 'vec2(${MW}.0,${MH}.0)', 4)
rep("cv.id='m3Gl'", "cv.id=OPT.id||'m3Gl'")
rep("ok=false;document.dispatchEvent(new Event('atlas:relevo-perdido'))", "ok=false;if(OPT.me)document.dispatchEvent(new Event('atlas:relevo-perdido'));else if(OPT.perdido)OPT.perdido()")
rep("for(const d of (window.ATLAS_DETAILS||[]))", "for(const d of (OPT.details?OPT.details():(window.ATLAS_DETAILS||[])))")
rep("const FOGFIX=[[224,144,249,169]];", "const FOGFIX=OPT.me?[[224,144,249,169]]:[];")
rep("LAND.push([p[0],p[1],top*sc])};", "LAND.push([p[0],p[1],top*sc])};if(OPT.me){")
rep("  // árvores (buffer separado", "  }else if(OPT.models)OPT.models(P,{cyl,box,ring,tri,quad,g,land,M,mark:()=>{mark0=M.length}});\n  // árvores (buffer separado")
rep("const FW=hm.width,FH=hm.height;", "const FW=hm.width,FH=hm.height;if(OPT.matas)TREES=OPT.matas(px,FW,FH);")
assert e.rstrip().endswith('})();'), e[-60:]
k = e.rstrip().rfind('})();')
e = e[:k]+'};\nwindow.AtlasRelevoFab=o=>FAB(o.HM,o.LM,o.TEX,o.TREES||[],o);\nreturn FAB(HM,LM,TEX,TREES,{MW:984,MH:877,me:true});\n})();'+e[len(e.rstrip()):]
s = s[:a]+e+s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('motor virou fábrica')
