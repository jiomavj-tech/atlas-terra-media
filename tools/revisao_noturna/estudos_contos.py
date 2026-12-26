#!/usr/bin/env python3
"""Qualifica 20 fichas de Contos Inacabados, com referência aos 14 capítulos."""
from pathlib import Path
import json,re
P=Path(__file__).resolve().parents[2]/'index.html'
S=P.read_text(encoding='utf-8')
SCRIPT='<script id="atlas-contos-inacabados-v85">'
a=S.index(SCRIPT);b=S.index('</script>',a)
part=S[a:b]
start=part.index('const data=')+len('const data=')
end=part.index(';const root=',start)
data=json.loads(part[start:end])
assert len(data)==20
# Parte/capítulo, localização interna e URL de consulta bibliográfica secundária.
# A apresentação do próprio editor, disponível em Tolkien Estate, vem na nota
# geral do módulo. Nenhuma reprodução dos textos do livro é feita.
meta=[
 ('I, cap. 1','Of_Tuor_and_his_Coming_to_Gondolin','O relato tardio chega à entrada de Gondolin; não é uma narrativa integral da queda da cidade. Compare O Silmarillion, Quenta Silmarillion, cap. 23.'),
 ('I, cap. 1','Of_Tuor_and_his_Coming_to_Gondolin','Episódio da passagem de Cirith Ninniach, cujo nome é glosado como Rainbow Cleft; não significa fenda de gelo. Consulte Eldamo para a nota linguística.'),
 ('I, cap. 2','Narn_i_H%C3%AEn_H%C3%BArin','O texto tem lacunas e notas editoriais. Compare o cap. 21 de Quenta Silmarillion e a edição independente Os Filhos de Húrin, sem fundir as redações.'),
 ('I, cap. 2','Narn_i_H%C3%AEn_H%C3%BArin','Localize os episódios dos proscritos, de Beleg e Mîm e as notas editoriais do Narn; a sequência textual não é uma versão independente completa.'),
 ('I, cap. 2','Narn_i_H%C3%AEn_H%C3%BArin','Observe as passagens e lacunas do relato sobre Nargothrond; confronte a edição independente Os Filhos de Húrin e a versão resumida em O Silmarillion.'),
 ('II, cap. 1','A_Description_of_the_Island_of_N%C3%BAmenor','Descrição da geografia, regiões, fauna e flora da ilha. A escala e os detalhes de reconstruções cartográficas modernas não são equivalentes ao desenho e ao texto originais.'),
 ('II, cap. 2','Aldarion_and_Erendis%3A_The_Mariner%27s_Wife','Narrativa principal e notas editoriais: o desenvolvimento da história não está completo. Separe as cenas narradas dos apontamentos sobre o enredo.'),
 ('II, cap. 2','Aldarion_and_Erendis%3A_The_Mariner%27s_Wife','Consulte a narrativa e as notas sobre viagens, portos e vínculos de Aldarion com a Terra-média; para sucessão e datas, confronte também a Linhagem de Elros (II, cap. 3).'),
 ('II, cap. 3','The_Line_of_Elros%3A_Kings_of_N%C3%BAmenor','Registro de governantes e dados dinásticos, não narrativa contínua. Compare O Senhor dos Anéis, Apêndices A e B, e observe notas relativas à sucessão.'),
 ('II, cap. 4','The_History_of_Galadriel_and_Celeborn','Coletânea de textos com concepções diferentes. As versões sobre origem de Celeborn, saída de Aman e trajetórias do casal precisam ser distinguidas pelo editor e pelo texto específico.'),
 ('II, cap. 4','The_History_of_Galadriel_and_Celeborn','O material sobre Eregion e Celebrimbor deve ser lido juntamente com as notas e apêndices do capítulo; não trate as versões como uma biografia única.'),
 ('II, cap. 2','Aldarion_and_Erendis%3A_The_Mariner%27s_Wife','Confronte as notas sobre navegações e Vinyalondë/Lond Daer com o material sobre portos e florestas no apêndice de II, cap. 4. Não confunda nomes e fases históricas.'),
 ('III, cap. 1','The_Disaster_of_the_Gladden_Fields','Compare a narrativa detalhada com O Senhor dos Anéis, Apêndice B; as circunstâncias e datas devem respeitar as notas de Christopher Tolkien.'),
 ('III, cap. 2','Cirion_and_Eorl_and_the_Friendship_of_Gondor_and_Rohan','Inclui a história dos Nortistas, a cavalgada de Eorl, o juramento e a tradição de Isildur. Compare o Apêndice A, seção II de O Senhor dos Anéis.'),
 ('III, cap. 3','The_Quest_of_Erebor','Relatos de Gandalf e variantes editoriais. Não confunda a perspectiva retrospectiva com o ponto de vista de O Hobbit; confira o apêndice do capítulo.'),
 ('III, cap. 4','The_Hunt_for_the_Ring','Há versões alternativas e notas sobre eventos prévios à narrativa. Para ordenar os acontecimentos, confronte Livro I e Apêndice B de O Senhor dos Anéis.'),
 ('III, cap. 5','The_Battles_of_the_Fords_of_Isen','O relato complementa O Senhor dos Anéis, Livro III, e tem apêndice contextual sobre Rohan. Compare datas e preserve os detalhes que não aparecem no romance.'),
 ('IV, cap. 1','The_Dr%C3%BAedain','Ensaio extraído de trabalho mais amplo sobre Anões e Homens; inclui relato da pedra fiel e notas. Compare O Senhor dos Anéis, Livro V, e História da Terra-média, vol. XII. A página de consulta é incompleta.'),
 ('IV, cap. 2','The_Istari','Conjunto de manuscritos e comentários, não texto único. As identidades e o destino dos Magos Azuis variam conforme a fase; não una as versões.'),
 ('IV, cap. 3','The_Palant%C3%ADri','Ensaio sobre funcionamento e limites das pedras videntes; compare O Senhor dos Anéis, Livro III, cap. 11, e Livro V. A ficha externa do capítulo é breve.'),
]
base='https://tolkiengateway.net/wiki/'
for d,(loc,slug,nota) in zip(data,meta):
 d.update(parte=loc,fonte=base+slug,nota=nota)
 if d['title'] in ['O caminho pela fenda de gelo','O caminho por Cirith Ninniach']:
    d.update(title='O caminho por Cirith Ninniach',summary='Tuor percorre a passagem de Cirith Ninniach rumo à costa. O nome é associado à fenda do arco-íris, não ao gelo.',extra='https://www.eldamo.org/content/words/word-846535513.html')
 # O texto de Galadriel é capítulo IV da parte II. O relato paralelo sobre
 # florestas está no apêndice D (sobre o porto de Lond Daer).
 if d['title']=='Lond Daer e as florestas':
    d['extra']=base+'The_History_of_Galadriel_and_Celeborn'
 if d['title']=='Galadriel e Celeborn':
    d['extra']='https://www.valinor.com.br/76549'
 if d['title']=='Os palantíri':
    d['extra']=base+'Palant%C3%ADri'
