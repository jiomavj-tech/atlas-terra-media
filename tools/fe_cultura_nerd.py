"""Acrescenta ao módulo Fé, Filosofia e Teologia os temas da pesquisa
"Fé por trás das capas" (dezembro de 2026): três temas novos de Tolkien e a
área "Cultura nerd" (HQs, animes, games e ficção científica).

Faz só substituições pontuais no index.html e confere que cada trecho de
referência aparece uma única vez. Rodar de novo não duplica nada.

Uso: python tools/fe_cultura_nerd.py [index.html]

Atenção: tools/fe_tolkien.py regrava o módulo inteiro. Se rodar aquele script,
rode este logo depois para recolocar os temas novos.
"""
import json
import pathlib
import re
import sys

ARQ = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "index.html")

# [id, área, título, personagens, fonte, contexto, interpretação, fundamentação, pergunta, chave da fonte]
NOVOS = [
    ["tolkien-jonas", "Biografia", "Tolkien, tradutor do Livro de Jonas", "J. R. R. Tolkien",
     "The Jerusalem Bible (1966); Journal of Inklings Studies 4(2), 2014",
     "Tolkien entrou para a equipe de escritores católicos da Bíblia de Jerusalém em inglês e traduziu o Livro de Jonas, a partir do texto francês. Os editores alteraram a tradução dele; o texto original só foi publicado em 2014.",
     "O filólogo que inventou línguas pôs o mesmo ofício a serviço da Sagrada Escritura na Igreja. Ser tradutor de um livro bíblico não faz dele exegeta, mas mostra a fé vivida também no trabalho.",
     "Jn 1–4; Dei Verbum 22",
     "Por que traduzir a Bíblia exige ao mesmo tempo ciência e fé?", "nerd-jonas"],
    ["tolkien-ataremma", "Filologia", "O Pai-Nosso e a Ave-Maria em quenya", "J. R. R. Tolkien",
     "Vinyar Tengwar nº 43",
     "Tolkien traduziu o Pai-Nosso para o quenya (“Átaremma i ëa han ëa…”), em seis versões publicadas depois de sua morte na revista Vinyar Tengwar nº 43, e também a Ave-Maria (“Aia María”).",
     "O autor levou as orações da Igreja para a língua que criou. Essas traduções não fazem parte da narrativa nem são textos litúrgicos aprovados; mostram como fé e invenção linguística conviviam em Tolkien.",
     "Mt 6,9–13; Lc 1,28.42; CIC 2759–2865",
     "O que significa rezar numa língua criada para contar histórias?", "nerd-ataremma"],
    ["addisons-walk", "Biografia", "Addison’s Walk: o mito que aconteceu", "J. R. R. Tolkien; C. S. Lewis; Hugo Dyson",
     "Carta de C. S. Lewis a Arthur Greeves, 18 de outubro de 1931",
     "Na noite de 19 para 20 de setembro de 1931, no Magdalen College, em Oxford, Tolkien e Dyson conversaram com Lewis sobre mitos. Em 28 de setembro Lewis aceitou a divindade de Cristo; ao amigo escreveu que “a história de Cristo é simplesmente um mito verdadeiro”.",
     "Para Tolkien, os mitos humanos refletem de longe uma verdade que no Evangelho aconteceu na história. Lewis tornou-se cristão anglicano, não católico.",
     "Jo 1,14; CIC 456–460",
     "Por que a Encarnação torna o Evangelho diferente de todos os outros mitos?", "nerd-addison"],
    ["nerd-aslan", "Cultura nerd", "Aslan: Cristo em Nárnia, por “suposição”", "Aslan; Edmundo; Lúcia; Susana",
     "As Crônicas de Nárnia (C. S. Lewis); cartas de dezembro de 1958 e março de 1961",
     "Lewis explicou que Aslan não é alegoria, mas uma resposta imaginária à pergunta “como Cristo seria num mundo como Nárnia?”. A morte e a ressurreição de Aslan e a traição e a redenção de Edmundo são os paralelos mais claros.",
     "A “suposição” de Lewis se aproxima da distinção de Tolkien entre alegoria e aplicabilidade. Lewis era anglicano; a leitura católica reconhece ali a lógica do sacrifício redentor.",
     "CIC 599–618; Mc 10,45",
     "Qual a diferença entre uma alegoria e uma “suposição” como a de Lewis?", "nerd-narnia"],
    ["nerd-chesterton", "Cultura nerd", "Chesterton e os dragões que podem ser vencidos", "G. K. Chesterton; Neil Gaiman",
     "Tremendous Trifles (1909), ensaio “The Red Angel”; O Homem Eterno (1925)",
     "A frase “contos de fadas são mais que verdade: não porque dizem que dragões existem, mas porque dizem que dragões podem ser vencidos” é a forma de Neil Gaiman (Coraline, 2004). O original de Chesterton diz que a criança já conhece o dragão e que o conto de fadas lhe dá um São Jorge para matá-lo. Lewis disse que O Homem Eterno o ajudou a ver sentido na história cristã.",
     "O medo é real, e a esperança também. Chesterton, convertido ao catolicismo, via nos contos de fadas uma educação para a coragem e para a confiança no bem.",
     "Ap 12,7–9",
     "Por que uma criança precisa de histórias em que o dragão é vencido?", "nerd-chesterton"],
    ["nerd-destino", "Cultura nerd", "Doutor Destino e a Vera Cruz", "Doutor Destino; Drácula",
     "Captain Britain and MI13 nº 10 (Marvel, fevereiro de 2009), Paul Cornell e Leonard Kirk",
     "Num encontro na Lua, Drácula pede apoio para invadir a Grã-Bretanha. Destino recusa e avisa que sua armadura tem lascas da Vera Cruz, o que o deixa imune a vampiros. A fala aparece só nessa revista.",
     "No quadrinho, a relíquia funciona como blindagem. Para a Igreja, relíquia não é amuleto: ela é venerada como sinal da graça de Deus na vida dos santos, e todo poder vem de Deus.",
     "CIC 1674; Concílio de Trento, Sessão XXV",
     "Qual a diferença entre venerar uma relíquia e usar um amuleto?", "nerd-destino"],
    ["nerd-teresa", "Cultura nerd", "A manopla de Thanos e a mão de Santa Teresa", "Thanos; Santa Teresa de Jesus (de Ávila)",
     "Vingadores: Guerra Infinita (2018); relicário da mão incorrupta, Ronda, Espanha",
     "Em 2018, fãs notaram que o relicário da mão esquerda incorrupta de Santa Teresa d’Ávila (não Santa Teresinha) lembra a manopla de Thanos. A Marvel e os autores nunca confirmaram ligação. A mão foi separada em 1582, chegou a Ronda em 1924 e ficou com Franco de 1937 a 1975.",
     "A manopla promete poder absoluto a quem a usa. A relíquia não tem poder próprio: os santos intercedem por nós junto a Deus, e quem age é Deus.",
     "CIC 956; 1674",
     "O que a semelhança revela sobre a diferença entre poder e intercessão?", "nerd-teresa"],
    ["nerd-superman", "Cultura nerd", "Superman: Moisés ou Cristo?", "Superman (Kal-El); Jor-El; Jonathan e Martha Kent",
     "Action Comics nº 1 (1938); O Homem de Aço (2013)",
     "Jerry Siegel e Joe Shuster, criadores do Superman, eram judeus; o paralelo original é Moisés, o bebê enviado para longe. Os Kent aparecem como metodistas. A leitura como figura de Cristo veio depois, sobretudo no cinema: em O Homem de Aço, Clark tem 33 anos, conversa com um padre e se entrega para salvar a humanidade.",
     "Não é correto dizer que os criadores eram cristãos querendo evangelizar. A comparação com Cristo é uma releitura posterior e ajuda a mostrar a diferença entre um herói que salva e o Salvador.",
     "Ex 2,1–10; Jo 3,16",
     "O que um herói que salva o mundo não consegue fazer e só Cristo faz?", "nerd-superman"],
    ["nerd-demolidor", "Cultura nerd", "Demolidor: justiça e misericórdia", "Matt Murdock; Irmã Maggie",
     "Demolidor, fase de Frank Miller; A Queda de Murdock (Born Again)",
     "Matt Murdock foi criado numa família irlandesa católica e num orfanato católico. Frank Miller explicou: “só um católico poderia ser ao mesmo tempo justiceiro e advogado”. Em A Queda de Murdock, ele é cuidado pela Irmã Maggie, freira que se revela sua mãe.",
     "O herói vive a tensão entre fazer justiça com as próprias mãos e a misericórdia; o confessionário aparece como lugar de verdade sobre si mesmo.",
     "Mt 5,7; CIC 1829",
     "Onde termina a justiça e começa a vingança?", "nerd-demolidor"],
    ["nerd-noturno", "Cultura nerd", "Noturno: aparência de demônio, coração de fé", "Kurt Wagner",
     "Giant-Size X-Men nº 1 (1975); X-Men nº 100; X-Men 2 (2003)",
     "Kurt Wagner, mutante alemão com aparência demoníaca, é católico. Chris Claremont o fez seminarista e Joe Casey o levou a padre, depois desfeito como lavagem cerebral. No filme X-Men 2 ele reza o terço em alemão e se esconde numa igreja.",
     "A dignidade da pessoa não depende da aparência. O personagem mostra a fé atravessando a rejeição e a dúvida.",
     "1Sm 16,7; CIC 1700",
     "Por que a aparência não define quem alguém é diante de Deus?", "nerd-noturno"],
    ["nerd-justiceiro", "Cultura nerd", "Justiceiro: a justiça sem perdão", "Frank Castle",
     "The Amazing Spider-Man nº 129 (fevereiro de 1974); Gerry Conway, John Romita Sr. e Ross Andru",
     "Na biografia oficial, Frank Castle estudou para o sacerdócio e desistiu por não conseguir perdoar pecados graves.",
     "É o contraexemplo do Demolidor: a justiça que perde a misericórdia vira vingança sem fim.",
     "Mt 18,21–22; CIC 2838–2845",
     "Por que o perdão não é o mesmo que ignorar o mal?", "nerd-justiceiro"],
    ["nerd-marvel-santos", "Cultura nerd", "Santos em quadrinhos da Marvel", "São Francisco; São João Paulo II; Santa Teresa de Calcutá",
     "Francis, Brother of the Universe (1980); The Life of Pope John Paul II (1982); Mother Teresa of Calcutta",
     "A Marvel publicou biografias de santos: São Francisco (roteiro de Mary Jo Duffy com o frei Roy Gasnick), João Paulo II (roteiro de Steven Grant, com consultoria do Pe. Mieczysław Maliński; cerca de 1 milhão de exemplares) e Madre Teresa, premiada pela Catholic Press Association em 1984.",
     "As vidas dos santos foram contadas com a linguagem dos heróis. Os santos são modelos reais de vida cristã, não personagens de ficção.",
     "CIC 828",
     "Que santo daria uma boa história em quadrinhos hoje, e por quê?", "nerd-marvel-santos"],
    ["nerd-cacadora", "Cultura nerd", "Caçadora: fé e violência", "Helena Bertinelli",
     "DC Comics",
     "Filha de uma família mafiosa ítalo-católica, a Caçadora usa imagens religiosas no traje, luta com a fé e com a própria violência e acaba voltando à prática religiosa.",
     "A personagem mostra como a fé pode corrigir o desejo de vingança, em vez de justificá-lo.",
     "Rm 12,19",
     "Por que a vingança não cabe a nós?", "nerd-cacadora"],
    ["nerd-hellboy", "Cultura nerd", "Hellboy: nascido para destruir, escolhe salvar", "Hellboy; Trevor Bruttenholm",
     "Hellboy (Mike Mignola); Hellboy II: O Exército Dourado (2008)",
     "Hellboy foi encontrado bebê numa igreja e criado católico pelo professor Trevor Bruttenholm. Carrega um terço e o aperta antes das lutas; no filme de 2008, o terço o ajuda a resistir ao poder do Inferno.",
     "Ele nasceu para trazer o fim do mundo e escolhe outro caminho: a origem não decide quem a pessoa será; a liberdade e a graça decidem.",
     "Dt 30,19; CIC 1730–1734",
     "O destino de alguém está escrito, ou a pessoa pode escolher?", "nerd-hellboy"],
    ["nerd-azrael", "Cultura nerd", "Azrael: quando a religião vira manipulação", "Jean-Paul Valley; Batman",
     "Batman: Sword of Azrael nº 1 (DC, outubro de 1992), Denny O’Neil e Joe Quesada",
     "A Ordem de São Dumas é uma seita fictícia derivada dos Templários que condiciona assassinos desde a infância. Jean-Paul Valley substitui o Batman, torna-se brutal, é perdoado por Bruce Wayne e depois rompe com a ordem.",
     "A ordem não é a Igreja: é um retrato do fanatismo. A fé verdadeira respeita a consciência e a liberdade; o caminho de Jean-Paul é o de quem se liberta da manipulação.",
     "CIC 1782",
     "Como distinguir fé de manipulação religiosa?", "nerd-azrael"],
    ["nerd-constantine", "Cultura nerd", "Constantine: um anti-herói em busca de salvação", "John Constantine",
     "Monstro do Pântano nº 37 (junho de 1985); Constantine (filme, 2005)",
     "Criado por Alan Moore, Stephen Bissette e John Totleben, Constantine circula entre Céu e Inferno, sem denominação definida nas HQs. No filme de 2005, usa relíquias cristãs nos exorcismos e tenta compensar um suicídio do passado.",
     "Ele tenta “ganhar” a salvação com serviços. A fé católica ensina que a salvação é dom gratuito de Deus, acolhido com liberdade.",
     "Ef 2,8–9; CIC 1996",
     "Dá para comprar a salvação com boas ações?", "nerd-constantine"],
    ["nerd-catolicos-hq", "Cultura nerd", "Batman, Hulk, Gambit e Shi: católicos?", "Batman; Hulk; Gambit; Shi",
     "DC, Marvel e Crusade Comics",
     "O roteirista Chuck Dixon concluiu que o Batman é católico: “nenhum protestante jamais sentiu culpa como o Bruce”. O Hulk tem funeral e casamento em igreja católica; Gambit é cajun católico; Shi tem mãe missionária e uma antepassada que lutou contra a perseguição aos cristãos japoneses em 1637.",
     "São leituras de roteiristas e fãs, não a religião oficial desses personagens. Servem como porta de entrada para conversar sobre culpa, perdão e conversão.",
     "CIC 1431",
     "Qual a diferença entre culpa que paralisa e arrependimento que converte?", "nerd-catolicos-hq"],
    ["nerd-reino-amanha", "Cultura nerd", "O Reino do Amanhã e o Apocalipse", "Norman McCay; Espectro; Superman",
     "Kingdom Come (DC, 1996), Mark Waid e Alex Ross",
     "O narrador é o pastor Norman McCay, que acompanha o Espectro, visto por ele como um anjo, e prega sobre o livro do Apocalipse. É um pastor protestante; o rosto foi baseado no pai de Alex Ross, também pastor.",
     "A história usa o Apocalipse como chave de esperança, não só de catástrofe: o fim aponta para a renovação.",
     "Ap 21,1–5",
     "Por que o Apocalipse é um livro de esperança?", "nerd-reino-amanha"],
    ["nerd-harry-potter", "Cultura nerd", "Harry Potter e as lápides de Godric’s Hollow", "Harry Potter; J. K. Rowling",
     "Harry Potter e as Relíquias da Morte; entrevista de outubro de 2007",
     "Rowling disse que os paralelos religiosos “sempre foram óbvios” para ela, mas evitou falar antes para não entregar o final. As lápides trazem dois versículos: “O último inimigo a ser destruído é a morte” e “Onde está o teu tesouro, aí estará o teu coração”.",
     "Segundo a autora, os dois versículos resumem a série: a vitória sobre a morte e o que se ama acima de tudo.",
     "1Cor 15,26; Mt 6,21",
     "O que o seu tesouro diz sobre o seu coração?", "nerd-harry-potter"],
    ["nerd-evangelion", "Cultura nerd", "Evangelion e a cruz sem sentido", "Neon Genesis Evangelion",
     "Neon Genesis Evangelion (1995); entrevista de Hideaki Anno à SF Magazine (agosto de 1996)",
     "As cruzes, a Lança de Longinus e os “anjos” não têm sentido cristão. Kazuya Tsurumaki, assistente de direção, disse que usaram os símbolos porque pareciam legais; Hideaki Anno disse que, se fosse cristão, teria medo de usá-los.",
     "Um símbolo só anuncia a fé quando está ligado ao que significa. A cruz é sinal da salvação, não enfeite.",
     "1Cor 1,18",
     "Uma cruz desenhada num anime já é uma referência cristã?", "nerd-evangelion"],
    ["nerd-trigun", "Cultura nerd", "Trigun e o padre pistoleiro", "Nicholas D. Wolfwood; Vash",
     "Trigun (Yasuhiro Nightow)",
     "Circula que o autor é católico, mas na Anime Expo de 2009 Yasuhiro Nightow respondeu que não segue religião. Wolfwood é um padre pistoleiro, e a série trata de graça, culpa e redenção.",
     "Os temas permitem uma leitura cristã, sem atribuir ao autor uma intenção católica.",
     "Mt 5,9",
     "É possível viver a não violência num mundo violento?", "nerd-trigun"],
    ["nerd-saint-young-men", "Cultura nerd", "Jesus e Buda dividem apartamento", "Jesus; Buda",
     "Saint Young Men (Hikaru Nakamura, desde 2006)",
     "No mangá, Jesus e Buda passam férias num apartamento nos arredores de Tóquio. Ganhou o Prêmio Cultural Osamu Tezuka em 2009 e vendeu cerca de 16 milhões de exemplares até 2018; o licenciador japonês recusou a edição americana em 2010 por medo de ofender.",
     "É comédia respeitosa, mas comédia. Para o cristão, Jesus não é um sábio entre outros: é verdadeiro Deus e verdadeiro homem.",
     "Jo 14,6; CIC 464–469",
     "Por que tratar Jesus como “mais um mestre” muda a fé cristã?", "nerd-saint-young-men"],
    ["nerd-kingdom-come-game", "Cultura nerd", "Kingdom Come: Deliverance e a Boêmia de 1403", "Henry; Jan Hus (contexto)",
     "Kingdom Come: Deliverance (Warhorse, 2018) e Kingdom Come: Deliverance II (2025)",
     "Dirigido por Daniel Vávra, o jogo busca precisão histórica na Boêmia de 1403, com a Igreja medieval e Jan Hus como pano de fundo. O primeiro vendeu mais de 10 milhões de cópias até maio de 2025.",
     "Mostra a fé como parte do cotidiano medieval, sem transformar o jogo em catequese.",
     "CIC 1674–1676",
     "Como a fé marcava o dia a dia de uma aldeia medieval?", "nerd-kingdom-come-game"],
    ["nerd-blasphemous", "Cultura nerd", "Blasphemous: Sevilha, penitentes e culpa", "O Penitente",
     "Blasphemous (The Game Kitchen, Sevilha, 2019)",
     "O protagonista foi inspirado nos penitentes com sambenito da época da Inquisição e nas procissões de penitentes de capuz cônico que ainda acontecem em Sevilha; a trilha usa flamenco. O visual é muito violento.",
     "O jogo usa a iconografia católica para um mundo de culpa distorcida. Na Igreja, a penitência leva à reconciliação e à alegria, não a uma culpa sem fim.",
     "CIC 1430–1433",
     "Qual a diferença entre penitência cristã e autopunição?", "nerd-blasphemous"],
    ["nerd-nintendo-cruzes", "Cultura nerd", "Quando a Nintendo apagava cruzes", "Zelda; Castlevania; EarthBound; Final Fantasy",
     "Versões americanas de jogos de NES e Super Nintendo",
     "Nas versões americanas antigas, símbolos religiosos eram trocados: em Zelda a “Bíblia” virou “Livro de Magia”, Super Castlevania IV perdeu as cruzes do túmulo, EarthBound tirou as cruzes das igrejas, a igreja de Final Fantasy virou “clínica” e “rezar” virou “desejar” em Final Fantasy IV.",
     "A cruz incomodava a ponto de ser apagada; para o cristão, é o sinal de que se gloria.",
     "Gl 6,14",
     "Por que a cruz ainda incomoda?", "nerd-nintendo-cruzes"],
    ["nerd-leibowitz", "Cultura nerd", "Os monges que salvaram a ciência", "Ordem Albertina de Leibowitz",
     "Um Cântico para Leibowitz (Walter M. Miller Jr., 1959; Prêmio Hugo de 1961)",
     "Depois de uma guerra nuclear, monges de um mosteiro católico no deserto do Novo México copiam e guardam o conhecimento científico por séculos. Miller participou, como artilheiro, do bombardeio que destruiu o mosteiro de Monte Cassino e se converteu ao catolicismo depois da guerra.",
     "Ecoa o papel real dos mosteiros, que copiaram e preservaram textos antigos. Fé e ciência aparecem como aliadas.",
     "Mt 13,52",
     "Por que fé e ciência não precisam ser inimigas?", "nerd-leibowitz"],
    ["nerd-gene-wolfe", "Cultura nerd", "Gene Wolfe e O Livro do Novo Sol", "Severian",
     "O Livro do Novo Sol (Gene Wolfe, quatro volumes, 1980–1982)",
     "Escrito logo depois da conversão de Wolfe ao catolicismo, acompanha Severian, criado como torturador, que cresce moralmente e desperta para o transcendente; há simbolismo eucarístico. Wolfe disse que Severian é uma figura cristã, não uma figura de Cristo, a não ser no sentido em que todo cristão se conforma a Cristo.",
     "Mostra a conversão como caminho longo, em que alguém marcado pelo mal é transformado.",
     "Rm 8,29",
     "O que significa ser conformado a Cristo?", "nerd-gene-wolfe"],
]

