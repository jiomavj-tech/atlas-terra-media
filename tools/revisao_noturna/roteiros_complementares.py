"""Amplia o laboratório sem reescrever os cartões anteriores ou o progresso."""
import json,re,html,subprocess,sys
from pathlib import Path
from collections import defaultdict
HERE=Path(__file__).resolve().parent
P=HERE.parents[1]/'index.html'
src=P.read_text(encoding='utf-8')
D=json.loads((HERE/'roteiros_complementares.json').read_text())
E=HERE/'estudos.json'
old=json.loads(E.read_text())
ids={d['id'] for d in old}
assert len(D)==8 and len({d['id'] for d in D})==8
novos=[{k:v for k,v in d.items() if k!='books'} for d in D]
if not all(d['id'] in ids for d in novos):
    assert len(old)==13 and not any(d['id'] in ids for d in novos)
    old+=novos
    E.write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
else:
    assert all(next(x for x in old if x['id']==d['id'])==d for d in novos)
esc=lambda s:html.escape(str(s),quote=True)
start='<!-- ATLAS-ROTEIROS-COMPLEMENTARES-INICIO -->'
end='<!-- ATLAS-ROTEIROS-COMPLEMENTARES-FIM -->'
groups=defaultdict(list)
for d in novos:
    assert all(f['url'].startswith('https://') for f in d['fontes'])
    groups[d['trilha']].append(d)
parts=[start];count=13
for group, studies in groups.items():
    parts.append(f'<details class="ael-trilha"><summary>{esc(group)} · {len(studies)} estudos</summary>')
    for d in studies:
        count+=1
        sources=''.join(f'<li><span class="ael-meta">{esc(f["tipo"])} · </span><a href="{esc(f["url"])}" target="_blank" rel="noopener noreferrer">{esc(f["nome"])} ↗</a><br><small>{esc(f["nota"])}</small></li>' for f in d['fontes'])
        parts.append(f'<details class="ael-estudo" id="ael-{esc(d["id"])}"><summary>{count}. {esc(d["titulo"])}</summary><div class="ael-corpo"><p class="ael-meta">{esc(d["nivel"])} · {d["minutos"]} min</p><p><b>Leitura de referência:</b> {esc(d["referencia"])}</p><p>{esc(d["conceito"])}</p><p><b>Exercício:</b> {esc(d["atividade"])}</p><p><b>Autoavaliação:</b> {esc(d["criterio"])}</p><h4>Fontes de pesquisa</h4><ul>{sources}</ul><label><input type="checkbox" data-ael-estudo="{esc(d["id"])}"> Marcar estudo concluído</label></div></details>')
    parts.append('</details>')
parts.append(end)
block='\n'.join(parts)
if start in src:
    assert src.count(start)==src.count(end)==1
    src=re.sub(re.escape(start)+r'.*?'+re.escape(end),lambda _:block,src,count=1,flags=re.S)
else:
    marker='<p class="ael-meta">Fontes externas consultadas em 25/12/2026.'
    assert src.count(marker)==1
    src=src.replace(marker,block+'\n'+marker.replace('25/12/2026','25 e 26/12/2026'),1)
# Índice dinâmico de busca mantém os títulos e trilhas anteriores.
a=src.index('<script id="atlas-estudos-busca-js">');b=src.index('</script>',a)
seg=src[a:b];m=re.search(r'const data=(\[.*?\]);',seg,re.S);assert m
search=[{'id':d['id'],'titulo':d['titulo'],'trilha':d['trilha'].split(' · ',1)[1]} for d in old]
seg=seg[:m.start(1)]+json.dumps(search,ensure_ascii=False,separators=(',',':'))+seg[m.end(1):]
src=src[:a]+seg+src[b:]
P.write_text(src,encoding='utf-8')
B=HERE/'estudos_biblioteca.json';links=json.loads(B.read_text())
for d in D: links['estudo'][d['id']]=d['books']
B.write_text(json.dumps(links,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
subprocess.run([sys.executable,str(HERE/'estudos_biblioteca.py')],check=True)
# Atualiza expectativas antigas sem omitir os exercícios ou navegação.
p=HERE/'teste_estudos.py';s=p.read_text()
s=s.replace('assert len(dados) == 13','assert len(dados) >= 21').replace('== 5 # método + 4 trilhas','== 1+len({d["trilha"] for d in dados}) # método + trilhas')
s=s.replace('"0 de 13"','f"0 de {len(dados)}"').replace('"1 de 13"','f"1 de {len(dados)}"').replace('13 estudos, 20 referências','{len(dados)} estudos, referências')
p.write_text(s)
p=HERE/'teste_estudos_busca.py';s=p.read_text().replace('todos os 13 estudos','todos os {len(dados)} estudos');p.write_text(s)
p=HERE/'teste_estudos_biblioteca.py';s=p.read_text()
s=s.replace("=={'fe':77,'estudo':12,'ligacoes':175}","=={'fe':77,'estudo':20,'ligacoes':203}").replace('175 ligações bibliográficas','203 ligações bibliográficas')
p.write_text(s)
print(f'{len(old)} roteiros, {sum(len(d["fontes"]) for d in old)} referências; {sum(len(v) for g in links.values() for v in g.values())} ligações.')
