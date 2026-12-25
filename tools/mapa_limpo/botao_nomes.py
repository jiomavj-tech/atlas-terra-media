"""v12.65: botão para esconder e mostrar os nomes do Mapa 3D (pedido do usuário: ver o relevo sem os nomes na frente).
Fica na coluna de botões do mapa, guarda a escolha no aparelho. Uma vez só."""
import os
INDEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(INDEX, encoding='utf-8').read()
assert 'id="m3Nomes"' not in s, 'já integrado'
a = '<button type="button" id="m3Compass" aria-label="Apontar para o norte"><span>🧭</span></button>'
assert s.count(a) == 1
s = s.replace(a, '<button type="button" id="m3Nomes" aria-pressed="true" aria-label="Esconder ou mostrar os nomes dos lugares">🏷️</button>' + a)
css = ('<style id="atlas-m3-nomes-css">#m3Stage.m3-sem-nomes .m3-pin{display:none}'
       '#m3Nomes[aria-pressed="false"]{opacity:.55;text-decoration:line-through}</style>')
js = ('<script id="atlas-m3-nomes">(()=>{const b=document.getElementById("m3Nomes"),st=document.getElementById("m3Stage");'
      'if(!b||!st)return;const K="atlas-m3-nomes";'
      'const pôr=on=>{st.classList.toggle("m3-sem-nomes",!on);b.setAttribute("aria-pressed",on?"true":"false");'
      'b.title=on?"Esconder os nomes":"Mostrar os nomes";try{localStorage.setItem(K,on?"1":"0")}catch(e){}};'
      'let on=true;try{on=localStorage.getItem(K)!=="0"}catch(e){}pôr(on);'
      'b.addEventListener("click",e=>{e.stopPropagation();pôr(b.getAttribute("aria-pressed")!=="true")})})();</script>')
k = '<p class="m3-help" id="m3Help">'
assert s.count(k) == 1
s = s.replace(k, css + js + k)
open(INDEX, 'w', encoding='utf-8').write(s)
print('botão dos nomes no mapa')
