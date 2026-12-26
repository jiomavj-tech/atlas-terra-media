"""Segundo lote: filologia, arte original, edição comentada e estudos de terceiros.
Os volumes são referências bibliográficas; nenhuma imagem, texto ou PDF protegido é copiado."""
TE='https://www.tolkienestate.com/'
HR='https://www.harperreach.com/products/'
BR='https://harpercollins.com.br/'
BOD='https://bodleianshop.co.uk/'
BRATMAN=TE+'writing/studies-in-english-on-the-works-of-j-r-r-tolkien/'
SHIPPEY=TE+'scholarship/tom-shippey-translations-and-scholarly-editions-of-medieval-texts/'
ACA='Obra acadêmica/artística de Tolkien'
SEC='Estudo sobre Tolkien'
FIL='Tolkien — trabalhos de filologia'
ART='Tolkien — arte e antologias'
BIO='Sobre Tolkien — biografias e contexto'
CRIT='Sobre Tolkien — crítica e bibliografia'
MAP='Sobre Tolkien — arte e mapas'
MYTHBOX=HR+'myths-and-legends-boxed-set-2-the-old-english-exodus-finn-and-hengest-the-story-of-kullervo-the-lay-of-aotrou-itroun-the-battle-of-maldon-j-r-r-tolkien-9780008795184/'
EDITORBIB='https://www.hammondandscull.com/biblios.html'
def rec(id,title,original,year,editor,kind,era,note,url,source,group,type):
 return dict(id=id,title=title,original=original,year=year,editor=editor,kind=kind,era=era,note=note,url=url,source=source,topics=[],group=group,type=type)
