"""Índice de duas formações oficiais e ligações com estudos originais do Atlas."""
from pathlib import Path
from html import escape
import re,runpy
from teologia_integrar import getconst,setconst
B=Path(__file__).resolve().parent; P=B.parents[1]/'index.html'
D=runpy.run_path(str(B/'cursos_ppr_dados.py')); rows=D['ROWS']
s=P.read_text(encoding='utf-8');a=s.index('<script id="atlas-fe-script">');b=s.index('</script>',a);f=s[a:b]
faith={r[0]:r for r in getconst(f,'DATA')[0]};sources=getconst(f,'SOURCES')[0];extra=getconst(f,'EXTRA_SOURCES')[0]
assert len(rows)==18 and len({r['id'] for r in rows})==len({r['url'] for r in rows})==18
assert [sum(r['curso']==c for r in rows) for c,_,__ in D['COURSES']]==[12,6]
assert sum(r['livre'] for r in rows)==1
for r in rows:
 assert set(r['ids'])<=faith.keys() and r['url'].startswith(D['BASE']+'aulas/')
 key='aula-ppr-'+r['id']; access='acesso livre' if r['livre'] else 'conteúdo para alunos'
 sources[key]=['Padre Paulo Ricardo — '+r['titulo']+' · '+r['tema']+' ('+access+')',r['url']]
 for id in r['ids']:
  arr=extra.setdefault(id,[])
  if key not in arr:arr.append(key)
f=setconst(f,'SOURCES',sources);f=setconst(f,'EXTRA_SOURCES',extra);s=s[:a]+f+s[b:]
esc=lambda x:escape(str(x),quote=True)
start='<!-- ATLAS-CURSOS-PPR-INICIO -->';end='<!-- ATLAS-CURSOS-PPR-FIM -->'
parts=[start,'''<style id="atlas-cursos-ppr-css">
#atlasCursosPPR{margin:14px 0;padding:9px 12px;border:1px solid #596f58;border-radius:9px;overflow-wrap:anywhere;min-width:0}
#atlasCursosPPR summary{color:#e9c77d;font-weight:700;cursor:pointer;padding:10px 0;min-height:44px;box-sizing:border-box}
#atlasCursosPPR input{box-sizing:border-box;width:100%;min-height:44px;font-size:16px}
#atlasCursosPPR article{border:1px solid #596f58;border-radius:8px;padding:10px;margin:9px 0;background:#182c26}
#atlasCursosPPR article h4{color:#efd18e;margin:0 0 6px;font-size:1.05em}
#atlasCursosPPR a,#atlasCursosPPR button{display:inline-block;max-width:100%;overflow-wrap:anywhere;min-height:44px;padding:8px;margin:4px 3px 4px 0;box-sizing:border-box}
#atlasCursosPPR [hidden]{display:none!important}
#atlasCursosPPR :focus-visible{outline:3px solid #efd18e;outline-offset:2px}
</style>
<details id="atlasCursosPPR"><summary>✝ Padre Paulo Ricardo · 2 cursos, 18 aulas</summary>
<p>Índice das aulas na plataforma oficial e roteiro de estudo original do Atlas. O vídeo e o texto integral das aulas são consultados apenas na origem; as aulas exclusivas exigem acesso de aluno.</p>
<p class="af-warning">As aulas podem revelar acontecimentos das obras. O roteiro do Atlas não é um resumo das aulas nem substitui os cursos.</p>
<label for="apprBusca">Buscar por aula ou assunto</label><input id="apprBusca" type="search" placeholder="Ex.: Númenor, graça, esperança">
<p id="apprContagem" role="status" aria-live="polite">18 aulas</p>''']
for c,title,url in D['COURSES']:
 group=[r for r in rows if r['curso']==c]
 parts.append(f'<details class="appr-curso"><summary>{esc(title)} · {len(group)} aulas</summary><p><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">Curso oficial ↗</a></p>')
 for r in group:
  btns=''.join(f'<button type="button" data-appr-estudo="{esc(id)}">{esc(faith[id][2])}</button>' for id in r['ids'])
  access='Acesso livre na origem' if r['livre'] else 'Conteúdo exclusivo para alunos'
  doc=r.get('documento')
  official=f'<p><a href="{esc(doc["url"])}" target="_blank" rel="noopener noreferrer">{esc(doc["rotulo"])} ↗</a></p>' if doc else ''
  parts.append(f'<article data-appr-id="{esc(r["id"])}"><h4>{r["numero"]:02d}. {esc(r["titulo"])}</h4><p><small>{esc(r["tema"])} · {access}</small></p><a href="{esc(r["url"])}" target="_blank" rel="noopener noreferrer">Abrir aula oficial ↗</a>{official}<details><summary>Exercício original do Atlas e estudos relacionados</summary><p>{esc(r["atividade"])}</p>{btns}</details></article>')
 parts.append('</details>')
parts.append('''</details>
<script id="atlas-cursos-ppr-js">
(()=>{'use strict';
const root=document.getElementById('atlasCursosPPR'),q=document.getElementById('apprBusca'),status=document.getElementById('apprContagem');
const cards=[...root.querySelectorAll('article')],groups=[...root.querySelectorAll('.appr-curso')];
const norm=v=>String(v||'').normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase().trim();
q.addEventListener('input',()=>{const v=norm(q.value);let n=0;for(const c of cards){c.hidden=!!v&&!norm(c.textContent).includes(v);if(!c.hidden)n++}for(const g of groups){g.hidden=![...g.querySelectorAll('article')].some(c=>!c.hidden);if(v&&!g.hidden)g.open=true}status.textContent=n+' de '+cards.length+' aulas'});
root.addEventListener('click',e=>{const btn=e.target.closest('[data-appr-estudo]');if(!btn)return;const api=window.AtlasEstudosLinks,k=api?.chave('fe',btn.dataset.apprEstudo);if(k)api.abrir(k,true)});
})();
</script>''')
parts.append(end);block='\n'.join(parts)
if start in s:
 assert s.count(start)==s.count(end)==1
 s=re.sub(re.escape(start)+r'.*?'+re.escape(end),lambda _:block,s,count=1,flags=re.S)
else:
 marker='<!-- ATLAS-PESQUISAS-BR-FIM -->';assert s.count(marker)==1
 s=s.replace(marker,marker+'\n'+block,1)
P.write_text(s,encoding='utf-8')
print(f'{len(rows)} aulas, {sum(len(r["ids"]) for r in rows)} relações em {len(set(id for r in rows for id in r["ids"]))} fichas, {len(sources)} referências gerais cadastradas.')
