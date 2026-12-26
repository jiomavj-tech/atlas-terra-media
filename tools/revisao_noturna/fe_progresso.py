"""Acrescenta progresso privado aos estudos de Fé, sem modificar conteúdo."""
from pathlib import Path
p=Path('index.html')
s=p.read_text()
if 'atlas-fe-progresso-v1' in s:
    print('Progresso de Fé já integrado.');raise SystemExit
old='<p id="atlasFeCount" aria-live="polite"></p>'
new='''<div id="afProgresso" class="af-progress-box"><p id="afProgressoTexto" role="status"></p>
<label>Meu progresso<select id="afProgressoFiltro"><option value="">Todos os estudos</option><option value="pendente">A estudar</option><option value="concluido">Concluídos</option></select></label>
<button id="afRetomarEstudo" type="button" hidden>Retomar último estudo</button>
<small>Os marcadores ficam neste aparelho, sem sincronização. O estudo só é concluído quando você o marca.</small></div>'''+old
assert s.count(old)==1;s=s.replace(old,new,1)
a=s.index('<script id="atlas-fe-script">');b=s.index('</script>',a);seg=s[a:b]
def change(x,y):
    global seg
    assert seg.count(x)==1,(x[:100],seg.count(x))
    seg=seg.replace(x,y,1)
progress='''/* atlas-fe-progresso-v1: apenas marcadores locais; não inclui dados pessoais. */
const afChaveProgresso='atlasFeProgressoV1',afFiltro=by('afProgressoFiltro');
const afIds=new Set(DATA.map(d=>d[0]));
let afMarcados=new Set(),afUltimo='',afPersistente=true;
try{const raw=JSON.parse(localStorage.getItem(afChaveProgresso)||'{}');if(raw&&typeof raw==='object'){if(Array.isArray(raw.lidos))afMarcados=new Set(raw.lidos.filter(id=>afIds.has(id)));if(afIds.has(raw.ultimo))afUltimo=raw.ultimo}}catch(e){afPersistente=false}
function afGuardar(){try{localStorage.setItem(afChaveProgresso,JSON.stringify({lidos:[...afMarcados],ultimo:afUltimo}));afPersistente=true;return true}catch(e){afPersistente=false;return false}}
function afResumo(){
 const t=by('afProgressoTexto'),resume=by('afRetomarEstudo');
 t.textContent=afMarcados.size+' de '+DATA.length+' estudos concluídos'+(afPersistente?' · Guardado neste aparelho':' · Progresso apenas nesta sessão');
 const last=DATA.find(d=>d[0]===afUltimo);resume.hidden=!last;resume.textContent=last?'Retomar: '+last[2]:'Retomar último estudo';
}
function afMarca(d,container){
 afUltimo=d[0];afGuardar();afResumo();
 const box=el('div',undefined,container);box.className='af-progress-box';
 const label=el('label',undefined,box),input=el('input',undefined,label);input.type='checkbox';input.id='afMarcaConcluido';input.checked=afMarcados.has(d[0]);label.append(document.createTextNode(' Marcar estudo concluído'));
 const msg=el('small',undefined,box);msg.setAttribute('role','status');
 input.addEventListener('change',()=>{if(input.checked)afMarcados.add(d[0]);else afMarcados.delete(d[0]);msg.textContent=afGuardar()?'Marcador atualizado neste aparelho.':'Marcador válido somente nesta sessão.';afResumo()});
}
'''
change('function render(){found=DATA.filter(d=>(!f.value||d[1]===f.value)&&norm(d.join(\' \')).includes(norm(q.value.trim())));',
       progress+'function render(){afResumo();found=DATA.filter(d=>(!afFiltro.value||(afFiltro.value===\'concluido\' ? afMarcados.has(d[0]) : !afMarcados.has(d[0])))&&(!f.value||d[1]===f.value)&&norm(d.join(\' \')).includes(norm(q.value.trim())));')
change("el('small',d[1]+(ESSAYS[d[0]]?' · Estudo aprofundado':''),btn);","el('small',d[1]+(ESSAYS[d[0]]?' · Estudo aprofundado':'')+(afMarcados.has(d[0])?' · ✓ Concluído':''),btn);")
change("el('h3',d[2],a);para(a,'Natureza da leitura'","el('h3',d[2],a);afMarca(d,a);para(a,'Natureza da leitura'")
change("if(typeof query==='string'){q.value=query;f.value='';page=0}","if(typeof query==='string'){q.value=query;f.value='';afFiltro.value='';page=0}")
change("by('atlasFeClose').onclick=()=>dlg.close();","afFiltro.onchange=()=>{page=0;render()};by('afRetomarEstudo').onclick=()=>{if(afUltimo)abrirEstudo(afUltimo)};by('atlasFeClose').onclick=()=>dlg.close();")
s=s[:a]+seg+s[b:]
css='''<style id="atlas-fe-progresso-css">
#atlasFeDialog .af-progress-box{padding:10px;margin:10px 0;border:1px solid #876d47;border-radius:9px;overflow-wrap:anywhere}
#atlasFeDialog .af-progress-box small{display:block;line-height:1.45}
#atlasFeDialog .af-progress-box input[type=checkbox]{width:22px;height:22px;min-width:22px;vertical-align:middle;margin-right:6px;accent-color:#e4bb6c}
#atlasFeDialog .af-progress-box button{width:auto;max-width:100%;white-space:normal;overflow-wrap:anywhere;margin:6px 0}
#atlasFeDialog .af-progress-box button[hidden]{display:none!important}
</style>'''
assert s.count('</head>')==1;s=s.replace('</head>',css+'\n</head>',1)
p.write_text(s)
print('Progresso privado de Fé: filtros, retomar, marcador de conclusão e contador.')
