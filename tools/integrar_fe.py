"""Integra estudos de fé ao index.html do Atlas sem modificar retratos ou versão.
Execute na raiz: python tools/integrar_fe.py
Depois: python tools/teste_fumaca.py
"""
from pathlib import Path
from html import escape
import re
import argparse

DATA = [
("Criação","Eru Ilúvatar","O Silmarillion — Ainulindalë","290–301","Eru é o princípio criador; os Ainur participam da música sem independência absoluta. A distinção entre Criador e criatura permite comparar a cosmologia ficcional com a criação cristã, sem identificar Eru com uma representação direta da Trindade.","Como distinguir criação e elaboração artística?"),
("Criação","Música dos Ainur","O Silmarillion — Ainulindalë","302–314","As dissonâncias de Melkor não frustram o desígnio de Eru. A narrativa permite refletir sobre providência e liberdade, sem concluir que o mal seja necessário ou querido por Deus.","Como o mal pode ser permitido sem ser aprovado?"),
("Queda","Melkor","O Silmarillion — Ainulindalë e Valaquenta","391–395","Melkor procura impor sua vontade à criação. Seu desejo de independência e domínio pode ser comparado à rebelião das criaturas espirituais, sem identificar literalmente o personagem com Satanás.","Qual a diferença entre liberdade e autonomia absoluta?"),
("Criação","Aulë e os anões","O Silmarillion — De Aulë e Yavanna","290–301","Aulë se dispõe a renunciar à sua obra diante de Eru. O episódio contrapõe criatividade humilde à apropriação dominadora do poder.","Como respeitar os limites da própria criação?"),
("Poder","Sauron e o Um Anel","O Silmarillion — Dos Anéis de Poder; O Senhor dos Anéis — livro I, cap. 2","1852–1869; 2846–2849","O Anel intensifica o desejo de dominar outras vontades. Pode representar literariamente tentação e apego, sem se reduzir a uma única alegoria.","Uma boa intenção justifica todos os meios?"),
("Graça","Frodo","O Retorno do Rei — livro VI, cap. 3","1996–2005","Frodo suporta uma carga extraordinária, mas não consegue renunciar ao Anel no momento final. A conclusão permite discutir a fragilidade da vontade e a insuficiência da autossuficiência. A graça cristã não se confunde com o mecanismo narrativo.","O fracasso final torna inútil a perseverança anterior?"),
("Virtudes","Sam","O Retorno do Rei — livro VI, caps. 1–3","1822–1829; 1808","A fidelidade de Sam manifesta cuidado, coragem e disposição de servir. Sua perseverança permite discutir a caridade e a fortaleza, distinguindo virtude narrativa de graça sobrenatural.","Como a amizade ajuda a perseverar no bem?"),
("Graça","Gollum","A Sociedade do Anel — livro I, cap. 2; O Retorno do Rei — livro VI, cap. 3","1739–1742; 2447","A dependência do Anel deforma seus desejos. A misericórdia de Bilbo e Frodo tem consequências decisivas, sem suprimir a responsabilidade de Gollum.","Por que a misericórdia não equivale a aprovar o mal?"),
("Virtudes","Boromir","A Sociedade do Anel — livro II, cap. 10; As Duas Torres — livro III, cap. 1","1451–1460","Boromir tenta tomar o Anel, reconhece sua falha e morre defendendo os companheiros. Sua trajetória permite discutir arrependimento sem equiparar o episódio ao sacramento da penitência.","Qual a diferença entre remorso e arrependimento?"),
("Virtudes","Aragorn","O Retorno do Rei — livro V, cap. 8; livro VI, cap. 5","1897–1904","Aragorn associa sua herança ao serviço, à cura e à responsabilidade pelo povo. Sua trajetória permite refletir sobre autoridade e bem comum.","O que torna legítimo o exercício da autoridade?"),
("Virtudes","Galadriel","A Sociedade do Anel — livro II, cap. 7","1809","Galadriel rejeita o Um Anel. Sua renúncia permite analisar temperança e humildade. Ressonâncias marianas são possibilidades de leitura, não identidade entre personagem e Maria.","Por que renunciar ao poder pode ser uma vitória?"),
("Mortalidade","Númenor","O Silmarillion — Akallabêth; Carta 131","1006–1014","O medo da morte contribui para a rebelião númenoriana. O destino ficcional de homens e elfos não é uma descrição da escatologia cristã.","Prolongar a vida equivale necessariamente à felicidade?"),
("Poder","Saruman","As Duas Torres — livro III, caps. 4 e 10","2292–2294","Saruman converte saber e habilidade em instrumentos de domínio. A crítica ao tecnicismo não condena a técnica em si, mas sua separação dos fins moralmente legítimos.","A eficiência basta para justificar uma decisão?"),
("Queda","Fëanor","O Silmarillion — Da fuga dos Noldor","1866; 2302–2303","O talento de Fëanor na criação dos Silmarils contrasta com o apego e o juramento que precipitam escolhas destrutivas. O episódio permite discutir ira, orgulho e responsabilidade.","Quando a defesa de uma obra se converte em apego desordenado?"),
("Mortalidade","Elfos e homens","O Silmarillion — Do princípio dos dias; Carta 131; Athrabeth Finrod ah Andreth","988–1019","Os elfos permanecem vinculados a Arda enquanto ela durar; os homens têm um destino que permanece misterioso no legendário. Essa cosmologia distingue-se da doutrina cristã sobre alma e ressurreição.","Qual a diferença entre longevidade, imortalidade e vida eterna?")
]
SOURCES = [
("Padre Paulo Ricardo — O Senhor dos Anéis (12 aulas)","https://padrepauloricardo.org/cursos/o-senhor-dos-aneis"),
("Padre Paulo Ricardo — Tolkien e a Imortalidade (6 aulas)","https://padrepauloricardo.org/cursos/tolkien-e-a-imortalidade"),
("Tolkien Estate — Carta 131","https://www.tolkienestate.com/letters/letter-to-milton-waldman-publisher-1951/"),
("Tolkien Estate — Cartas","https://www.tolkienestate.com/letters/"),
("Santa Sé — Compêndio do Catecismo","https://press.vatican.va/archive/compendium_ccc/documents/archive_2005_compendium-ccc_po.html"),
("Santa Sé — Criação e providência","https://www.vatican.va/archive/cathechism_po/index_new/p1s2c1_198-421_po.html"),
("Santa Sé — Graça","https://www.vatican.va/archive/cathechism_po/index_new/p3s1cap3_1949-2051_po.html"),
("Santa Sé — Morte e ressurreição","https://www.vatican.va/archive/cathechism_po/index_new/p1s2cap3_683-1065_po.html"),
("Santa Sé — Vida moral","https://www.vatican.va/content/dam/wss/archive/cathechism_po/index_new/p3s1cap1_1699-1876_po.html")
]
def section():
    cards = []
    for cat, title, book, ccc, analysis, question in DATA:
        cat,title,book,ccc,analysis,question = map(escape,(cat,title,book,ccc,analysis,question))
        cards.append(f'<article class="aft-card" data-cat="{cat}"><p class="muted">{cat} · Análise comparativa própria</p><h3>{title}</h3><p><b>Fonte literária:</b> {book}</p><p>{analysis}</p><p><b>Doutrina:</b> Catecismo {ccc}</p><p><b>Para refletir:</b> {question}</p></article>')
    options = "".join(f'<option>{escape(c)}</option>' for c in sorted({d[0] for d in DATA}))
    links = "".join(f'<li><a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(name)}</a></li>' for name,url in SOURCES)
    return '''<style id="atlas-fe-css">#atlas-fe{padding:18px;max-width:1150px;margin:auto}#atlas-fe .aft-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));gap:12px}#atlas-fe .aft-card{background:#152a22;border:1px solid #526e59;border-radius:12px;padding:15px;overflow-wrap:anywhere}#atlas-fe .aft-card[hidden]{display:none!important}#atlas-fe h3{color:#e9c77d;margin:8px 0}#atlas-fe a{color:#e9c77d;text-decoration:underline}#atlas-fe .aft-controls{display:grid;grid-template-columns:2fr 1fr;gap:8px}@media(max-width:600px){#atlas-fe .aft-controls{grid-template-columns:1fr}}</style>
<section id="atlas-fe" aria-labelledby="aft-title"><h2 id="aft-title">Fé, filosofia e teologia</h2><p>Estudos originais do legendário em diálogo com a tradição católica. Não são transcrições de cursos, nem equivalências entre ficção e fé.</p><details open><summary>Fontes e cursos complementares</summary><ul>''' + links + '''</ul><p>As fichas distinguem referência literária, análise comparativa e doutrina. Os cursos exclusivos permanecem na plataforma original. Títulos de capítulos podem variar por edição.</p></details><div class="aft-controls"><input type="search" id="aft-search" placeholder="Buscar personagem, tema ou fonte…" aria-label="Buscar estudos"><select id="aft-category" aria-label="Filtrar tema"><option value="">Todos os temas</option>''' + options + '''</select></div><p id="aft-count" class="muted" aria-live="polite"></p><div class="aft-grid">''' + "".join(cards) + '''</div><p>Fichas disponíveis offline; referências externas exigem internet.</p></section>
<script id="atlas-fe-script">(()=>{const root=document.getElementById('atlas-fe'),q=document.getElementById('aft-search'),cat=document.getElementById('aft-category'),count=document.getElementById('aft-count');const norm=x=>x.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase();const items=[...root.querySelectorAll('.aft-card')];function draw(){let n=0;const words=norm(q.value.trim()).split(/\\s+/).filter(Boolean);items.forEach(el=>{const ok=(!cat.value||el.dataset.cat===cat.value)&&words.every(w=>norm(el.textContent).includes(w));el.hidden=!ok;if(ok)n++});count.textContent=n+' estudos encontrados'}q.addEventListener('input',draw);cat.addEventListener('change',draw);draw()})();</script>
'''
def integrate(s):
    if 'id="atlas-fe"' in s:
        raise ValueError("Módulo já integrado; nenhuma alteração feita.")
    original = s
    marker = '<script id="atlas-ux-v4-script">'
    changes = [
        (marker, section()+marker),
        ("['comparador','Comparador de obras'],['fontes-tolkien','Fontes e referências']];", "['comparador','Comparador de obras'],['fontes-tolkien','Fontes e referências'],['atlas-fe','Fé, filosofia e teologia']];"),
        (" ['fontes','📖','Fontes',[['fontes-tolkien','Fontes e referências']]]", " ['fontes','📖','Fontes',[['fontes-tolkien','Fontes e referências']]],\n ['fe','✦','Fé e filosofia',[['atlas-fe','Estudos']]]"),
        ("MORE=['obras','jogos','fontes'];", "MORE=['obras','jogos','fontes','fe'];"),
        ("fontes:'Referências de Tolkien'};", "fontes:'Referências de Tolkien',fe:'Fé, filosofia e teologia'};")
    ]
    for old,new in changes:
        if s.count(old)!=1:
            raise ValueError(f"Marcador ausente ou ambíguo: {old}")
        s=s.replace(old,new,1)
    if re.findall(r"data:image/[^\s\"'<>]+",original)!=re.findall(r"data:image/[^\s\"'<>]+",s):
        raise ValueError("Imagens alteradas.")
    if re.findall(r"window\.ATLAS_VERSAO\s*=\s*['\"][^'\"]+", original)!=re.findall(r"window\.ATLAS_VERSAO\s*=\s*['\"][^'\"]+",s):
        raise ValueError("Versão alterada.")
    if s.count('id="atlas-fe"')!=1 or s.count('class="aft-card"')-original.count('class="aft-card"')!=len(DATA):
        raise ValueError("Validação do módulo falhou.")
    return s

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true",help="Valida a integração sem gravar.")
    args=parser.parse_args()
    path=Path(__file__).resolve().parents[1]/"index.html"
    original=path.read_bytes().decode("utf-8")
    result=integrate(original)
    if not args.check:
        temp=path.with_name("index.html.fe.tmp")
        temp.write_bytes(result.encode("utf-8"))
        temp.replace(path)
    print(f"{len(DATA)} fichas; imagens e versão preservadas. " + ("Simulação concluída." if args.check else "Integração gravada."))
