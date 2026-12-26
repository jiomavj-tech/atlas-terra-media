#!/usr/bin/env python3
"""Terceira revisão: 45 estudos de cultura e 45 de cinema com guias próprios.
Ajusta afirmações pontuais exageradas/não confirmadas sem mudar IDs nem
remover fontes. Rodar após as duas revisões anteriores.
"""
from pathlib import Path
import json,sys
from teologia_integrar import getconst,setconst,ROOT
FILE=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'index.html'
SOURCES={
 'noite-cinema-mirifica':['Concílio Vaticano II — Inter mirifica (1963), normas e reflexão sobre os meios', 'https://www.vatican.va/archive/hist_councils/ii_vatican_council/documents/vat-ii_decree_19631204_inter-mirifica_po.html'],
 'noite-cinema-communio':['Pontifício Conselho — Communio et progressio (1971), discernimento crítico dos meios', 'https://www.vatican.va/roman_curia/pontifical_councils/pccs/documents/rc_pc_pccs_doc_23051971_communio_po.html'],
 'noite-cinema-artistas':['São João Paulo II — Carta aos Artistas (1999)', 'https://www.vatican.va/content/john-paul-ii/pt/letters/1999/documents/hf_jp-ii_let_23041999_artists.html'],
 'noite-cinema-rosario':['São João Paulo II — Rosarium Virginis Mariae (2002)', 'https://www.vatican.va/content/john-paul-ii/pt/apost_letters/2002/documents/hf_jp-ii_apl_20021016_rosarium-virginis-mariae.html'],
 'noite-cinema-nostra':['Concílio Vaticano II — Nostra aetate (1965), relações com outras religiões', 'https://press.vatican.va/archive/hist_councils/ii_vatican_council/documents/vat-ii_decl_19651028_nostra-aetate_po.html'],
 'noite-cinema-vicente':['Francisco — mensagem sobre o carisma de São Vicente de Paulo (2017)', 'https://www.vatican.va/content/francesco/pt/messages/pont-messages/2017/documents/papa-francesco_20170927_messaggio-famiglia-vincenziana.html'],
 'noite-cinema-francisco':['Bento XVI — catequese sobre São Francisco de Assis (2010)', 'https://www.vatican.va/content/benedict-xvi/pt/audiences/2010/documents/hf_ben-xvi_aud_20100127.html'],
 'noite-cinema-teresa':['Bento XVI — catequese sobre Santa Teresa de Lisieux (2011)', 'https://www.vatican.va/content/benedict-xvi/pt/audiences/2011/documents/hf_ben-xvi_aud_20110406.html'],
 'noite-cinema-martires':['São João Paulo II — homilia da canonização dos mártires chineses (2000)', 'https://www.vatican.va/content/john-paul-ii/pt/homilies/2000/documents/hf_jp-ii_hom_20001001_canonization.html'],
 'noite-cinema-trabalho':['São João Paulo II — Laborem exercens (1981), dignidade humana e trabalho', 'https://www.vatican.va/content/john-paul-ii/pt/encyclicals/documents/hf_jp-ii_enc_14091981_laborem-exercens.html'],
 'noite-cinema-dekalog':['Criterion Collection — edição e contexto de Dekalog (não é transmissão gratuita)', 'https://www.criterion.com/films/28661-dekalog'],
 'noite-cultura-chesterton':['Chesterton — Tremendous Trifles, The Red Angel (texto original em domínio público, inglês)', 'https://www.gutenberg.org/ebooks/8092'],
 'noite-cultura-coraline':['Neil Gaiman — registro histórico do lançamento de Coraline em julho de 2002', 'https://journal.neilgaiman.com/2002/06/'],
 'noite-cultura-lewis':['Site oficial de C. S. Lewis — Tolkien vs. Lewis on Faith and Fantasy (estudo comparativo)', 'https://www.cslewis.com/tolkien-vs-lewis-on-faith-and-fantasy/'],
 'noite-cultura-narnia':['Site oficial de C. S. Lewis — Echoes of Eden (estudo sobre temas de Nárnia)', 'https://www.cslewis.com/echoes-of-eden/'],
 'noite-cultura-punisher':['Marvel — perfil oficial da franquia Justiceiro no material de RPG (não confirma seminário)', 'https://cdn.marvel.com/u/prod/marvel/i/pdf/MMRPG_PUNISHER.pdf'],
 'noite-cultura-noturno':['Marvel — perfil oficial de Kurt Wagner na continuidade X-Men 97, página 8 (RPG)', 'https://cdn.marvel.com/u/prod/marvel/i/pdf/MMRPG_XMen97_20240517.pdf#page=8'],
 'noite-cultura-hellboy':['Dark Horse — Hellboy in Hell, edição do autor e contexto', 'https://digital.darkhorse.com/books/73640e4e05c24cdda72366c6ef9abcc7/hellboy-omnibus-volume-4-hellboy-in-hell-tpb']
}
MAP={
 'nerd-aslan':['noite-cultura-lewis','noite-cultura-narnia'],
 'nerd-chesterton':['noite-cultura-chesterton','noite-cultura-coraline'],
 'nerd-justiceiro':['noite-cultura-punisher'],
 'nerd-noturno':['noite-cultura-noturno'],
 'nerd-hellboy':['noite-cultura-hellboy'],
 'pop-rosario-yang':['noite-cinema-rosario'],
 'tolkien-ataremma':['noite-cinema-rosario'],
 'pop-martires-yang':['noite-cinema-martires'],
 'nerd-marvel-santos':['noite-cinema-francisco'],
 'pop-dante':['noite-cinema-artistas'],
 'pop-fantasia':['noite-cinema-artistas'],
 'pop-oflaherty':['noite-cinema-nostra'],
 'nerd-saint-young-men':['noite-cinema-nostra'],
 'subcriacao':['noite-cinema-artistas'],
 'secret-vice':['noite-cinema-artistas'],
 'melodia-palavra':['noite-cinema-artistas'],
 'vatican-film-03':['noite-cinema-vicente'],
 'vatican-film-04':['noite-cinema-francisco'],
 'vatican-film-09':['noite-cinema-artistas'],
 'vatican-film-13':['noite-cinema-teresa'],
 'vatican-film-15':['noite-cinema-francisco'],
 'vatican-film-16':['noite-cinema-nostra'],
 'vatican-film-19':['noite-cinema-trabalho'],
 'vatican-film-20':['noite-cinema-trabalho'],
 'vatican-film-21':['noite-cinema-nostra'],
 'vatican-film-27':['noite-cinema-nostra'],
 'vatican-film-28':['noite-cinema-nostra'],
 'vatican-film-29':['noite-cinema-dekalog'],
 'vatican-film-30':['noite-cinema-nostra'],
 'vatican-film-32':['noite-cinema-trabalho'],
 'vatican-film-35':['noite-cinema-trabalho'],
 'vatican-film-39':['noite-cinema-artistas'],
 'vatican-film-43':['noite-cinema-artistas'],
}
CORRECTIONS={
 'nerd-chesterton':{5:'A formulação difundida sobre os contos de fadas e dragões vencidos aparece como epígrafe de Coraline, de Neil Gaiman (publicado em 2002), atribuída a Chesterton. O ensaio original The Red Angel, em Tremendous Trifles (1909), apresenta outra redação, com a imagem de São Jorge e do dragão. Lewis reconheceu o impacto de O Homem Eterno em sua trajetória.'},
 'nerd-superman':{5:'Jerry Siegel e Joe Shuster, criadores do Superman, eram judeus. Leitores comparam a origem do personagem ao relato de Moisés; essa leitura não estabelece uma intenção autoral única. Algumas versões cinematográficas desenvolvem imagens e gestos associados a Cristo, como O Homem de Aço (2013).',6:'Não é correto tratar os criadores como cristãos que pretendiam evangelizar. Diferencie a leitura mosaica, a recepção posterior cristológica e as histórias das diferentes versões.'},
 'nerd-justiceiro':{5:'Frank Castle assume a identidade de Justiceiro após uma perda familiar e passa a perseguir criminosos por conta própria. Algumas biografias secundárias atribuem-lhe uma tentativa de formação sacerdotal; o perfil oficial Marvel consultado não confirma esse detalhe. A afirmação deve permanecer provisória.'},
 'nerd-hellboy':{5:'A figura de Hellboy tem origem sobrenatural na mitologia de Mike Mignola e precisa discernir seu próprio caminho. Há imagens religiosas, incluindo terço em adaptações, mas a pertença confessional não deve ser generalizada a todas as continuidades. A editora descreve seu conflito entre origem e escolhas.',6:'A escolha do personagem permite discutir responsabilidade e liberdade. A demonologia de Hellboy pertence à ficção e não descreve a doutrina católica sobre os anjos ou demônios.'},
 'nerd-evangelion':{2:'Evangelion: símbolos cristãos e intenção estética',5:'A produção utiliza cruzes e outros elementos religiosos. Em entrevistas citadas por pesquisadores e fãs, integrantes da direção explicaram a motivação estética para o emprego desses sinais. Isso não demonstra intenção de catequese cristã, nem permite negar antecipadamente toda interpretação do público.',6:'A intenção estética documentada é distinta do significado religioso da cruz para a Igreja; leitores podem analisar recepções sem atribuir ao autor uma tese teológica comprovada.'},
 'nerd-nintendo-cruzes':{2:'Símbolos religiosos na localização de jogos da Nintendo',5:'Comparações de versões regionais de jogos antigos documentam substituições de referências religiosas em Zelda, Super Castlevania IV, EarthBound e Final Fantasy. Isso ilustra práticas editoriais de localização; não se deve atribuir um único motivo antirreligioso sem documentação específica.',6:'A remoção de um símbolo em determinada versão é diferente de uma posição oficial contra a fé. Para o cristão, a cruz possui significado relacionado à história da salvação, independentemente de seu emprego num produto.'},
 'nerd-saint-young-men':{5:'O mangá de humor imagina Jesus e Buda em situações cotidianas no Japão. A premissa e sua recepção pertencem à ficção; as tradições religiosas representadas possuem histórias e ensinamentos próprios.',6:'É uma comédia, cuja representação pode ser recebida de maneiras diferentes. Para a fé cristã, Jesus Cristo não é simplesmente um mestre de sabedoria: é verdadeiro Deus e verdadeiro homem.'},
 'nerd-kingdom-come-game':{5:'O jogo de Daniel Vávra e Warhorse Studios reconstrói aspectos da Boêmia de 1403, incluindo a Igreja medieval. A reconstrução combina pesquisa, escolhas de projeto e situações ficcionais. Não constitui documentação integral da história.'},
 'nerd-catolicos-hq':{5:'Declarações de roteiristas, cerimônias religiosas e elementos da história familiar de Batman, Hulk, Gambit e Shi são citados por leitores. Esses indícios não garantem que cada personagem tenha a mesma religião em todas as continuidades. A atribuição deve ser conferida em cada versão.'},
 'tolkien-jonas':{5:'Tolkien contribuiu para a Bíblia de Jerusalém inglesa com uma tradução do Livro de Jonas. A edição de 1966 passou por revisão de editores, e o manuscrito de Tolkien foi publicado em 2014 no Journal of Inklings Studies. O estudo de Brendan Wolfe documenta o projeto.'},
 'tolkien-ataremma':{5:'Vinyar Tengwar 43 (2002) apresenta seis versões do Pai-Nosso (Átaremma), quatro da Ave-Maria (Aia María) e o Gloria Patri (Alcar i Ataren), inacabado. O periódico disponibiliza PDF autorizado em seu site; são textos de trabalho linguístico, não orações litúrgicas aprovadas.'}
}
CLASS_UPDATES={
 'nerd-justiceiro':'Narrativa documentada; formação sacerdotal não confirmada pela fonte oficial consultada',
 'nerd-superman':'Criação documentada; paralelos mosaicos e cristológicos são leituras de versões diferentes',
 'nerd-hellboy':'Narrativa documentada; referências religiosas de adaptações, pertença confessional não generalizada',
 'nerd-evangelion':'Iconografia estética documentada em entrevistas citadas; leitura teológica comparativa',
 'nerd-nintendo-cruzes':'Alterações documentadas em versões regionais; motivação única não confirmada',
 'nerd-saint-young-men':'Ficção de humor; não catequese nem equivalência doutrinal',
 'nerd-catolicos-hq':'Indícios em continuidades e declarações diferentes; afiliação confessional não estabelecida para todas',
}

