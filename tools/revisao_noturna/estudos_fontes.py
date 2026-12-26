#!/usr/bin/env python3
"""Melhora a biblioteca original de referências: links temáticos e navegação real."""
from pathlib import Path
import json
P=Path(__file__).resolve().parents[2]/'index.html'
S=P.read_text(encoding='utf-8')
# Links observados na consulta pública de 25/12/2026. A enciclopédia
# colaborativa é secundária, não substitui a obra literária.
links={
 'A criação de Arda':['Ainulindal%C3%AB','Eru Ilúvatar'],
 'As Árvores de Valinor':['Two_Trees_of_Valinor','Valinor'],
 'Fëanor e os Silmarils':['Silmarils','Fëanor'],
 'Beren e Lúthien':['Of_Beren_and_Luthien','Beren'],
 'A linhagem de Húrin':['Children_of_H%C3%BArin','Húrin'],
 'A queda de Númenor':['Akallab%C3%AAth','Númenor'],
 'Os Anéis de Poder':['Rings_of_Power','Sauron'],
 'A linhagem de Durin':['Kings_of_Durin%E2%80%99s_Folk','Durin'],
 'Os reis de Gondor e Arnor':['King_of_Gondor','Aragorn','King_of_Arnor'],
 'A jornada de Bilbo':['Quest_of_erebor','Bilbo'],
 'A Guerra do Anel':['War_of_the_Ring','Frodo'],
 'Cronologia das Eras':['Appendix_B','cronologia'],
}
marker='const search=document.getElementById(\'sourceSearch\'),era=document.getElementById(\'sourceEra\')'
insert='const atlasSourceLinks='+json.dumps(links,ensure_ascii=False,separators=(',',':'))+';\n'
if 'const atlasSourceLinks=' not in S:
    assert S.count(marker)==1
    S=S.replace(marker,insert+marker,1)
def change(old,new):
    global S
    if new in S:
        assert S.count(new)==1,new[:100]
    else:
        assert S.count(old)==1,old[:100]
        S=S.replace(old,new,1)
change("book:'O Silmarillion — Quenta Silmarillion, capítulos iniciais'", "book:'O Silmarillion — Quenta Silmarillion, caps. 1, 8 e 11'")
change("description:'Da Vila dos Hobbits à Montanha Solitária, com Thorin e sua companhia.'","description:'De Bolsão à Montanha Solitária, com Thorin e sua companhia.'")
change("const btn=document.createElement('button');btn.textContent='Explorar na Teia Viva';btn.addEventListener('click',()=>{const inp=document.getElementById('neuralSearch');if(inp){inp.value=item.terms.split(' ')[0];inp.dispatchEvent(new Event('input',{bubbles:true}));document.getElementById('teia-viva')?.scrollIntoView({behavior:'smooth'});}});actions.append(link,btn);",
"""const topic=atlasSourceLinks[item.title];
const btn=document.createElement('button'),isTimeline=topic&&topic[1]==='cronologia';btn.type='button';btn.textContent=isTimeline?'Abrir História (spoilers)':'Abrir Teia (spoilers)';
btn.addEventListener('click',()=>{const id=isTimeline?'cronologia':'teia-viva',sel=document.getElementById('atlasUxSelect');if(!sel||![...sel.options].some(o=>o.value===id))return;sel.value=id;sel.dispatchEvent(new Event('change',{bubbles:true}));if(!isTimeline){const inp=document.getElementById('neuralSearch');if(inp){inp.value=topic?topic[1]:item.terms.split(' ')[0];inp.dispatchEvent(new Event('input',{bubbles:true}));}}});
actions.append(link);
if(topic){const urls=[topic[0],...(topic[2]?[topic[2]]:[])];urls.forEach((slug,i)=>{const direct=document.createElement('a');direct.href='https://tolkiengateway.net/wiki/'+slug;direct.target='_blank';direct.rel='noopener noreferrer';direct.textContent=urls.length>1?(i===0?'Gondor · wiki ↗':'Arnor · wiki ↗'):'Ficha temática · wiki ↗';direct.setAttribute('aria-label','Tolkien Gateway, consulta secundária com spoilers: '+item.title+(urls.length>1?(i===0?' — Gondor':' — Arnor'):''));actions.append(direct);});}
actions.append(btn);""")
change('O Valinor é uma fonte secundária de consulta; interpretações e informações encontradas ali devem ser confrontadas com os textos.', 'O Valinor e o Tolkien Gateway são fontes secundárias de consulta. Os links temáticos ajudam a localizar referências, mas devem ser confrontados com a obra primária; podem conter adaptações, variantes e spoilers.')
P.write_text(S,encoding='utf-8')
print('Fontes revisadas: 12 temas, 13 links diretos de consulta secundária e navegação corrigida para Teia e História.')
