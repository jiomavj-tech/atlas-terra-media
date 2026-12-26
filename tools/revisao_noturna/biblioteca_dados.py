"""Fichas e trilhas novas: títulos traduzidos apenas quando edição brasileira confirmada."""
BASE = 'https://www.tolkienestate.com/'
BR = 'https://harpercollins.com.br/'
HR = 'https://www.harperreach.com/products/'
FICCAO = 'Outros escritos — ficção e poesia'
ESTUDOS = 'Outros escritos — filologia e mito'
def r(id,title,original,year,editor,kind,note,url,source,group=FICCAO,digital=None,digitalLabel=None):
    row=dict(id=id,title=title,original=original,year=year,editor=editor,era='Fora da cronologia de Arda',note=note,url=url,source=source,topics=[],group=group,kind=kind,type='Livro')
    if digital: row.update(digital=digital,digitalLabel=digitalLabel)
    return row
ROWS = [
 r('perilousbook','Contos do Reino Perigoso','Tales from the Perilous Realm','1997; edição ampliada em 2008','J. R. R. Tolkien; edição ampliada ilustrada por Alan Lee','Antologia (inclui Tom Bombadil)','Reúne contos, poesia e, na edição ampliada, um ensaio sobre a fantasia. A coletânea inclui Bombadil, mas os demais contos não fazem parte da história de Arda. A edição brasileira anunciada pela editora tem e-book previsto para 29/01/2027. Confira a disponibilidade antes de adquirir.',BR+'collections/colecao-livros-tolkien/products/contos-do-reino-perigoso-coletanea-inedita-com-ilustracoes-e-posfacio-de-alan-lee-jrr-tolkien','HarperCollins Brasil — catálogo da edição ampliada',digital='https://www.kobo.com/br/pt/ebook/contos-do-reino-perigoso-coletanea-inedita-com-ilustracoes-e-posfacio-de-alan-lee',digitalLabel='E-book em português (Kobo; pré-venda verificada em 25/12/2026)'),
 r('treeleafbook','Árvore e Folha','Tree and Leaf','1964','J. R. R. Tolkien','Antologia de conto, poesia e ensaio','Um volume para compreender a relação entre arte, mito, imaginação e responsabilidade. A edição brasileira inclui Sobre Estórias de Fadas, Folha de Cisco, Mythopoeia e O Regresso de Beorhtnoth; não se trata de uma narrativa da Terra-média.',BR+'products/arvore-e-folha-jrr-tolkien?variant=41815571824806','HarperCollins Brasil — edição brasileira'),
 r('gilesbook',"Mestre Giles d’Aldeia",'Farmer Giles of Ham','1949','J. R. R. Tolkien','Conto humorístico','Uma pequena aventura de fantasia medieval que coloca em questão o prestígio, a fama e o heroísmo. Também consta da coletânea Contos do Reino Perigoso.',BR+'collections/infantojuvenil/products/mestre-giles-daldeia-jrr-tolkien','HarperCollins Brasil'),
 r('smithbook','Ferreiro do Bosque Maior','Smith of Wootton Major','1967','J. R. R. Tolkien','Conto de Faërie','Um conto sobre o encontro entre a vida cotidiana e o Reino das Fadas, propício à reflexão sobre dons e limites humanos. Integra Contos do Reino Perigoso.',BR+'products/ferreiro-do-bosque-maior-jrr-tolkien','HarperCollins Brasil'),
 r('roverbook','Roverando','Roverandom','1998','J. R. R. Tolkien; edição de Christina Scull e Wayne G. Hammond','Fantasia infantil','Uma aventura imaginada para os filhos de Tolkien, com um cão como protagonista. Também integra a edição ampliada de Contos do Reino Perigoso.',BR+'products/roverando-jrr-tolkien','HarperCollins Brasil'),
 r('christmasbook','Cartas do Papai Noel','Letters from Father Christmas','1976','J. R. R. Tolkien; seleção inicial por Baillie Tolkien','Cartas ilustradas de ficção','Cartas e desenhos que Tolkien preparou para os filhos em Natais sucessivos. Permitem observar o lado familiar e artístico do escritor; não pertencem ao legendário.',BR+'collections/livros-de-cristina-casagrande-56935/products/cartas-do-papai-noel-jrr-tolkien','HarperCollins Brasil'),
 r('blissbook','Mr Bliss','Mr Bliss','1982','J. R. R. Tolkien (texto e ilustrações)','Conto ilustrado','Obra infantil em que uma viagem de automóvel desencadeia situações cômicas. Uma edição posterior reproduz páginas manuscritas do autor.',HR+'mr-bliss-j-r-r-tolkien-9780008705312-2/','HarperCollins — edição em inglês'),
 r('bovadiumbook','Os Fragmentos de Bovadium','The Bovadium Fragments','2025; edição brasileira de 2026','J. R. R. Tolkien; edição de Christopher Tolkien; ensaio de Richard Ovenden','Sátira','Fragmentos ficcionais sobre uma cidade imaginária, inspirados por debates reais em Oxford. A sátira permite discutir os efeitos sociais e ambientais da tecnologia sem confundir o cenário com a Terra-média.',BR+'collections/livros-de-eduardo-boheme-60164/products/os-fragmentos-de-bovadium-uma-obra-satirica-inedita-de-jrr-tolkien-jrr-tolkienrichard-ovenden','HarperCollins Brasil — edição de 2026'),
 r('poemsbook','The Collected Poems of J. R. R. Tolkien','The Collected Poems of J. R. R. Tolkien','2024','J. R. R. Tolkien; edição de Christina Scull e Wayne G. Hammond','Poesia reunida — três volumes','Edição comentada da produção poética, que atravessa várias décadas da vida do autor. Contém poemas de naturezas diferentes, não somente versos do mundo ficcional de Arda.',HR+'the-collected-poems-of-j-r-r-tolkien-j-r-r-tolkien-9780008628826/','HarperCollins — edição em inglês'),
 r('sigurdbook','The Legend of Sigurd and Gudrún','The Legend of Sigurd and Gudrún','2009','J. R. R. Tolkien; edição de Christopher Tolkien','Recriação em verso','Dois poemas inspirados em tradições antigas nórdicas. A leitura ajuda a comparar a forma aliterativa e a visão heroica de fontes medievais com as de Tolkien, sem tratar as lendas como parte do seu mundo ficcional.',BASE+'writing/christopher-tolkien-the-legend-of-sigurd-and-gudrun/','Tolkien Estate — introdução do editor',ESTUDOS),
 r('arthurbook','The Fall of Arthur','The Fall of Arthur','2013','J. R. R. Tolkien; edição de Christopher Tolkien','Poema inacabado','Versos sobre a tradição literária arturiana, acompanhados de material editorial. O interesse está tanto no tema medieval quanto no modo de composição poética; é uma obra separada do legendário.',BASE+'writing/christopher-tolkien-the-fall-of-arthur/','Tolkien Estate — estudo do editor',ESTUDOS),
 r('beowulfbook','Beowulf: A Translation and Commentary','Beowulf: A Translation and Commentary, together with Sellic Spell','2014','J. R. R. Tolkien; edição de Christopher Tolkien','Tradução e comentário','Tradução inglesa em prosa de um poema medieval em inglês antigo, acompanhada de comentários do tradutor e de uma recriação em forma de conto. Não confundir o texto medieval com a tradução moderna, que tem direitos autorais próprios.',BASE+'scholarship/beowulf-a-translation-and-commentary-together-with-sellic-spell/','Tolkien Estate — introdução do editor',ESTUDOS),
 r('kullervobook','The Story of Kullervo','The Story of Kullervo','2015 (edição em livro)','J. R. R. Tolkien; edição de Verlyn Flieger','Recriação literária','Uma versão literária inspirada no Kalevala finlandês, relevante para entender antecedentes da história de Túrin. O personagem Kullervo e o seu mundo original não devem ser assimilados à história canônica de Arda.',HR+'the-story-of-kullervo-j-r-r-tolkien-9780008166724/','HarperCollins — edição em inglês',ESTUDOS),
 r('aotroubook','The Lay of Aotrou and Itroun','The Lay of Aotrou and Itroun','1945 (revista); edição em livro de 2016','J. R. R. Tolkien; edição de Verlyn Flieger','Poema de tradição bretã','Poema inspirado nas lendas medievais da Bretanha. A edição em livro acrescenta material poético relacionado e comentários, sem ser uma história situada na Terra-média.',HR+'the-lay-of-aotrou-and-itroun-j-r-r-tolkien-9780008202156/','HarperCollins — edição em inglês',ESTUDOS),
 r('maldonbook','A Batalha de Maldon e o Regresso de Beorhtnoth','The Battle of Maldon: together with The Homecoming of Beorhtnoth','2023','J. R. R. Tolkien; edição de Peter Grybauskas','Tradução e drama poético','Combina a tradução de um poema medieval, um drama em verso de Tolkien e estudos literários. É especialmente útil para estudar a diferença entre coragem, lealdade e imprudência em narrativas heroicas.',BR+'collections/livros-de-eduardo-boheme-kumamoto-59686/products/a-batalha-de-maldon-e-o-regresso-de-beorhtnoth-jrr-tolkien','HarperCollins Brasil',ESTUDOS),
 r('monstersbook','The Monsters and the Critics and Other Essays','The Monsters and the Critics and Other Essays','1983','J. R. R. Tolkien; edição de Christopher Tolkien','Ensaios acadêmicos','Coletânea de estudos sobre poesia medieval, tradução, línguas inventadas e teoria dos contos de fadas. Referência importante para estudar a formação intelectual do escritor.',BASE+'scholarship/tom-shippey-the-monsters-and-the-critics-and-other-essays/','Tolkien Estate — panorama de Tom Shippey',ESTUDOS),
 r('secretvicebook','A Secret Vice: Tolkien on Invented Languages','A Secret Vice: Tolkien on Invented Languages','2016 (edição crítica)','J. R. R. Tolkien; edição de Dimitra Fimi e Andrew Higgins','Filologia e criação linguística','Edição crítica da palestra de 1931, que permite examinar o papel da invenção linguística na construção de mitologias. Inclui textos de trabalho e notas, e não é um dicionário de élfico.',HR+'a-secret-vice-tolkien-on-invented-languages-j-r-r-tolkien-9780008131418/','HarperCollins — edição em inglês',ESTUDOS),
 r('gawainbook','Sir Gawain and the Green Knight, Pearl and Sir Orfeo','Sir Gawain and the Green Knight, Pearl and Sir Orfeo','1975','J. R. R. Tolkien; edição de Christopher Tolkien','Tradução de poemas medievais','Três traduções inglesas de textos medievais que permitem conhecer tradições literárias estudadas por Tolkien. Não são narrativas originais de Arda; as traduções modernas não se confundem com os originais medievais.',HR+'sir-gawain-and-the-green-knight-with-pearl-and-sir-orfeo-9780008393625/','HarperCollins — edição em inglês',ESTUDOS),
]
# Duas coletâneas são mistas: a classificação não deve apagar sua ligação explícita a Arda.
for row in ROWS:
    if row['id'] in {'perilousbook','poemsbook'}:
        row['era']='Coletânea mista — inclui poesia do legendário'
