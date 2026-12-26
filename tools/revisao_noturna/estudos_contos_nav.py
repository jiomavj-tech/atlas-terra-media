#!/usr/bin/env python3
"""Expõe Contos Inacabados na navegação Fontes e no endereço direto."""
from pathlib import Path
import re
P=Path(__file__).resolve().parents[2]/'index.html'
S=P.read_text(encoding='utf-8')
marker='<!-- ATLAS-CONTOS-NAVEGACAO -->'
if marker not in S:
 # O primeiro script de navegação roda antes que esta seção exista no DOM.
 # Registre a opção somente após a seção, ainda antes da criação das abas.
 start=S.index('<script id="atlas-contos-inacabados-v85">')
 end=S.index('</script>',start)+len('</script>')
 S=S[:end]+"""
<!-- ATLAS-CONTOS-NAVEGACAO -->
<script id="atlas-contos-nav-script">
(()=>{'use strict';
const id='atlas-contos-inacabados',sel=document.getElementById('atlasUxSelect');
if(!sel||!document.getElementById(id))return;
if(![...sel.options].some(o=>o.value===id)){const opt=document.createElement('option');opt.value=id;opt.textContent='Contos Inacabados';sel.append(opt)}
function openIfHash(){if(location.hash==='#'+id&&document.body.dataset.view!==id){sel.value=id;sel.dispatchEvent(new Event('change',{bubbles:true}))}}
openIfHash();window.addEventListener('hashchange',openIfHash);
})();
</script>
"""+S[end:]
# Aceita outras abas adicionadas por outros geradores à linha do grupo Fontes.
pattern=r"(\['fontes','📖','Fontes',\[)([^\n]+)(\]\],?)"
m=re.search(pattern,S)
assert m, "Grupo Fontes da navegação não encontrado"
if "'atlas-contos-inacabados'" not in m.group(2):
    S=S[:m.start()]+m.group(1)+m.group(2)+",['atlas-contos-inacabados','Contos Inacabados']"+m.group(3)+S[m.end():]
P.write_text(S,encoding='utf-8')
print("Contos Inacabados: aba Fontes e endereço direto habilitados.")
