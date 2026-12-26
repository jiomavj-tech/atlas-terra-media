"""Corrige quatro fichas de cultura com verificação editorial/institucional direta."""
from pathlib import Path
from teologia_integrar import getconst,setconst
p=Path('index.html');s=p.read_text()
a=s.index('<script id="atlas-fe-script">');b=s.index('</script>',a)
seg=s[a:b];data=getconst(seg,'DATA')[0];sources=getconst(seg,'SOURCES')[0];extra=getconst(seg,'EXTRA_SOURCES')[0]
new={
'nerd-teresa': ['Diócesis de Málaga — retorno da relíquia a Ronda em 1º/9/2024', 'https://diocesismalaga.es/oracion/2014059613/la-mano-de-santa-teresa-regresa-a-ronda-tras-su-estudio-en-alba-de-tormes/'],
'nerd-leibowitz': ['Penguin Random House — sinopse oficial e biografia do autor', 'https://www.penguinrandomhouse.com/books/114888/a-canticle-for-leibowitz-by-walter-m-miller-jr/'],
'nerd-reino-amanha': ['DC — apresentação editorial de Kingdom Come e origens do título', 'https://www.dc.com/blog/2025-11-17/everything-you-need-to-know-about-kingdom-come'],
'nerd-saint-young-men': ['Kodansha — sinopse oficial da série e edição', 'https://kodansha.us/series/saint-young-men/']
}
for id,src in new.items():
    anterior=id+'-consulta-anterior'
    if sources[id]!=src:
        sources.setdefault(anterior,sources[id])
        sources[id]=src
    trail=extra.setdefault(id,[])
    if anterior in sources and anterior not in trail:trail.append(anterior)
rows={r[0]:r for r in data}
rows['nerd-teresa'][4]='Vingadores: Guerra Infinita (2018); relicário da mão de Santa Teresa, devolvido a Ronda em 2024 (fonte diocesana)'
rows['nerd-teresa'][5]='A semelhança visual entre o relicário em forma de mão e a manopla ficcional motivou comparações de fãs. Não foi localizada confirmação de que a peça tenha inspirado a criação da Marvel. A Diocese de Málaga documenta que a relíquia foi devolvida às carmelitas de Ronda em 1º de setembro de 2024, após estudo em Alba de Tormes; esta data não certifica sua localização atual.'
rows['nerd-leibowitz'][5]='Após a devastação nuclear, monges da Ordem de São Leibowitz preservam conhecimentos e documentos no deserto de Utah, segundo a sinopse da editora. A biografia editorial confirma que Miller serviu como operador de rádio e artilheiro de cauda na Segunda Guerra Mundial e participou da missão que destruiu a abadia de Monte Cassino.'
rows['nerd-reino-amanha'][5]='A DC confirma que o narrador Norman McCay, pastor idoso, foi inspirado no pai de Alex Ross, um ministro protestante. Ele é guiado pelo Espectro. A editora também atribui o título da HQ à oração do Pai-Nosso; as imagens apocalípticas são recursos da obra ficcional.'
rows['nerd-saint-young-men'][5]='A editora Kodansha descreve uma comédia de cotidiano em que Jesus e Buda dividem um apartamento em Tachikawa, Tóquio. Trata-se de uma premissa ficcional; as duas tradições religiosas não se reduzem à representação humorística. A classificação editorial inglesa é 16+, não uma aprovação doutrinária.'
for n,v in [('DATA',data),('SOURCES',sources),('EXTRA_SOURCES',extra)]:seg=setconst(seg,n,v)
p.write_text(s[:a]+seg+s[b:]);print('Quatro fichas de cultura: fonte diocesana/editorial direta e precisão textual.')