# Relacionamentos bibliográficos: não confundir antologia com obras inéditas ou uma só narrativa.
ROUTES = [
 dict(id='primeira',title='Primeira viagem pela Terra-média',intro='Ordem de leitura recomendada, não cronologia dos eventos. Deixe a história antiga e os apêndices para depois do romance se quiser evitar antecipações.',ids=['hobbit','lotr','silmarillion','unfinished']),
 dict(id='antigos',title='Primeira e Segunda Eras',intro='Comece pela síntese editorial. Depois, compare os Grandes Contos e a compilação da Segunda Era, que não substituem o texto principal por novas versões definitivas.',ids=['silmarillion','hurinbook','berenbook','gondolinbook','unfinished','numenorbook']),
 dict(id='manuscritos',title='Dos rascunhos à obra publicada',intro='Os doze volumes de A História da Terra-média mostram a formação do legendário. Leia-os como história textual, não como capítulos sucessivos do mesmo universo.',ids=[f'home{i:02}' for i in range(1,13)]+['naturebook','historyhobbit']),
 dict(id='fe',title='Imaginação, ética e arte',intro='Leituras literárias para refletir sobre mito, responsabilidade, coragem e escolhas. As relações cristãs podem ser estudadas em Fé e Filosofia; não presumem equivalência com a doutrina.',ids=['treeleafbook','perilousbook','smithbook','lettersbook','maldonbook','bovadiumbook']),
 dict(id='familia',title='Para ler em família',intro='Obras de formatos variados. Avalie a idade e maturidade do leitor; a inclusão em uma trilha não implica indicação universal.',ids=['hobbit','roverbook','blissbook','christmasbook','gilesbook','smithbook','bombadilbook']),
 dict(id='filologia',title='Mito, poesia e filologia',intro='Conheça tradições e ensaios que iluminam a técnica literária e linguística de Tolkien. As tradições nórdica e bretã, entre outras, não integram automaticamente Arda.',ids=['beowulfbook','gawainbook','maldonbook','sigurdbook','arthurbook','kullervobook','aotroubook','monstersbook','secretvicebook','poemsbook'])
]
READING_SOURCES = {
 'hobbit': (BASE+'writing/john-d-rateliff-the-hobbit/', 'Estudo de John D. Rateliff sobre O Hobbit'),
 'lotr': (BASE+'writing/the-lord-of-the-rings/', 'História da composição do romance'),
 'silmarillion': (BASE+'writing/christopher-tolkien-the-silmarillion/', 'Explicação editorial de Christopher Tolkien'),
 'unfinished': (BASE+'writing/christopher-tolkien-unfinished-tales-of-numenor-and-middle-earth/', 'Apresentação editorial de Christopher Tolkien'),
 'hurinbook': (BASE+'writing/the-children-of-hurin/', 'Tolkien Estate — contexto dos Grandes Contos'),
 'bombadilbook': (BASE+'writing/the-adventures-of-tom-bombadil-and-other-poetry/', 'Estudo de Daniel Lauzon sobre Bombadil e a poesia'),
 'treeleafbook': (BASE+'scholarship/verlyn-flieger-on-fairy-stories/', 'Verlyn Flieger sobre Sobre Estórias de Fadas'),
 'perilousbook': (BASE+'writing/priscilla-tolkien-leaf-by-niggle/', 'Priscilla Tolkien sobre Folha de Cisco'),
 'maldonbook': ('https://english.umd.edu/news/senior-lecturer-peter-grybauskas-edits-first-standalone-edition-jrr-tolkiens-battle-maldon-and','Universidade de Maryland — apresentação do trabalho de Peter Grybauskas'),
 'historybook': (BASE+'writing/david-bratman-the-history-of-middle-earth/', 'David Bratman sobre a história dos manuscritos'),
}
for i in ('lotrvol1','lotrvol2','lotrvol3'):
    READING_SOURCES[i] = READING_SOURCES['lotr']