FONTES = {
    "nerd-jonas": ["Tolkien Gateway — Book of Jonah", "https://tolkiengateway.net/wiki/Book_of_Jonah"],
    "nerd-ataremma": ["Tolkien Gateway — Átaremma", "https://tolkiengateway.net/wiki/%C3%81taremma"],
    "nerd-addison": ["The Gospel Coalition — Tolkien, Lewis e o “mito verdadeiro”", "https://www.thegospelcoalition.org/blogs/evangelical-history/85-years-ago-today-j-r-r-tolkien-convinces-c-s-lewis-that-christ-is-the-true-myth/"],
    "nerd-narnia": ["Wikipedia — Religion in The Chronicles of Narnia", "https://en.wikipedia.org/wiki/Religion_in_The_Chronicles_of_Narnia"],
    "nerd-chesterton": ["Wikiquote — Chesterton e a frase dos dragões", "https://en.wikiquote.org/wiki/Fairy-tales"],
    "nerd-destino": ["CBR — fatos sobre a armadura do Doutor Destino", "https://www.cbr.com/dr-doom-body-armor-weird-facts/"],
    "nerd-teresa": ["El Español — a relíquia de Santa Teresa e a manopla", "https://elespanol.com/historia/20240829/reliquia-santa-teresa-franco-guardo-cuarto-inspiro-guante-villano-marvel/881662118_0.html"],
    "nerd-superman": ["History News Network — como o Superman virou figura de Cristo", "https://historynewsnetwork.org/article/185212"],
    "nerd-demolidor": ["/Film — por que Frank Miller fez o Demolidor católico", "https://slashfilm.com/1503360/frank-miller-daredevil-catholic"],
    "nerd-noturno": ["Popverse — a fé do Noturno", "https://www.thepopverse.com/nightcrawler-catholicism-x-men-marvel-catholic-priest/"],
    "nerd-justiceiro": ["Wikipedia — Punisher", "https://en.wikipedia.org/wiki/Punisher"],
    "nerd-marvel-santos": ["Catholic World Report — João Paulo II em quadrinhos da Marvel", "https://www.catholicworldreport.com/2020/05/05/saintly-superhero-when-marvel-comics-told-the-life-story-of-john-paul-ii/"],
    "nerd-cacadora": ["Aleteia — cinco heróis católicos dos quadrinhos", "https://aleteia.org/2017/09/26/pow-5-catholic-comic-book-heroes"],
    "nerd-hellboy": ["Aleteia — Batman, Hulk, Hellboy, Gambit e Shi", "https://it-front.aleteia.org/2017/10/05/batman-is-probably-a-catholic-along-with-the-hulk-hellboy-gambit-and-shi"],
    "nerd-azrael": ["Wikipedia — Jean-Paul Valley", "https://en.wikipedia.org/wiki/Jean-Paul_Valley"],
    "nerd-constantine": ["Wikipedia — John Constantine", "https://en.wikipedia.org/wiki/John_Constantine"],
    "nerd-catolicos-hq": ["Aleteia — Batman, Hulk, Hellboy, Gambit e Shi", "https://it-front.aleteia.org/2017/10/05/batman-is-probably-a-catholic-along-with-the-hulk-hellboy-gambit-and-shi"],
    "nerd-reino-amanha": ["Wikipedia — Norman McCay", "https://en.wikipedia.org/wiki/Norman_McCay"],
    "nerd-harry-potter": ["Accio Quote — Rowling e as referências cristãs (2007)", "https://www.accio-quote.org/articles/2007/1017-mtv-adler.html"],
    "nerd-evangelion": ["EvaGeeks — mitos sobre Evangelion", "https://wiki.evageeks.org/List_of_Common_Misconceptions"],
    "nerd-trigun": ["Beneath the Tangles — a fé de Yasuhiro Nightow", "https://beneaththetangles.com/2011/04/22/the-faith-of-yasuhiro-nightow"],
    "nerd-saint-young-men": ["Wikipedia — Saint Young Men", "https://en.wikipedia.org/wiki/Saint_Young_Men"],
    "nerd-kingdom-come-game": ["Wikipedia — Kingdom Come: Deliverance", "https://en.wikipedia.org/wiki/Kingdom_Come:_Deliverance"],
    "nerd-blasphemous": ["PlayStation Blog — inspirações de Blasphemous", "https://blog.eu.playstation.com/2019/09/09/the-creator-of-brutal-platformer-blasphemous-out-this-week-on-ps4-reveals-its-real-world-inspirations/"],
    "nerd-nintendo-cruzes": ["Legends of Localization — mudanças religiosas em games", "https://legendsoflocalization.com/articles/religious-content-changes/"],
    "nerd-leibowitz": ["Wikipedia — A Canticle for Leibowitz", "https://en.wikipedia.org/wiki/A_Canticle_for_Leibowitz"],
    "nerd-gene-wolfe": ["Catholic Culture — Gene Wolfe e O Livro do Novo Sol", "https://www.catholicculture.org/commentary/catholic-sci-fi-classic-gene-wolfes-book-new-sun/"],
}

