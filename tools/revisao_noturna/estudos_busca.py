#!/usr/bin/env python3
"""Conecta os roteiros literários à busca do Início respeitando o modo leitura."""
from pathlib import Path
import json
P=Path(__file__).resolve().parents[2]/'index.html'
S=P.read_text(encoding='utf-8')
records=json.loads(Path(__file__).with_name('estudos.json').read_text(encoding='utf-8'))
# Somente títulos e trilhas, sem trechos de obras ou resumos de enredos.
data=[{'id':d['id'],'titulo':d['titulo'],'trilha':d['trilha'].split(' · ',1)[1]} for d in records]
marker='<script id="atlas-estudos-busca-js">'
if marker not in S:
 start=S.index('<script id="atlas-estudos-literarios-js">')
 end=S.index('</script>',start)+len('</script>')
 block=marker+"""
(()=>{'use strict';
const data="""+json.dumps(data,ensure_ascii=False,separators=(',',':'))+""";
const norm=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
function buscar(q){q=norm(q).trim();if(q.length<2)return [];return data.filter(d=>norm(d.titulo+' '+d.trilha).includes(q)).sort((a,b)=>Number(norm(b.titulo).includes(q))-Number(norm(a.titulo).includes(q)))}
function abrir(id){
 const root=document.getElementById('atlasEstudosLiterarios'),sel=document.getElementById('atlasUxSelect');if(!root||!sel)return;
 if(document.body.dataset.view!=='fontes-tolkien'){sel.value='fontes-tolkien';sel.dispatchEvent(new Event('change',{bubbles:true}))}
 const card=id&&document.getElementById('ael-'+id);
 if(card){const group=card.parentElement;if(group instanceof HTMLDetailsElement)group.open=true;card.open=true}
 const target=card?card.querySelector('summary'):root.querySelector('h3');
 if(target)setTimeout(()=>{target.scrollIntoView({block:'start',behavior:'instant'});if(card)target.focus({preventScroll:true})},100);
}
window.AtlasEstudosLiterarios={buscar,abrir};
})();
</script>"""
 S=S[:end]+block+S[end:]
a=S.index('<script id="atlas-busca-script">');b=S.index('</script>',a)
part=S[a:b]
needle=' const ws=lexico().filter'
addition=""" const es=window.AtlasEstudosLiterarios?.buscar(q)||[];if(es.length){const l=grupo('🎓 Estudos literários ('+es.length+')');es.slice(0,5).forEach(d=>item(l,d.titulo,d.trilha,()=>AtlasEstudosLiterarios.abrir(d.id)));if(es.length>5)item(l,'Ver todos os roteiros','Laboratório de estudos literários',()=>AtlasEstudosLiterarios.abrir(null));total+=es.length}
"""
if 'AtlasEstudosLiterarios?.buscar' not in part:
 assert part.count(needle)==1
 # A busca protegida retorna antes de léxico/obras; o novo grupo só irá
 # aparecer na busca normal, sem alterar o contrato do modo sem spoilers.
 assert 'if(protegido)' in part and part.index('if(protegido)')<part.index(needle)
 part=part.replace(needle,addition+needle,1)
S=S[:a]+part+S[b:]
P.write_text(S,encoding='utf-8')
print('Busca: 13 roteiros literários indexados por título/trilha; modo leitura preservado.')