for i in range(1,13):
    READING_SOURCES[f'home{i:02}'] = READING_SOURCES['historybook']

# A posse de um exemplar não marca automaticamente qualquer outra ficha.
# Indicar relações de sobreposição ajuda a evitar compras redundantes.
OVERLAPS = {
 'lotr': ('A edição integral reúne os três volumes do mesmo romance; não é necessário comprar outra edição para ter a narrativa completa.', ['lotrvol1','lotrvol2','lotrvol3']),
 'lotrvol1': ('É o primeiro volume do romance; quem tem uma edição integral já dispõe desta parte.', ['lotr']),
 'lotrvol2': ('É o segundo volume do romance; quem tem uma edição integral já dispõe desta parte.', ['lotr']),
 'lotrvol3': ('É o terceiro volume do romance; quem tem uma edição integral já dispõe desta parte.', ['lotr']),
 'perilousbook': ('A edição ampliada reúne obras que também aparecem nestas fichas e compartilha Folha de Cisco e Sobre Estórias de Fadas com Árvore e Folha. As edições podem ter comentários, traduções e ilustrações diferentes.', ['bombadilbook','gilesbook','smithbook','roverbook','treeleafbook']),
 'bombadilbook': ('Os poemas da coletânea também integram Contos do Reino Perigoso. Confira prefácios, variantes e ilustrações antes de adquirir outra edição.', ['perilousbook']),
 'gilesbook': ('O mesmo conto integra Contos do Reino Perigoso.', ['perilousbook']),
 'smithbook': ('O mesmo conto integra Contos do Reino Perigoso.', ['perilousbook']),
 'roverbook': ('O mesmo conto integra a edição ampliada de Contos do Reino Perigoso.', ['perilousbook']),
 'treeleafbook': ('Folha de Cisco e o ensaio sobre contos de fadas aparecem também na edição ampliada de Contos do Reino Perigoso. O ensaio aparece igualmente em The Monsters and the Critics; o poema do Regresso de Beorhtnoth aparece na edição dedicada a Maldon.', ['perilousbook','monstersbook','maldonbook']),
 'maldonbook': ('Árvore e Folha na edição brasileira inclui O Regresso de Beorhtnoth. Este volume de 2023 acrescenta a tradução, comentários e outros materiais.', ['treeleafbook']),
 'monstersbook': ('Inclui os ensaios Sobre Estórias de Fadas e A Secret Vice. A edição crítica dedicada a A Secret Vice traz material adicional.', ['treeleafbook','secretvicebook']),
 'secretvicebook': ('O ensaio já consta da coletânea acadêmica de 1983; a edição crítica dedicada é ampliada.', ['monstersbook']),
}
# Referências institucionais adicionais para datas/edições que a ficha da editora atual
# não explicita. Os títulos em inglês permanecem assim quando a edição PT não foi confirmada.
DATES_SOURCES = {
 'perilousbook': ('https://obnb.uk/p6722152-tales-from-the-perilous-realm','Bibliografia Nacional Britânica — primeira edição de 1997'),
 'treeleafbook': (BASE+'writing/priscilla-tolkien-leaf-by-niggle/','Tolkien Estate — publicação de 1945 e edição de 1964'),
 'gilesbook': (BASE+'life/timeline-1892-1949/','Tolkien Estate — cronologia do autor'),
 'smithbook': (BASE+'life/timeline-1950-2018/','Tolkien Estate — cronologia editorial'),
 'roverbook': (BASE+'life/timeline-1950-2018/','Tolkien Estate — primeira edição de 1998'),
 'christmasbook': (BASE+'life/timeline-1950-2018/','Tolkien Estate — primeira seleção publicada em 1976'),
 'blissbook': (BASE+'life/timeline-1950-2018/','Tolkien Estate — primeira edição de 1982'),
 'bovadiumbook': ('https://iucat.iu.edu/iui/22028582','Indiana University — registro da edição original de 2025'),
 'kullervobook': (BASE+'life/timeline-1950-2018/','Tolkien Estate — edição em livro de 2015'),
 'sigurdbook': (BASE+'life/timeline-1950-2018/','Tolkien Estate — publicação de 2009'),
 'arthurbook': (BASE+'life/timeline-1950-2018/','Tolkien Estate — publicação de 2013'),
 'beowulfbook': (BASE+'life/timeline-1950-2018/','Tolkien Estate — publicação de 2014'),
}