# "Natureza da leitura": o grau de confiança de cada ficha.
CLASSIF = {
    "tolkien-jonas": "Fato documentado",
    "tolkien-ataremma": "Fato documentado — texto publicado postumamente",
    "addisons-walk": "Fato documentado — carta de Lewis",
    "nerd-aslan": "Intenção autoral documentada — cartas de Lewis",
    "nerd-chesterton": "Fato documentado; citação popular corrigida",
    "nerd-destino": "Fato documentado — fala de uma única revista",
    "nerd-teresa": "Semelhança notada por fãs; sem confirmação da Marvel",
    "nerd-superman": "Mito corrigido — leitura cristã posterior, sobretudo no cinema",
    "nerd-demolidor": "Intenção autoral documentada — Frank Miller",
    "nerd-noturno": "Fato documentado nas HQs e no filme",
    "nerd-justiceiro": "Fato documentado na biografia oficial",
    "nerd-marvel-santos": "Fato documentado",
    "nerd-cacadora": "Fato documentado nas HQs",
    "nerd-hellboy": "Fato documentado; leitura comum de críticos católicos",
    "nerd-azrael": "Fato documentado; interpretação comparativa",
    "nerd-constantine": "Fato documentado; interpretação comparativa",
    "nerd-catolicos-hq": "Leitura de roteiristas e fãs, não religião oficial",
    "nerd-reino-amanha": "Fato documentado — narrador protestante",
    "nerd-harry-potter": "Intenção autoral documentada — entrevista de 2007",
    "nerd-evangelion": "Mito corrigido — símbolos usados só pela estética",
    "nerd-trigun": "Mito corrigido sobre o autor; temas abertos à leitura cristã",
    "nerd-saint-young-men": "Fato documentado; obra de humor",
    "nerd-kingdom-come-game": "Fato documentado",
    "nerd-blasphemous": "Inspiração declarada pelos criadores",
    "nerd-nintendo-cruzes": "Fato documentado",
    "nerd-leibowitz": "Fato documentado",
    "nerd-gene-wolfe": "Fato documentado; declaração do autor",
}