ROWS=[
 rec('academ_vocab','A Middle English Vocabulary','A Middle English Vocabulary','1922','J. R. R. Tolkien — autor do glossário; obra de leitura associada organizada por Kenneth Sisam','Glossário de inglês médio','Filologia histórica','Ferramenta de leitura para estudantes de textos medievais em inglês médio. Não é um dicionário de Quenya ou Sindarin e não constitui uma obra de ficção.',TE+'life/timeline-1892-1949/','Tolkien Estate — cronologia acadêmica',FIL,ACA),
 rec('academ_gawain1925','Sir Gawain and the Green Knight — edição crítica de 1925','Sir Gawain and the Green Knight (edição crítica de Tolkien e Gordon)','1925; revisão de Norman Davis em 1967','Poema anônimo; edição crítica de J. R. R. Tolkien e E. V. Gordon','Edição filológica em inglês médio','Filologia histórica','Edição de estudo do poema medieval, com atenção ao texto e à linguagem originais. Não confundir com a tradução inglesa moderna de Tolkien publicada com Pearl e Sir Orfeo em 1975.',SHIPPEY,'Tolkien Estate — estudo de Tom Shippey',FIL,ACA),
 rec('academ_ancrene','Ancrene Wisse','Ancrene Wisse: The English Text of the Ancrene Riwle','1962','Tratado medieval anônimo; edição de J. R. R. Tolkien a partir do manuscrito Cambridge, Corpus Christi College 402','Edição filológica de texto religioso','Espiritualidade cristã medieval','Texto de orientação para mulheres que abraçavam a vida de reclusão religiosa. O trabalho de Tolkien é editorial e filológico; não equivale a uma regra religiosa escrita por ele nem a um documento do Magistério atual.', 'https://obnb.uk/p76385-ancrene-wisse-the-english-text-of-the-ancrene-riwle-edited-from-ms-corpus-christi-college-cambridge-402','Bibliografia Nacional Britânica — registro de 1962',FIL,ACA),
 rec('academ_exodus','The Old English Exodus','The Old English Exodus: Text, Translation and Commentary','1981 (data bibliográfica); reedição em 2026','Poema anônimo; edição, tradução e notas de J. R. R. Tolkien; organização póstuma de Joan Turville-Petre','Tradução e comentário filológico','Poesia bíblica anglo-saxônica','Estudo acadêmico de um poema medieval sobre o Êxodo bíblico, organizado a partir de aulas e notas de Tolkien. A coletânea Myths and Legends 2 inclui uma reedição; não se trata de um livro sobre a Segunda Era ou de uma Bíblia traduzida por Tolkien.', 'https://obnb.uk/p12597213-the-old-english-exodus-text-translation-and-commentary','Bibliografia Nacional Britânica — registro de 1981',FIL,ACA),
 rec('academ_finn','Finn and Hengest','Finn and Hengest: The Fragment and the Episode','1982','J. R. R. Tolkien — estudo; edição póstuma de Alan Bliss','Estudo de poesia e história medieval','Filologia histórica','Investiga a relação entre episódios de Beowulf e o fragmento de Finnsburg, além de uma hipótese histórica sobre as tradições subjacentes. A hipótese de Tolkien pertence à discussão acadêmica, não à história imaginária da Terra-média.', 'https://obnb.uk/p10022689-finn-and-hengest-the-fragment-and-the-episode','Bibliografia Nacional Britânica — registro de 1982',FIL,ACA),
 rec('art_pictures','Pictures by J. R. R. Tolkien','Pictures by J.R.R. Tolkien','1979; edição ampliada de 1992','J. R. R. Tolkien — artista; Christopher Tolkien — seleção e comentários','Álbum de desenhos e pinturas','Arte original do autor','Reúne imagens anteriormente publicadas e materiais selecionados por Christopher Tolkien. A edição de 1992 foi ampliada; há sobreposição parcial com outros álbuns e estudos de arte.', 'https://obnb.uk/p8051008-pictures-by-jrrtolkien','Bibliografia Nacional Britânica — registro de 1992 e primeira edição de 1979',ART,ACA),
 rec('art_hobbit','The Art of The Hobbit','The Art of The Hobbit by J.R.R. Tolkien','2011','J. R. R. Tolkien — artista; Wayne G. Hammond e Christina Scull — editores','Álbum de arte original','Arte produzida para O Hobbit','Reúne desenhos, estudos preliminares, mapas de trabalho, pinturas e variantes produzidas pelo próprio Tolkien para O Hobbit. Algumas imagens são etapas do processo de composição, não descrições finais da geografia de Arda.',HR+'the-art-of-the-hobbit-j-r-r-tolkien-9780008601423/','HarperCollins — edição de 2023',ART,ACA),
 rec('art_lotr','The Art of The Lord of the Rings','The Art of The Lord of the Rings by J.R.R. Tolkien','2015','J. R. R. Tolkien — artista; Wayne G. Hammond e Christina Scull — editores','Álbum de arte original','Arte produzida para O Senhor dos Anéis','Documenta desenhos, rascunhos e mapas que acompanharam a escrita do romance. Distingue-se das ilustrações de filmes e de interpretações visuais feitas por artistas posteriores.',HR+'the-art-of-the-lord-of-the-rings-j-r-r-tolkien-9780008105754/','HarperCollins — edição de 2015',ART,ACA),
 rec('anth_reader','The Tolkien Reader','The Tolkien Reader','1966','J. R. R. Tolkien — autor; coletânea editorial','Antologia de obras já publicadas','Antologia mista, com poesia da Terra-média','Coletânea que reúne textos já disponíveis em Árvore e Folha, As Aventuras de Tom Bombadil, Mestre Giles d’Aldeia e O Regresso de Beorhtnoth. Não acrescente essas narrativas como se fossem novas obras independentes.', 'https://www.penguinrandomhouse.com/books/179230/the-tolkien-reader-by-jrr-tolkien/','Penguin Random House — edição de 1986',ART,ACA),
 rec('study_carpenter','J.R.R. Tolkien: Uma Biografia','J.R.R. Tolkien: A Biography','1977','Humphrey Carpenter — autor; Ronald Kyrmse — tradutor da edição brasileira','Biografia autorizada','Vida e contexto do autor','Apresenta a infância, a formação, a vida familiar e acadêmica e o percurso de composição das obras literárias. É um relato biográfico de Carpenter baseado em documentos e entrevistas, não uma autobiografia de Tolkien.',BR+'collections/biografias-e-memorias/products/jrr-tolkien-uma-biografia-humphrey-carpenter','HarperCollins Brasil',BIO,SEC),
 rec('study_garth','Tolkien e a Grande Guerra','Tolkien and the Great War: The Threshold of Middle-earth','2003','John Garth — autor; Ronald Kyrmse — tradutor da edição brasileira','Pesquisa biográfica','Primeira Guerra Mundial e surgimento do legendário','Investiga a juventude do autor, suas amizades e a escrita durante o período da Grande Guerra. As relações propostas entre experiência histórica e ficção devem ser lidas como estudo biográfico, sem transformar a narrativa em alegoria obrigatória.',BR+'products/tolkien-e-a-grande-guerra-john-garth','HarperCollins Brasil',BIO,SEC),
 rec('study_inklings','The Inklings','The Inklings: C. S. Lewis, J. R. R. Tolkien, Charles Williams and Their Friends','1978','Humphrey Carpenter — autor','Biografia coletiva','Literatura e amizades em Oxford','Estudo do círculo de escritores de Oxford, útil para compreender o ambiente intelectual em que os textos eram lidos e discutidos. Não significa que os Inklings possuíam uma única posição religiosa ou literária.', 'https://obnb.uk/p10022409-the-inklings-cs-lewis-jrr-tolkien-charles-williams-and-their-friends','Bibliografia Nacional Britânica — registro de 1978',BIO,SEC),
 rec('study_artist','J. R. R. Tolkien: Artist and Illustrator','J.R.R. Tolkien: Artist and Illustrator','1995','Wayne G. Hammond e Christina Scull — autores','Estudo ilustrado','Desenvolvimento artístico do escritor','Estudo interpretativo de toda a vida artística de Tolkien, da infância à produção madura. Embora reproduza obras do autor, seu texto crítico pertence aos pesquisadores.',HR+'j-r-r-tolkien-artist-and-illustrator-wayne-g-hammondchristina-scull-9780261103603/','HarperCollins — edição de 1998',MAP,SEC),
 rec('study_maker','Tolkien: Maker of Middle-earth','Tolkien: Maker of Middle-earth','2018','Catherine McIlwaine — editora e autora; vários colaboradores','Catálogo de exposição e estudos','Arquivos e processo criativo','Catálogo da exposição da Bodleian Library, reúne ensaios de estudiosos e reproduções documentais de manuscritos, imagens e cartas. Não é uma nova narrativa literária escrita por Tolkien.',BOD+'products/tolkien-maker-of-middle-earth-hardback','Bodleian Libraries — editora e acervo',MAP,SEC),
 rec('study_readerscomp','The Lord of the Rings: A Reader’s Companion','The Lord of the Rings: A Reader’s Companion','2005; terceira edição em 2014','Wayne G. Hammond e Christina Scull — autores; inclui material de Tolkien','Comentário textual','Estudo do romance','Referência por capítulos para acompanhar alterações textuais, fontes, nomes e dúvidas de leitura. Não contém o romance completo. Pode antecipar acontecimentos, portanto convém consultá-lo após ler o trecho correspondente.',HR+'the-lord-of-the-rings-a-readers-companion-wayne-g-hammondchristina-scull-9780007556908/','HarperCollins — edição de 2014',CRIT,SEC),
 rec('study_companionguide','The J.R.R. Tolkien Companion and Guide','The J.R.R. Tolkien Companion and Guide','2006; edição revista em três volumes em 2017','Christina Scull e Wayne G. Hammond — autores','Obra de referência biográfica e literária','Estudo de vida e obra','Guia de consulta com cronologia biográfica e estudos de temas, pessoas, lugares, escritos e edições. O link editorial aponta para o volume 1, Chronology, da edição revista; a coleção de 2017 também inclui o Reader’s Guide em dois volumes.',HR+'the-j-r-r-tolkien-companion-and-guide-boxed-set-wayne-g-hammondchristina-scullj-r-r-tolkien-9780008214517/','HarperCollins — vol. 1 da edição de 2017',CRIT,SEC),
 rec('study_fonstad','O Atlas da Terra-média (Karen Wynn Fonstad)','The Atlas of Middle-earth','1981; edição revista em 1991','Karen Wynn Fonstad — autora e cartógrafa; Cristina Casagrande — tradutora da edição brasileira','Atlas de reconstrução cartográfica','Geografia literária interpretada','Reconstrução cartográfica a partir de descrições e mapas literários. Plantas, escalas e propostas de conciliação são hipóteses da cartógrafa e devem ser diferenciadas das informações explicitamente desenhadas ou escritas por Tolkien.',BR+'products/o-atlas-da-terra-media-karen-wynn-fonstad','HarperCollins Brasil — catálogo da edição brasileira',MAP,SEC),
 rec('study_foster','The Complete Guide to Middle-earth','The Complete Guide to Middle-earth','1978; ampliação de A Guide to Middle-earth (1971)','Robert Foster — autor; Ted Nasmith — ilustrador da edição de 2022','Enciclopédia de referência','Estudo do legendário','Guia de personagens, acontecimentos, lugares e vocabulário baseado em obras publicadas até o período de sua elaboração. Textos póstumos mais recentes precisam de consulta própria; uma enciclopédia de terceiro não substitui os escritos de Tolkien.',HR+'the-complete-guide-to-middle-earth-the-definitive-guide-to-the-world-of-jrr-tolkien-robert-foster-9780008537814/','HarperCollins — edição ilustrada de 2022',CRIT,SEC),
 rec('study_shippey','The Road to Middle-earth','The Road to Middle-earth','1982; edição revista em 2003','Tom Shippey — autor','Crítica literária e filologia','Tradições medievais e criação ficcional','Estudo das raízes linguísticas, literárias e filosóficas de Tolkien e da relação entre sua formação acadêmica e sua ficção. As análises são propostas críticas de Shippey, e não declarações doutrinárias ou literárias de Tolkien.',BRATMAN,'Tolkien Estate — bibliografia crítica de David Bratman',CRIT,SEC),
 rec('study_bibliography','J.R.R. Tolkien: A Descriptive Bibliography','J.R.R. Tolkien: A Descriptive Bibliography','1993','Wayne G. Hammond — autor; Douglas A. Anderson — colaboração','Bibliografia descritiva','História editorial','Catálogo histórico de publicações, edições, detalhes físicos e traduções disponíveis até o período de compilação. Útil para reconhecer edições sobrepostas, mas não cobre os lançamentos posteriores a 1993.',EDITORBIB,'Site oficial de Wayne G. Hammond e Christina Scull — bibliografia dos autores',CRIT,SEC),
]
SOURCES={
 'academ_vocab':(TE+'life/biography/','Tolkien Estate — glossário de 1922'),
 'academ_gawain1925':(TE+'scholarship/tom-shippey-j-r-r-tolkien-and-philology/','Tolkien Estate — método filológico e edição de 1925 (pode conter spoilers)'),
 'academ_ancrene':(SHIPPEY,'Tolkien Estate — estudos de textos medievais'),
 'academ_exodus':(MYTHBOX,'HarperCollins — box que inclui a reedição de 2026'),
 'academ_finn':(MYTHBOX,'HarperCollins — box que inclui Finn and Hengest'),
 'art_pictures':(TE+'writing/christina-scull-wayne-g-hammond-tolkiens-art/','Tolkien Estate — comentário sobre a arte e seus álbuns'),
 'art_hobbit':(TE+'painting/the-hobbit/','Tolkien Estate — galeria oficial de O Hobbit (pode conter spoilers)'),
 'art_lotr':(TE+'painting/the-lord-of-the-rings/','Tolkien Estate — galeria oficial do romance (pode conter spoilers)'),
 'anth_reader':('https://www.penguinrandomhouse.com/books/179206/the-hobbit-by-jrr-tolkien/teachers-guide/','Guia didático da editora — referência a The Tolkien Reader de 1966'),
 'study_carpenter':(BRATMAN,'Tolkien Estate — bibliografia crítica'),
 'study_garth':(BRATMAN,'Tolkien Estate — bibliografia crítica'),
 'study_inklings':(BRATMAN,'Tolkien Estate — bibliografia crítica'),
 'study_artist':(TE+'writing/christina-scull-wayne-g-hammond-tolkiens-art/','Ensaio gratuito dos autores no Tolkien Estate (pode conter spoilers)'),
 'study_maker':(EDITORBIB,'Bibliografia dos colaboradores — participação na exposição de 2018'),
 'study_readerscomp':(EDITORBIB,'Bibliografia dos autores, edições de 2005, 2008 e 2014'),
 'study_companionguide':(BRATMAN,'Tolkien Estate — composição da edição revista em três volumes'),
 'study_fonstad':(BRATMAN,'Tolkien Estate — edição original e revisão de 1991'),
 'study_foster':(BRATMAN,'Tolkien Estate — alcance da enciclopédia e edição de 1978'),
 'study_shippey':(SHIPPEY,'Tolkien Estate — ensaio gratuito de Tom Shippey'),
 'study_bibliography':(BRATMAN,'Tolkien Estate — descrição da bibliografia de 1993'),
}
OPEN={
 'academ_gawain1925':[
 ('https://www.gutenberg.org/ebooks/14568','Texto medieval em inglês médio — edição de Richard Morris (Project Gutenberg; não é a edição Tolkien/Gordon)'),
 ('https://www.gutenberg.org/ebooks/66084','Recriação inglesa de Jessie L. Weston, 1898 (Project Gutenberg)')],
 'academ_ancrene':[
 ('https://commons.wikimedia.org/wiki/File%3AThe_ancren_riwle_-_a_treatise_on_the_rules_and_duties_of_monastic_life_%28IA_ancrenriwletreat00mortuoft%29.pdf','Ancrene Riwle — edição e tradução de James Morton, 1853 (PDF de domínio público; manuscrito diferente daquele editado por Tolkien)')],
 'academ_exodus':[
 ('https://books.google.com/books/about/Caedmon_s_metrical_paraphrase_of_parts_o.html?id=sPsGAAAAQAAJ','Poemas bíblicos anglo-saxônicos — edição e tradução de Benjamin Thorpe, 1832 (Google Books; edição anterior, não Tolkien)')],
 'academ_finn':[
 ('https://en.wikisource.org/wiki/The_Oldest_English_Epic/Chapter_2','O fragmento de Finnsburg — tradução inglesa de Francis Barton Gummere, edição de 1909 (Wikisource)'),
 ('https://www.gutenberg.org/ebooks/16328','Beowulf — tradução inglesa de J. Lesslie Hall, 1892 (Project Gutenberg; inclui o episódio de Finn)')]
}
# Não renderizar links de galeria como se fossem PDFs completos dos álbuns.
GALLERIES={
 'art_pictures':(TE+'painting/','Galeria artística oficial: seleção de imagens (direitos reservados; não é o álbum integral)'),
 'art_hobbit':(TE+'painting/the-hobbit/','Seleção oficial de ilustrações do autor (não é o álbum integral)'),
 'art_lotr':(TE+'painting/maps/','Seleção oficial de mapas desenhados por Tolkien (não é o álbum integral)'),
 'study_artist':(TE+'painting/calligraphy/','Seleção oficial de caligrafias (direitos reservados)'),
 'study_fonstad':(TE+'painting/maps/','Compare com os mapas originais de Tolkien disponíveis no Tolkien Estate')
}
OVERLAPS={
 'academ_gawain1925':('A edição crítica em inglês médio é diferente da tradução em inglês moderno publicada em 1975.', ['gawainbook']),
 'academ_exodus':('A edição de 2026 integra um box com outras obras cadastradas; não se trata de trabalho independente adicional.', ['academ_finn','kullervobook','aotroubook','maldonbook']),
 'academ_finn':('Também incluído no box Myths and Legends 2, com quatro outras obras cadastradas.', ['academ_exodus','kullervobook','aotroubook','maldonbook']),
 'art_pictures':('Há desenhos em comum com outros álbuns. A seleção e os comentários variam; compare os índices e as edições.', ['art_hobbit','art_lotr','study_artist']),
 'ant_reader':('A coletânea reúne textos que se encontram nas fichas abaixo, em diferentes combinações.', ['treeleafbook','bombadilbook','gilesbook','maldonbook','perilousbook']),
 'study_readerscomp':('O guia comenta o romance, mas não o substitui; há edição em caixa que o reúne aos três volumes.', ['lotr']),
}
# Chave da antologia precisa coincidir com o ID usado no catálogo.
OVERLAPS['anth_reader']=OVERLAPS.pop('ant_reader')
ROUTES=[
 dict(id='filologo',title='Tolkien filólogo: fontes históricas',intro='Estude primeiro os textos antigos em edições separadas. Compare o método de Tolkien como editor, tradutor e pesquisador, sem confundir obras medievais com ficção de Arda.',ids=['academ_vocab','academ_gawain1925','academ_ancrene','academ_exodus','academ_finn','beowulfbook','maldonbook','monstersbook','secretvicebook']),
 dict(id='arteoriginal',title='A arte e os mapas: criação e interpretação',intro='Comece pelas coleções de desenhos do próprio Tolkien, depois consulte estudos e reconstruções. A galeria oficial mostra apenas uma seleção e não autoriza copiar o álbum integral.',ids=['art_pictures','art_hobbit','art_lotr','study_artist','study_maker','study_fonstad']),
 dict(id='critica',title='Vida, crítica e referências de Tolkien',intro='As biografias, comentários e enciclopédias a seguir foram escritos por estudiosos. Use suas conclusões como interpretação e confira as afirmações literárias nas próprias obras de Tolkien.',ids=['study_carpenter','study_garth','study_inklings','study_readerscomp','study_companionguide','study_foster','study_shippey','study_bibliography']),
]
