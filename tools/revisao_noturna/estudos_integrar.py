#!/usr/bin/env python3
"""Insere o laboratório de estudos literários sem modificar as outras seções."""
import json, re, html
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / "index.html"
DATA = json.loads(Path(__file__).with_name("estudos.json").read_text(encoding="utf-8"))
esc = lambda s: html.escape(s, quote=True)
assert len(DATA) == len({d["id"] for d in DATA}) >= 12
for d in DATA:
    assert re.fullmatch(r"[a-z-]+", d["id"])
    assert d["fontes"] and all(f["url"].startswith("https://") for f in d["fontes"])
    assert all(d[k] for k in ("titulo","referencia","conceito","atividade","criterio"))
groups = defaultdict(list)
for d in DATA:
    groups[d["trilha"]].append(d)
start, end = "<!-- ATLAS-ESTUDOS-NOTURNO-INICIO -->", "<!-- ATLAS-ESTUDOS-NOTURNO-FIM -->"
parts = [start, """<style id="atlas-estudos-literarios-css">
#atlasEstudosLiterarios{box-sizing:border-box;border:1px solid #8e805c;border-radius:12px;background:#1a3027;color:#f4ecd5;padding:15px;margin:14px 0;overflow-wrap:anywhere}
#atlasEstudosLiterarios h3,#atlasEstudosLiterarios h4{color:#f0d18d}
#atlasEstudosLiterarios h3{font-size:1.1rem;margin:0}
#atlasEstudosLiterarios p{margin:9px 0;line-height:1.55}
#atlasEstudosLiterarios summary{cursor:pointer;padding:10px 6px;font-weight:700;color:#f0d18d}
#atlasEstudosLiterarios .ael-trilha{border:1px solid #526e59;border-radius:8px;margin:9px 0;padding:5px 8px;background:#14271f}
#atlasEstudosLiterarios .ael-estudo{border-top:1px solid #526e59;margin-top:4px;min-width:0}
#atlasEstudosLiterarios .ael-corpo{padding:2px 5px 8px}
#atlasEstudosLiterarios .ael-meta{font-size:.9em;color:#c9d6c7}
#atlasEstudosLiterarios ul,#atlasEstudosLiterarios ol{padding-inline-start:23px}
#atlasEstudosLiterarios li{margin:7px 0;line-height:1.5}
#atlasEstudosLiterarios a{display:inline;color:#f3d78f;text-decoration:underline}
#atlasEstudosLiterarios .ael-status{display:block;font-size:.95em;line-height:1.5;padding:8px 0}
#atlasEstudosLiterarios label{display:flex;align-items:center;gap:9px;margin:8px 0;cursor:pointer;padding:8px;border:1px solid #526e59;border-radius:7px}
#atlasEstudosLiterarios input[type="checkbox"]{width:20px;height:20px;min-width:20px;margin:0;accent-color:#e8c77f}
#atlasEstudosLiterarios summary:focus-visible,#atlasEstudosLiterarios a:focus-visible,#atlasEstudosLiterarios input:focus-visible{outline:3px solid #ecd18e;outline-offset:3px}
@media(max-width:400px){#atlasEstudosLiterarios{padding:9px}#atlasEstudosLiterarios .ael-trilha{padding:4px 5px}}
</style>
<div id="atlasEstudosLiterarios" aria-labelledby="atlasEstudosLiterariosTitulo">
<h3 id="atlasEstudosLiterariosTitulo">🎓 Laboratório de estudos literários</h3>
<p>Trilhas de 20 a 40 minutos para aprender a ler Tolkien com método: ler, comparar, investigar e argumentar. Material didático original do Atlas, não transcrição das obras.</p>
<p class="ael-meta">Os exercícios podem ser realizados somente com capítulos já concluídos; a explicação não revela o enredo. Os links e a seção de referências literárias abaixo podem conter spoilers. Leia fontes externas depois da obra citada.</p>
<div id="atlasEstudosProgresso" class="ael-status" role="status" aria-live="polite"></div>
<details class="ael-trilha"><summary>📝 Método em quatro passos</summary>
<ol><li><b>Gramática:</b> observe palavras, cenário, narrador e falas.</li><li><b>Lógica:</b> separe hipótese de evidência; procure uma objeção à sua leitura.</li><li><b>Retórica:</b> exponha sua conclusão em palavras próprias, com obra, capítulo e edição.</li><li><b>Verificação:</b> classifique a fonte (texto literário, documento autoral, nota editorial, estudo acadêmico, interpretação). Indique o que permanece incerto.</li></ol>
<p><b>Modelo para o caderno:</b> tema · hipótese · trecho localizado (obra/capítulo/página/edição) · fonte de contexto · objeção · conclusão com grau de certeza.</p></details>
"""]
count = 0
for group, studies in groups.items():
    parts.append(f'<details class="ael-trilha"><summary>{esc(group)} · {len(studies)} estudos</summary>')
    for d in studies:
        count += 1
        sources = "".join(
            f'<li><span class="ael-meta">{esc(f["tipo"])} · </span><a href="{esc(f["url"])}" target="_blank" rel="noopener noreferrer">{esc(f["nome"])} ↗</a><br><small>{esc(f["nota"])}</small></li>'
            for f in d["fontes"]
        )
        parts.append(
            f'<details class="ael-estudo" id="ael-{esc(d["id"])}"><summary>{count}. {esc(d["titulo"])}</summary>'
            f'<div class="ael-corpo"><p class="ael-meta">{esc(d["nivel"])} · {d["minutos"]} min</p>'
            f'<p><b>Leitura de referência:</b> {esc(d["referencia"])}</p>'
            f'<p>{esc(d["conceito"])}</p><p><b>Exercício:</b> {esc(d["atividade"])}</p>'
            f'<p><b>Autoavaliação:</b> {esc(d["criterio"])}</p>'
            f'<h4>Fontes de pesquisa</h4><ul>{sources}</ul>'
            f'<label><input type="checkbox" data-ael-estudo="{esc(d["id"])}"> Marcar estudo concluído</label></div></details>'
        )
    parts.append("</details>")
