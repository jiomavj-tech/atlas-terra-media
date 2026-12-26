"""Mapa 3D: o mesmo desenho de longe e de perto (12.103).
Antes, um lugar com relevo de perto (Montanha da Perdição, Barad-dûr, Minas Tirith, Gondolin...) tinha dois desenhos: de longe
um modelo simples (por exemplo, o Orodruin como um cone escuro com a ponta laranja) e, ao chegar perto, o relevo de perto com
outro desenho. Agora o modelo simples não é mais desenhado onde existe relevo de perto, e o relevo de perto é carregado de mais
longe (até a câmera a 900 unidades, antes 450), então o lugar aparece sempre com o mesmo desenho, só que menor de longe.
Continuam no máximo 4 lugares de perto na placa de vídeo ao mesmo tempo. Roda de novo sem estragar.
Uso: python3 tools/relevo/desenho_unico.py"""
import os
IDX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'index.html')
s = open(IDX, encoding='utf-8').read()
a = s.index('<script id="atlas-v86-relevo">'); b = s.index('</script>', a); e = s[a:b]
R = [("const land=(k,top,sc=SC)=>{const p=P[k];if(!p)return;if(inDet(p[0],p[1])){M.length=mark0;return}",
      "const land=(k,top,sc=SC)=>{const p=P[k];if(!p)return;if(DEFS.some(D=>p[0]>D.x0&&p[0]<D.x1&&p[1]>D.y0&&p[1]<D.y1)){M.length=mark0;return}"),
     ("function wantDets(cam,k){if(k.dist>450)return [];const r=Math.max(20,k.dist*0.5);",
      "function wantDets(cam,k){if(k.dist>900)return [];const r=Math.max(20,k.dist*0.6);")]
for old, new in R:
    if new in e: continue
    assert e.count(old) == 1, old[:60]; e = e.replace(old, new)
s = s[:a]+e+s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('mapa 3D: um desenho só por lugar')
