#!/usr/bin/env python3
"""Revisão pontual de referências culturais legadas, sem alterar IDs ou trilhas."""
from pathlib import Path
import sys
from teologia_integrar import ROOT,getconst,setconst,catechism,authorities

PRIMARY={
 'nerd-narnia':('nerd-aslan',['C. S. Lewis, Letters to Children — edição Scribner, ISBN 9780684823720 (correspondência do autor)','https://www.simonandschuster.com/books/C-S-Lewis-Letters-to-Children/Marjorie-Lamp-Mead/9780684823720']),
 'nerd-justiceiro':('nerd-justiceiro',['Marvel — perfil oficial para RPG: origem de Frank Castle; não confirma seminário','https://cdn.marvel.com/u/prod/marvel/i/pdf/MMRPG_PUNISHER.pdf']),
 'nerd-azrael':('nerd-azrael',['DC — Batman: Knightfall, contexto da Ordem de São Dumas e substituição de Bruce Wayne','https://www.dc.com/blog/2022/09/16/weekend-binge-batman-knightfall-is-the-ultimate-comeback-story']),
 'nerd-constantine':('nerd-constantine',['DC — perfil oficial de John Constantine e estreia nos quadrinhos','https://www.dc.com/characters/john-constantine']),
 'nerd-kingdom-come-game':('nerd-kingdom-come-game',['Warhorse Studios — Welcome to Bohemia, relato do projeto em Xbox Wire (2018)','https://news.xbox.com/en-us/2018/02/12/kingdom-come-deliverance-welcome-to-bohemia/amp/']),
 'nerd-chesterton':('nerd-chesterton',['G. K. Chesterton — Tremendous Trifles, ensaio The Red Angel; texto original inglês em domínio público','https://www.gutenberg.org/ebooks/8092']),
}
MORE={
 'nerd-aslan':{
  'nerd-narnia-kirkus':['Kirkus Reviews — resenha da coletânea Letters to Children, com referência à hipótese narrativa de Lewis','https://www.kirkusreviews.com/book-reviews/marjorie-lamp-mead/c-s-lewis-letters-to-children/'],
 },
 'nerd-azrael':{
  'nerd-azrael-conditioning':['DC — Send in the Replacements: condicionamento de Jean-Paul e sua ruptura com a Ordem','https://www.dc.com/blog/2016/09/14/send-in-the-replacements-four-others-who-have-worn-the-cowl'],
  'nerd-azrael-timeline':['DC — Sword of Azrael #1 (2022), programação fictícia System e mosteiro','https://www.dc.com/comics/sword-of-azrael-2022/sword-of-azrael-1'],
 },
 'nerd-constantine':{
  'nerd-constantine-film':['DC — sinopse oficial do longa Constantine (2005)','https://www.dc.com/movies/constantine-2005'],
  'nerd-constantine-wb':['Warner Bros. Entertainment — bastidores e depoimentos do elenco e direção, edição de 20 anos','https://www.youtube.com/watch?v=Y5CVhZmqYJs'],
  'nerd-constantine-br':['Apple TV Brasil — sinopse de Constantine, distribuição Warner Bros.','https://tv.apple.com/br/movie/constantine/umc.cmc.1jnkmvwctuhdmqgz0q388b6qd'],
 },
 'nerd-gene-wolfe':{
  'nerd-gene-wolfe-interview':['Gene Wolfe em entrevista a Lawrence Person (1998; coletânea de 2007) — Cambridge Core, página bibliográfica','https://www.cambridge.org/core/books/abs/shadows-of-the-new-sun/suns-new-long-and-short-an-interview-with-gene-wolfe/938D20D36254170C7C9A25153C500B3C'],
  'nerd-gene-wolfe-biography':['First Things — The Distant Suns of Gene Wolfe, com relato do escritor sobre a conversão','https://firstthings.com/the-distant-suns-of-gene-wolfe/'],
 },
}
WHERE={
 'nerd-aslan':['As Crônicas de Nárnia — catálogo oficial HarperCollins Brasil, box com os sete livros','https://harpercollins.com.br/collections/aventura/products/as-cronicas-de-narnia-box-completo-com-os-sete-livros-e-com-novas-artes-de-capa-cs-lewis'],
 'nerd-harry-potter':['Harry Potter e as Relíquias da Morte — catálogo oficial Editora Rocco','https://rocco.com.br/produto/harry-potter-e-as-reliquias-da-morte/'],
}
ROWS={
 'nerd-aslan':{4:'As Crônicas de Nárnia (C. S. Lewis); correspondência reunida em Letters to Children',5:'Na correspondência reunida em Letters to Children, Lewis distingue a hipótese imaginária de um mundo distinto que precisa ser redimido da representação alegórica comum. A morte e ressurreição ficcionais de Aslan e a traição e redenção de Edmundo tornam essa comparação particularmente clara. A coletânea pode ser consultada na edição da Scribner; a resenha de Kirkus também discute esta passagem.'},
 'nerd-justiceiro':{5:'Na origem apresentada no perfil oficial da Marvel para seu RPG, Frank Castle assume a identidade do Justiceiro após uma perda familiar e passa a perseguir criminosos por conta própria. Algumas biografias secundárias atribuem-lhe uma tentativa de formação sacerdotal, mas a fonte editorial consultada não confirma esse detalhe; não é seguro atribuir-lhe uma formação religiosa determinada.'},
 'nerd-azrael':{5:'Na ficção da DC, a Ordem de São Dumas é uma seita derivada dos Templários que condiciona Jean-Paul Valley para exercer o papel de Azrael. Ele substitui Bruce Wayne em Knightfall, e sua violência crescente o afasta dos princípios do Batman. Materiais editoriais da DC também descrevem sua ruptura com o condicionamento da ordem. A série de 2022 volta à programação fictícia conhecida como System.',6:'A ordem não é uma instituição católica real: a narrativa permite discutir fanatismo, coerção e responsabilidade da consciência. Mesmo com referências religiosas, o universo ficcional não documenta a história dos Templários.'},
 'nerd-constantine':{5:'John Constantine estreia em The Saga of the Swamp Thing nº 37 (1985), segundo a DC. Os quadrinhos combinam ocultismo e imagens do Céu e Inferno. Na adaptação cinematográfica de 2005, ele procura assegurar a própria salvação ao expulsar demônios; a investigação de Angela envolve a morte da irmã. A sinopse do longa deve ser considerada separadamente do perfil dos quadrinhos.',6:'No filme, o protagonista tenta obter salvação por serviços prestados. A fé católica a entende como graça de Deus, acolhida com liberdade. O destino eterno de quem sofre ou morre por suicídio não pode ser presumido; a Igreja reconhece fatores que diminuem a culpabilidade e recomenda a esperança e a oração.',7:'Ef 2,8–9; CIC 1996; 2282–2283'},
 'nerd-kingdom-come-game':{5:'O estúdio Warhorse explica, em seu relato Welcome to Bohemia (2018), que combina pesquisa sobre a Boêmia de 1403, figuras históricas e liberdade para desenvolver a história ficcional de Henry. O jogo inclui instituições da Igreja medieval e um códice de informações históricas; a reconstrução tem escolhas de projeto e não equivale à documentação integral da história. A sequência de 2025 é uma obra distinta.'},
 'nerd-gene-wolfe':{5:'Gene Wolfe, convertido ao catolicismo na vida adulta, acompanha Severian, criado como torturador, em uma trajetória moral complexa. Na entrevista a Lawrence Person, o autor descreve Severian como figura cristã, não como representação de Cristo. Símbolos eucarísticos podem ser estudados como interpretação literária, sem tratar a narrativa como catequese ou declarar que ela foi escrita imediatamente após a conversão.'},
}
CLASS={
 'nerd-azrael':'Narrativa documentada pela DC; ordem religiosa inteiramente ficcional',
 'nerd-constantine':'Narrativa documentada; HQs e filme distintos; não catequese',
 'nerd-kingdom-come-game':'Contextualização histórica documentada pelo estúdio; reconstrução ficcional',
 'nerd-gene-wolfe':'Intenção autoral documentada por entrevista; interpretação literária católica',
}
def main(file):
 text=file.read_text(encoding='utf-8')
 a=text.index('<script id="atlas-fe-script">'); b=text.index('</script>',a); seg=text[a:b]
 names=['DATA','SOURCES','ONDE','EXTRA_SOURCES','CLASSIFICATION','FUNDAMENTOS_OFICIAIS']
 data={n:getconst(seg,n)[0] for n in names}
 rows,sources,where,extras,classes,refs=(data[n] for n in names)
 by={r[0]:r for r in rows}
 def link(id,key,src):
  assert id in by
  assert key not in sources or sources[key]==src,key
  sources[key]=src
  if key not in extras.setdefault(id,[]):extras[id].append(key)
 for key,(id,src) in PRIMARY.items():
  old=sources[key]
  legacy=key+'-consulta-anterior'
  if old!=src:
   assert 'wikipedia.org' in old[1] or 'wikiquote.org' in old[1],(key,old)
   link(id,legacy,old)
   sources[key]=src
  assert legacy in sources
 for id,s in MORE.items():
  for k,v in s.items():link(id,k,v)
 # Remove apenas vínculo duplicado à mesma URL; registro fonte permanece intacto.
 for key,(id,src) in PRIMARY.items():
  extras[id]=[k for k in extras[id] if sources[k][1]!=src[1]]
 for id,src in WHERE.items():
  old=where[id]
  if old!=src and old[1]:link(id,id+'-edicao-anterior',old)
  where[id]=src
 for id,changes in ROWS.items():
  for ix,val in changes.items():by[id][ix]=val
 # Novas referências doutrinárias sem remover as anteriores, nem duplicar URLs.
 id='nerd-constantine'
 for ref in catechism(by[id][7])+authorities(by[id]):
  # Atualiza o rótulo da mesma URL para que os novos números apareçam.
  refs[id]=[r for r in refs.get(id,[]) if r[1]!=ref[1]]+[ref]
 classes.update(CLASS)
 for n,v in data.items():seg=setconst(seg,n,v)
 out=text[:a]+seg+text[b:]
 if out!=text:file.write_text(out,encoding='utf-8')
 print(f'{len(rows)} fichas preservadas; {len(PRIMARY)} referências primárias, {sum(map(len,MORE.values()))} complementos, {len(WHERE)} catálogos, {len(ROWS)} resumos revisados.')
if __name__=='__main__':
 main(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'index.html')
