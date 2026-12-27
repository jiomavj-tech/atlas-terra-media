"""Índice oficial e exercícios originais do Atlas (não transcrições das aulas)."""
BASE='https://padrepauloricardo.org/'
COURSES=[
 ('sda','O Senhor dos Anéis',BASE+'cursos/o-senhor-dos-aneis'),
 ('imm','Tolkien e a Imortalidade',BASE+'cursos/tolkien-e-a-imortalidade'),
]
def rec(c,n,title,slug,tema,atividade,ids,livre=False):
 return dict(id=f'{c}-{n:02d}',curso=c,numero=n,titulo=title,url=BASE+'aulas/'+slug,tema=tema,atividade=atividade,ids=ids,livre=livre)
ROWS=[
 rec('sda',1,'Os níveis de leitura de “O Senhor dos Anéis”','os-niveis-de-leitura-de-o-senhor-dos-aneis','Método de leitura','Escolha uma cena e separe três elementos: o fato narrativo, sua interpretação moral e o que uma carta de Tolkien permite sustentar. Registre uma hipótese alternativa.',['alegoria','carta142','teo-mito-evangelho']),
 rec('sda',2,'Perguntas e Respostas (I)','os-niveis-de-leitura-de-o-senhor-dos-aneis-perguntas-e-respostas/exclusivo','Método de leitura: revisão','Faça uma tabela de argumentos com evidência textual, compatibilidade com a fé e grau de certeza. Uma semelhança não prova intenção autoral.',['alegoria','religiao-arda','galadriel-maria']),
 rec('sda',3,'Origem e simbolismo do Anel','o-simbolismo-do-anel','Poder e apego','Compare uma escolha de renúncia e outra de apropriação. Anote o bem que cada personagem buscava e os meios que empregou.',['anel','temperanca','soberba']),
 rec('sda',4,'Perguntas e Respostas (II)','origem-e-simbolismo-do-anel-perguntas-e-respostas/exclusivo','Poder e apego: revisão','Escolha duas interpretações plausíveis do símbolo do Anel. Procure o ponto em que cada leitura explica a narrativa e o ponto em que deixa de explicá-la.',['anel','meios-fins','alegoria']),
 rec('sda',5,'Graça e redenção em “O Senhor dos Anéis”','graca-e-redencao-em-o-senhor-dos-aneis','Liberdade e misericórdia','Releia as escolhas de compaixão na história. Distinga a decisão livre de cada personagem, seus efeitos imprevisíveis e a interpretação teológica desses efeitos.',['frodo','gollum','teo-graca-vocacao']),
 rec('sda',6,'Perguntas e Respostas (III)','graca-e-redencao-em-o-senhor-dos-aneis-perguntas-e-respostas','Liberdade e misericórdia: revisão','Coloque lado a lado o conceito de graça na teologia católica e um exemplo ficcional de auxílio recebido. Identifique uma diferença essencial.',['misericordia-frodo','teo-graca-vocacao','caridade']),
 rec('sda',7,'A Sociedade do Anel','a-sociedade-do-anel','Comunidade e responsabilidade','Faça um pequeno diário da caminhada: para cada promessa, identifique o dever assumido, a dificuldade e a pessoa que oferece ajuda.',['sam','prudencia','caridade']),
 rec('sda',8,'Perguntas e Respostas (IV)','a-sociedade-do-anel-perguntas-e-respostas','Comunidade e responsabilidade: revisão','Pense em uma diferença entre possuir um dom e empregá-lo bem. Relacione a reflexão a uma escolha da Sociedade, preservando o sentido literal da cena.',['bombadil','lembas','bem-comum']),
 rec('sda',9,'As Duas Torres','as-duas-torres','Liderança e escolhas','Compare as decisões de autoridades em dois povos. Que sinais distinguem conselho, persuasão e uso indevido do poder?',['theoden','saruman','palavra-verdade']),
 rec('sda',10,'Perguntas e Respostas (V)','as-duas-torres-perguntas-e-respostas','Liderança e escolhas: revisão','Escreva critérios para avaliar se uma ordem serve às pessoas ou ao interesse de quem governa. Aplique-os a uma passagem já lida.',['justica','bem-comum','istari']),
 rec('sda',11,'O Retorno do Rei','o-retorno-do-rei/exclusivo','Esperança, serviço e conclusão','Após terminar a obra, faça uma lista de pequenas ações que sustentam o percurso inteiro. Distinga esperança de simples previsão de sucesso.',['esperanca','eucatastrofe','justica']),
 rec('sda',12,'Perguntas e Respostas (VI)','o-retorno-do-rei-perguntas-e-respostas','Esperança, serviço e conclusão: revisão','Reveja suas anotações do início. Qual hipótese mudou? Fundamente a nova leitura com a narrativa e uma fonte primária, sem transformar a ficção em catecismo.',['eucatastrofe','carta142','teo-tomas-esperanca']),
 rec('imm',1,'Máquina e Magia','maquina-e-magia','Criatividade e limites','Escolha uma técnica apresentada em Arda. Distinga habilidade, responsabilidade por seus efeitos e pretensão de domínio; compare com a finalidade da subcriação.',['saruman','carta186','subcriacao']),
 rec('imm',2,'Perguntas e Respostas','tolkien-e-a-imortalidade-perguntas-e-respostas','Criatividade e limites: revisão','Proponha duas condições sob as quais um instrumento pode servir ao bem comum. Teste as condições em uma decisão ficcional sem condenar a técnica em si.',['lei-natural','meios-fins','bem-comum']),
 rec('imm',3,'Queda','a-queda-em-tolkien','Criação e corrupção','Desenhe uma tabela com criação, liberdade e corrupção; contraste os acontecimentos de Arda com a doutrina cristã, distinguindo claramente as duas ordens.',['melkor','arda-maculada','teo-adanel']),
 rec('imm',4,'A História de Númenor','a-historia-de-numenor','Finitude e esperança','Compare a longevidade dos povos de Arda, a partida dos Homens e a esperança cristã. Quais diferenças impedem tratá-las como a mesma coisa?',['numenor','dom-homens','imortalidade-elfos']),
 rec('imm',5,'Os Anéis de Poder','os-aneis-de-poder','Arte e responsabilidade','Leia a escolha de um artífice e identifique o objetivo, o método e as consequências do seu trabalho. Compare a busca de beleza com o desejo de controle.',['aule','anel','feanor']),
 rec('imm',6,'Pio XII e os perigos do tecnicismo','pio-xii-e-os-perigos-do-tecnicismo','Ética dos meios técnicos','Escolha uma tecnologia cotidiana. Em que situação ela favorece a dignidade das pessoas e em que situação poderia contrariá-la? Registre um critério prático de uso responsável.',['meios-fins','saruman','bem-comum'],True),
]

# Documento discutido na aula, consultado na edição oficial da Santa Sé.
ROWS[-1]['documento']={'url':'https://www.vatican.va/content/pius-xii/es/speeches/1953/documents/hf_p-xii_spe_19531224_che-abitava.html','rotulo':'Documento original discutido: radiomensagem de Natal de 1953 (Santa Sé, espanhol)'}
