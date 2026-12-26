"""Água dos lugares de perto igual à do mapa de fora (12.12x). No motor do relevo, o lugar de perto descobria a água
só pela cor da textura (azul mais forte que vermelho e verde), e o mar cinza-azulado do mapa de fora ficava meio
"água", meio "terra": o brilho e o reflexo saíam diferentes e o retângulo aparecia no mar. Agora, onde o mapa de fora
tem água (canal azul da luz) e a textura de perto é azulada, conta como água inteira, como fora.
Uso: python3 agua_detalhe.py [index.html] (roda de novo sem mudar nada)"""
import sys
IDX = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(IDX, encoding='utf-8').read()
A = 'wat=smoothstep(0.02,0.12,col.b-max(col.r,col.g)*0.95);'
B = 'wat=max(smoothstep(0.02,0.12,col.b-max(col.r,col.g)*0.95),texture2D(tLight,mu).b*smoothstep(-0.04,0.04,col.b-max(col.r,col.g)*0.95));'
if B in s: print('já estava'); sys.exit(0)
assert s.count(A) == 1, 'trecho do motor não encontrado'
open(IDX, 'w', encoding='utf-8').write(s.replace(A, B)); print('água dos lugares de perto ligada ao mapa de fora')
