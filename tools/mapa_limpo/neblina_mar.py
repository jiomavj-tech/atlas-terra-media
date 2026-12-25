"""v12.69: sem neblina de vale sobre o mar aberto e as costas baixas. Com a água no nível das margens, a névoa calculada
pelo relevo enchia o Golfo do Lûn e subia pelas encostas da costa como uma cortina riscada (Portos Cinzentos).
Agora a névoa some onde o chão está no nível do mar e vai aparecendo nos primeiros 0,012 de altura.
Uso: python3 tools/mapa_limpo/neblina_mar.py"""
import os
IDX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html')
s = open(IDX, encoding='utf-8').read()
a = s.find('<script id="atlas-v86-relevo">'); b = s.find('</script>', a); eng = s[a:b]
old = 'd[i]=Math.max(0,a[i]-hh[i]);if(d[i]>mx)mx=d[i]}'
new = 'd[i]=Math.max(0,a[i]-hh[i])*Math.min(1,Math.max(0,hh[i]/(0.012*HS)));if(d[i]>mx)mx=d[i]}'
assert eng.count(old) == 1, eng.count(old)
s = s[:a] + eng.replace(old, new) + s[b:]
open(IDX, 'w', encoding='utf-8').write(s)
print('neblina: fora do mar')