INTRO_ANTES = "<p>Estudos independentes sobre Tolkien em diálogo com a tradição católica."
INTRO_DEPOIS = ("<p>Estudos independentes sobre Tolkien em diálogo com a tradição católica. A área “Cultura nerd” "
                "reúne referências cristãs em quadrinhos, animes, games e ficção científica, com os mitos corrigidos.")


def troca(s, antes, depois):
    n = s.count(antes)
    if n != 1:
        raise SystemExit(f"trecho aparece {n} vezes: {antes[:60]!r}")
    return s.replace(antes, depois)


def js(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def main():
    s = ARQ.read_text(encoding="utf-8")
    if '"tolkien-jonas","Biografia"' in s:
        print("Já aplicado; nada a fazer.")
        return
    assert all(k in FONTES for *_, k in NOVOS), "fonte faltando"
    assert all(d[0] in CLASSIF for d in NOVOS), "classificação faltando"
    ini = s.index('<script id="atlas-fe-script">')
    fim = s.index("</script>", ini)
    seg = s[ini:fim]
    m = list(re.finditer(r"\]\];(\s*)const SOURCES=\{", seg))
    if len(m) != 1:
        raise SystemExit("fim do DATA não encontrado")
    m = m[0]
    novos = "".join("," + js(d) for d in NOVOS)
    fontes = ",".join(js(k)[0:] + ":" + js(v) for k, v in FONTES.items())
    seg = seg[: m.start()] + "]" + novos + "];" + m.group(1) + "const SOURCES={" + fontes + "," + seg[m.end():]
    cls = ",".join(js(k) + ":" + js(v) for k, v in CLASSIF.items())
    seg = troca(seg, "const CLASSIFICATION={", "const CLASSIFICATION={" + cls + ",")
    s = s[:ini] + seg + s[fim:]
    s = troca(s, "<option>Filologia</option></select>", "<option>Filologia</option><option>Cultura nerd</option></select>")
    s = troca(s, INTRO_ANTES, INTRO_DEPOIS)
    ARQ.write_text(s, encoding="utf-8")
    print(f"{len(NOVOS)} temas acrescentados.")


if __name__ == "__main__":
    main()