def main():
    text=FILE.read_text(encoding='utf-8')
    a=text.index('<script id="atlas-fe-script">')
    b=text.index('</script>',a)
    seg=text[a:b]
    rows=getconst(seg,'DATA')[0]
    ids={r[0] for r in rows}
    original_ids=[r[0] for r in rows]
    essays=getconst(seg,'ESSAYS')[0]
    classes=getconst(seg,'CLASSIFICATION')[0]
    sources=getconst(seg,'SOURCES')[0]
    extras=getconst(seg,'EXTRA_SOURCES')[0]
    here=Path(__file__).parent
    new={}
    for arg in ('teologia_cultura.json','teologia_cinema.json'):
        x=json.loads((here/arg).read_text(encoding='utf-8'))
        assert not x.keys()&new.keys() and x.keys()<=ids
        new.update(x)
    assert len(new)==90
    for key,parts in new.items():
        assert len(parts)>=2 and all(len(x)==2 and all(isinstance(z,str) and z.strip() for z in x) for x in parts),key
        essays.setdefault(key,parts)
    for row in rows:
        for ix,value in CORRECTIONS.get(row[0],{}).items():
            if row[ix]!=value: row[ix]=value
    for id,label in CLASS_UPDATES.items():
        if id in ids: classes[id]=label
    for key,src in SOURCES.items():
        assert key not in sources or sources[key]==src
        sources[key]=src
    map_=dict(MAP)
    for id in ids:
        if id.startswith('vatican-film-'):
            map_.setdefault(id,[]).extend(['noite-cinema-mirifica','noite-cinema-communio'])
    for id,keys in map_.items():
        assert id in ids,id
        trail=extras.setdefault(id,[])
        known={sources[k][1] for k in trail} | {sources[next(r[9] for r in rows if r[0]==id)][1]}
        for key in keys:
            if sources[key][1] not in known:
                trail.append(key)
                known.add(sources[key][1])
    assert len(ids)>=207 and ids<=essays.keys() and ids<=classes.keys()
    assert [r[0] for r in rows]==original_ids
    for nome,value in [('DATA',rows),('ESSAYS',essays),('SOURCES',sources),('EXTRA_SOURCES',extras),('CLASSIFICATION',classes)]:
        seg=setconst(seg,nome,value)
    out=text[:a]+seg+text[b:]
    if out!=text: FILE.write_text(out,encoding='utf-8')
    print(f'{len(rows)} fichas preservadas; {len(essays)} ensaios (todas as 207 fichas originais); {len(CORRECTIONS)} fichas com precisão revista; {len(SOURCES)} novas fontes.')
if __name__=='__main__':main()