parts.append("""<p class="ael-meta">Fontes externas consultadas em 25/12/2026. As notas de pesquisa em português são sínteses originais das descrições verificadas; links não significam acesso à obra integral. O progresso fica neste navegador e não altera seus marcadores dos livros ou o modo sem spoilers.</p></div>
<script id="atlas-estudos-literarios-js">
(()=>{'use strict';
const root=document.getElementById('atlasEstudosLiterarios'),status=document.getElementById('atlasEstudosProgresso');
if(!root||!status)return;
const k='atlasEstudosLiterariosV1',checks=[...root.querySelectorAll('[data-ael-estudo]')];let done={},persist=true;
try{const saved=JSON.parse(localStorage.getItem(k)||'{}');if(saved&&typeof saved==='object'&&!Array.isArray(saved))done=saved}catch(e){persist=false}
function show(){status.textContent=checks.filter(c=>c.checked).length+' de '+checks.length+' estudos concluídos'+(persist?' · Salvo neste aparelho':' · Armazenamento local indisponível; progresso somente nesta sessão')}
for(const c of checks){const id=c.dataset.aelEstudo;c.checked=done[id]===true;c.addEventListener('change',()=>{done[id]=c.checked;try{localStorage.setItem(k,JSON.stringify(done));persist=true}catch(e){persist=false}show()})}show();
})();
</script>""")
parts.append(end)
block = "\n".join(parts)
src = P.read_text(encoding="utf-8")
if start in src or end in src:
    assert src.count(start) == src.count(end) == 1
    src = re.sub(re.escape(start) + r".*?" + re.escape(end), lambda _: block, src, count=1, flags=re.S)
else:
    marker = '<div class="source-controls"><input id="sourceSearch"'
    assert src.count(marker) == 1, "Não foi encontrada a posição do laboratório"
    src = src.replace(marker, block + "\n<h3>Referências literárias por era e assunto</h3>\n<p>Esta lista apresenta acontecimentos completos; consulte somente os temas que já leu para evitar revelações.</p>\n" + marker, 1)
P.write_text(src, encoding="utf-8")
print(f"Laboratório integrado: {count} estudos, {len(groups)} trilhas, {sum(len(d['fontes']) for d in DATA)} referências.")