part=part[:start]+json.dumps(data,ensure_ascii=False,separators=(',',':'))+part[end:]
def change(old,new):
 global part
 if new in part:return
 assert part.count(old)==1,old
 part=part.replace(old,new,1)
change("x.summary,...x.people,...x.places,x.status", "x.summary,...x.people,...x.places,x.status,x.parte,x.nota")
change("x.era+' · '+x.chapter", "x.era+' · Parte '+x.parte+' · '+x.chapter")
change("card.append(rel);grid.append(card)", """card.append(rel);const ref=el('div');ref.className='ci-referencias';ref.append(el('p','Nota de leitura: '+x.nota));const link=el('a','Consulta do capítulo · wiki ↗');link.href=x.fonte;link.target='_blank';link.rel='noopener noreferrer';ref.append(link);if(x.extra){const ex=el('a','Consulta complementar ↗');ex.href=x.extra;ex.target='_blank';ex.rel='noopener noreferrer';ref.append(ex)}card.append(ref);grid.append(card)""")
change("const found=[...names].find(n=>norm(n)===norm(name)||norm(n).startsWith(norm(name)+' '));", """const aliases={'túrin':'Túrin Turambar','morwen':'Morwen Eledhwen','nienor':'Nienor Níniel','beleg':'Beleg Cúthalion','elros':'Elros Tar-Minyatur','bilbo':'Bilbo Bolseiro','frodo':'Frodo Bolseiro','thorin':'Thorin Escudo de Carvalho','denethor':'Denethor II','aragorn':'Aragorn II'};const found=[...names].find(n=>norm(n)===norm(name))||aliases[name.toLowerCase()];""")
S=S[:a]+part+S[b:]
mark='<!-- ATLAS-CONTOS-REFERENCIAS-NOTURNAS -->'
if mark not in S:
 target='<div class="ci-toolbar"><input id="ciSearch"'
 assert S.count(target)==1
 block=mark+"""<style id="atlas-contos-referencias-css">#atlas-contos-inacabados .ci-referencias{margin-top:10px;border-top:1px solid #526e59;padding-top:8px;overflow-wrap:anywhere}#atlas-contos-inacabados .ci-referencias p{font-size:.9em;line-height:1.5}#atlas-contos-inacabados .ci-referencias a{display:block;color:#f0d18d;text-decoration:underline;margin:7px 0}</style>
<p><b>Cobertura:</b> 20 fichas organizadas pelos 14 capítulos das quatro partes; algumas fichas tratam episódios do mesmo capítulo. A numeração e o título permitem localizar o trecho em diferentes edições. Consulte também a <a href="https://www.tolkienestate.com/writing/christopher-tolkien-unfinished-tales-of-numenor-and-middle-earth/" target="_blank" rel="noopener noreferrer">apresentação de Christopher Tolkien sobre a obra (Tolkien Estate)</a>, documento editorial publicado em 1980. As páginas de consulta externa são fontes secundárias, não versões integrais da obra, e podem trazer spoilers.</p>
"""
 S=S.replace(target,block+target,1)
P.write_text(S,encoding='utf-8')
assert len({d['parte'] for d in data})==14
print('Contos Inacabados: 20 fichas, 14 capítulos, 20 referências temáticas, 4 complementares e apresentação oficial do editor.')