# Textos antigos e traduções de terceiros disponíveis legalmente, nunca edição/tradução de Tolkien.
# Alguns são paralelos tradicionais (não afirmar que Tolkien consultou precisamente aquela edição).
OPEN_READS = {
 'beowulfbook': [
   ('https://www.gutenberg.org/ebooks/16328','Beowulf — tradução inglesa de J. Lesslie Hall, 1892 (Project Gutenberg; leitura e EPUB gratuitos)')
 ],
 'sigurdbook': [
   ('https://www.gutenberg.org/ebooks/73533','Edda Poética — tradução inglesa de Henry Adams Bellows, 1923 (Gutenberg; leitura e EPUB gratuitos)'),
   ('https://www.gutenberg.org/ebooks/1152','Völsunga Saga — tradução inglesa de William Morris e Eiríkr Magnússon, de 1870 (Gutenberg; leitura e EPUB gratuitos)')
 ],
 'arthurbook': [
   ('https://www.gutenberg.org/ebooks/1251','Le Morte d’Arthur de Thomas Malory — vol. 1, texto inglês (Gutenberg; leitura e EPUB gratuitos)'),
   ('https://www.gutenberg.org/ebooks/1252','Le Morte d’Arthur de Thomas Malory — vol. 2, texto inglês (Gutenberg; leitura e EPUB gratuitos)')
 ],
 'kullervobook': [
   ('https://www.gutenberg.org/ebooks/5186','Kalevala — tradução inglesa de John Martin Crawford, 1888 (Gutenberg; leitura e EPUB gratuitos)')
 ],
 'aotroubook': [
   ('https://fr.wikisource.org/wiki/Barzaz_Breiz/1846/Le_Seigneur_Nann_et_la_F%C3%A9e/Bilingue','Tradição bretã comparável: Le Seigneur Nann et la Fée — Barzaz Breiz, edição de 1846 (bretão e francês; Wikisource)')
 ],
 'maldonbook': [
   ('https://en.wikisource.org/wiki/The_Battle_of_Maldon','The Battle of Maldon — texto medieval em inglês antigo, edição de J. W. Bright de 1913 (Wikisource)'),
   ('https://lightspill.com/poetry/oe/maldon.html','The Battle of Maldon — tradução inglesa de Jonathan A. Glenn, 1982 (leitura gratuita no site do tradutor; direitos reservados, não redistribuir)')
 ],
 'gawainbook': [
   ('https://www.gutenberg.org/ebooks/66084','Sir Gawain and the Green Knight — recriação em prosa inglesa de Jessie L. Weston, 1898 (Gutenberg; leitura e EPUB gratuitos)'),
   ('https://commons.wikimedia.org/wiki/File%3APearl%2C_an_English_poem_of_the_14th_century%3B_%28IA_englishpoempearl00gollrich%29.pdf','Pearl — edição de Israel Gollancz, 1891, texto medieval e versão inglesa (Wikimedia Commons; PDF digitalizado)'),
   ('https://en.wikisource.org/wiki/Sir_Orfeo,_Adapted_From_the_Middle_English','Sir Orfeo — adaptação inglesa de Edward Eyre Hunt, 1909 (Wikisource; leitura, EPUB e PDF)')
 ],
}
