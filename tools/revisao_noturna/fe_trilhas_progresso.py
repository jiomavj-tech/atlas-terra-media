"""Vincula os marcadores locais ao roteiro de cada trilha sem duplicar estado."""
from pathlib import Path
p=Path('index.html');s=p.read_text()
def one(old,new):
    global s
    if new in s:return
    assert s.count(old)==1,(old[:80],s.count(old))
    s=s.replace(old,new,1)
one('studyCount:DATA.length,expandedCount:', 'concluido:id=>afMarcados.has(id),studyCount:DATA.length,expandedCount:')
one("msg.textContent=afGuardar()?'Marcador atualizado neste aparelho.':'Marcador válido somente nesta sessão.';afResumo()", "msg.textContent=afGuardar()?'Marcador atualizado neste aparelho.':'Marcador válido somente nesta sessão.';afResumo();document.dispatchEvent(new CustomEvent('atlas:fe-progresso'))")
one("counter.textContent=t.ids.length+' estudos em ordem recomendada';","counter.textContent=t.ids.length+' estudos em ordem recomendada · '+t.ids.filter(id=>AtlasFe.concluido(id)).length+' concluídos';")
one("node('small',row.area,btn);","node('small',row.area+(AtlasFe.concluido(id)?' · ✓ Concluído':''),btn);")
one("sel.addEventListener('change',render);\nfunction select(id){","sel.addEventListener('change',render);\ndocument.addEventListener('atlas:fe-progresso',render);\nfunction select(id){")
p.write_text(s);print('Progresso compartilhado com as trilhas — nenhum estado duplicado.')
