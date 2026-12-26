# Regras para agentes (Codex, Claude e outros)

Este repositório guarda o **Atlas da Terra-média**: um aplicativo de **arquivo único** (`index.html`) mais a pasta de retratos `imagens/retratos/` e a de texturas do mapa 3D `imagens/relevo/` sobre o universo de Tolkien. O dono usa principalmente pelo **Chrome no Android**. Ele não é programador, então descreva as mudanças em português simples.

## Como trabalhar

1. **Uma tarefa por pull request.** As tarefas ficam em `TAREFAS.md`. Cite o número no título do PR, por exemplo: `Tarefa 1 — Grafo principal não abre`.
2. **Antes de abrir o PR, rode o teste de fumaça** e cole o resultado na descrição:
   ```
   pip install playwright
   python -m playwright install chromium
   python tools/teste_fumaca.py
   ```
   O PR não pode criar erros novos no teste. Os erros que a tarefa resolve têm que sumir da lista.
3. **Atualize o `CHANGELOG.md`** com uma linha por mudança, em português.
4. **Não mude a versão.** Ela fica num lugar só, `window.ATLAS_VERSAO` no `<head>`, e o título e o cabeçalho leem dali. Quem troca o número, ao juntar os PRs, é o revisor.

## O que NÃO fazer

- **Não divida o `index.html`** em vários arquivos, nem converta para React, Vue, TypeScript ou outro framework. A única exceção, decidida pelo dono em 25/12/2026 (etapa 5), são os retratos dos personagens, que ficam em `imagens/retratos/`, e, desde a 12.58, as texturas em resolução dobrada dos lugares do mapa 3D (32 desde a 12.60), em `imagens/relevo/` (veja abaixo).
- **Não adicione bibliotecas nem CDNs externas.** O Atlas precisa funcionar offline.
- **Não reescreva o arquivo inteiro.** Ele tem linhas enormes e imagens embutidas em base64. Faça substituições pontuais, por exemplo com um script Python que troca um trecho exato e confere que o trecho aparece só uma vez.
- **Não altere, recomprima nem remova as imagens** (embutidas em `data:image/...` ou em `imagens/retratos/`). Os retratos já foram revisados pelo dono.
- **Não apague seções, conteúdo nem dados de personagens**, a menos que a tarefa peça.
- **Não reative animações contínuas.** Elas foram desligadas porque travavam no Android.

## Retratos fora do arquivo (etapa 5, v12.57)

- Os retratos dos 190 personagens ficam em `imagens/retratos/<nome>-<10 primeiros dígitos do SHA-256>.webp`, com os mesmos bytes que tinham embutidos. No `index.html`, o campo `"image"` de cada personagem aponta para o arquivo.
- O `sw.js` lê a lista de retratos do próprio `index.html` e guarda todos no celular, junto com a página. Por isso o Atlas continua abrindo sem internet. Numa versão nova, ele guarda os retratos novos **antes** de avisar "Versão nova pronta".
- Retrato novo ou trocado: grave o arquivo novo com a impressão digital no nome (nunca reaproveite o nome de outro arquivo). Se um script embutir um retrato em `data:image/...`, rode `python tools/arquivo_leve/extrair_retratos.py` antes de abrir o PR.
- A pasta `retratos/` na raiz guarda originais antigos e o app não usa.

## Mapa 3D: lugares de perto (12.58)
- Os lugares de perto (28 até a 12.58, 30 na 12.59, 32 desde a 12.60; relevo, textura, construções e árvores) saem dos geradores em `tools/relevo/` (`regioes/*.py` e os quatro `desenhar_*.py` antigos). Eles são determinísticos: rodando de novo, saem idênticos. Para mudar um lugar, mude o gerador e rode `python tools/relevo/refazer_regioes.py` (precisa de numpy, opencv-python-headless, scipy e pillow). Ele grava no `index.html` o relevo, a textura leve, as construções e as árvores, e em `imagens/relevo/<lugar>-<impressão>.webp` a textura dobrada. Não edite essas imagens à mão.
- O dono aprovou em 25/12/2026 refazer as imagens dos lugares (relevo e textura) por esse caminho; a regra de não recomprimir imagens continua valendo para todas as outras.
- O relevo dos lugares precisa ficar embutido (o motor lê ponto a ponto, e isso não funciona com arquivo aberto direto). A textura dobrada é só um reforço: se não abrir, o motor fica com a leve.
- O `sw.js` guarda as texturas dobradas no celular junto com os retratos.
- Lugar novo: crie o gerador em `tools/relevo/regioes/`, ponha o nome dele em `NOVOS` no `refazer_regioes.py`, rode-o e depois um `integrar_*.py` com os nomes de perto (veja `integrar_lote8.py`). O retângulo não pode encostar em outro lugar. Para refazer só alguns lugares: `refazer_regioes.py --so=erebor,campos_lis` (nomes dos arquivos dos geradores).
- As imagens que o mapa 3D lê ponto a ponto (constantes `HM`, `LM`, `TEX`, `HGT` e os campos `hm` e `tex` das regiões) **continuam embutidas**: o navegador bloqueia essa leitura quando a página é aberta direto do disco, e os testes abrem assim.

## Estrutura do app

- Navegação (v8.5): o leitor vê **9 seções** (`#atlasNavGroup` no topo) com **abas** (`#atlasNavTabs`) e a barra inferior Início · Pessoas · Teia · Mapa · História · ☰ Mais (`#atlasNavMore`). A lista de seções/abas fica no array `G` do script `atlas-v85-nav-script`.
- Por dentro continuam existindo as 20 seções antigas: o `#atlasUxSelect` (escondido) troca a seção, e a ativa fica em `document.body.dataset.view`. Para abrir uma seção por código, mude `#atlasUxSelect` e dispare `change`. O "Comparador de obras" (`#comparador`) foi juntado embaixo de `#comparador-adaptacoes` (aba "Comparar").
- Cada seção é um `<section id="...">` dentro do `<body>`.
- A voz (busca e leitura) fica no bloco `#atlasVoice`, no fim do arquivo, e é exposta como `window.AtlasVoz`.
- O mapa ilustrado está em `#mapas-originais`, com os pontos em `#atlasMapPins`. O modo 3D é o bloco `#atlasMap3D` (`window.AtlasMapa3D`); o relevo é o script `atlas-v86-relevo` (`window.AtlasRelevo`, WebGL puro). Arquivos do relevo em `tools/relevo/`: `limpar_textura.py` (tira nomes, ícones e botões pintados do mapa → constante `TEX`), `gerar_relevo.py` (altitude: cordilheiras traçadas à mão + montanhas detectadas na imagem) e `assar_luz.py` (sombras projetadas, oclusão e água → canais G e B da constante `HM`). Rode na ordem: limpar → gerar → assar.
- A Teia Viva está em `#teia-viva`. No celular ela roda em "modo leve" (`.atlas-litelist`).
- Os retratos ficam em `#atlas-portraits`. O evento `atlas:open-person` abre a ficha de um personagem.

## Globo de Arda e zoom contínuo (v12.0)

- O globo (`#arStage`, script `atlas-arda-script`) é uma **camada dentro do `#m3Stage`**, não uma seção separada. O script `atlas-v105-arda-go-script` faz a passagem: `AtlasArdaGo.fromME()` e `toME()`.
- A Terra-média do mapa 3D está colada na textura do globo em **projeção ortográfica** centrada em lon 12°, lat 35°, com 36° de largura (`tools/relevo/desenhar_arda.py`). É isso que faz o globo coincidir com a vista de cima do mapa (`AtlasMapa3D.flatPose()`). Se mudar o mapa-base, rode `desenhar_arda.py` de novo (numa pasta qualquer) e depois `python tools/relevo/embutir_arda.py <pasta>` para pôr a textura e o relevo do globo no `index.html`. Desde a 12.62 o globo mostra Númenor.
- A seção antiga `atlas-arda` continua existindo só para redirecionar para o mapa com o globo aberto.
- Navegação: Mapa, Teia e Grafo 3D ficam no grupo `mapa` ("Explorar") do array `G`.

## Regiões de detalhe do mapa 3D

- Cada região é um `<script id="atlas-detail-...">` que faz `window.ATLAS_DETAILS.push({rect,hm,tex,models,trees})`. O motor (`AtlasRelevo`) troca o terreno dentro de `rect` por uma malha própria, permite zoom até `zFit*110` ali e desenha os `models` (`smial`, `house`, `bigsmial`, `inn`, `mill`, `bridge`, `ferry`, `jetty`, `tree_big`, `stone`, `hay`, `sheep`, `fence`, `hedge`, `gate`).
- Cachoeira: `['fall',x,y,dx,dy,largura,z_topo,z_base]` (dx,dy = para onde a água cai). Barco: `['boat',x,y,rot,cor_da_vela,cor_do_casco]`.
- Tipos com altura absoluta (usados em Minas Tirith): `cylA`, `capA`, `boxA`, `houseA`, `polyA`, `discA`, `blobA`, `treeW`; e ainda `cyl`, `box`, `wall`, `boat`. `tops` dá a altura dos nomes de perto.
- Valfenda é gerada por `tools/relevo/desenhar_valfenda.py` e embutida por `embutir_valfenda.py`. Não há limite de regiões (v11.0): o terreno-base é recortado por uma textura-máscara (`tMask`), e só as até `MAXG`=4 regiões mais próximas da câmera ficam na GPU (`wantDets`/`syncDets`). Use retângulos com coordenadas inteiras e malha de no máximo 65.535 vértices (`GR` × tamanho). Hoje há Condado, Minas Tirith, Valfenda e Montanha da Perdição (`desenhar_montanha_perdicao.py`). A partir da v11.1, as regiões novas usam `tools/relevo/regioes/reg.py`: a classe `Region` cuida de relevo, textura, luz e emenda com a base; `embed()` embute no `index.html`; `integrate()` acrescenta os nomes de perto, o mergulho e a rota. Já foram feitas com ela Isengard, Abismo de Helm, Edoras, Moria, Lothlórien, Bri, Topo do Vento, Portão Negro, Minas Morgul/Cirith Ungol, Erebor/Valle, Cidade do Lago, Dol Guldur, Fangorn, Rauros/Amon Hen, Portos Cinzentos, Fornost, Pelargir, Dol Amroth, Barad-dûr, Floresta Velha, Salões de Thranduil, Carrocha/Beorn, Fano-da-Colina e Henneth Annûn (29 regiões ao todo). Lugar sem ponto no mapa geral precisa ganhar um (veja `BASE` em `integrar_lote6.py`), senão ninguém acha a região. Para lagos e mar, nivele a água na malha (veja `rauros.py` e `amroth.py`).
- Minas Tirith é gerada por `tools/relevo/desenhar_minas_tirith.py` e embutida por `embutir_minas_tirith.py`.
- O Condado é gerado por `tools/relevo/desenhar_condado.py` (depende das saídas de `desenhar_terra_media.py` e `assar_terra_media.py`). Os nomes de perto ficam em `PINS` (marcados em `SUBK`).

## Famílias (v12.6)

- Os parentescos ficam em `window.ATLAS_FAMILY` (script `atlas-familias-dados`): `n`=[nome, povo, sexo, chave da ficha], `p`=[filho, pai ou mãe], `s`=[cônjuges], `b`=[irmãos]. São gerados por `tools/familias/` a partir do Arda-Maps e do Middle-Earth Genealogy Project. **Licença dos dados: CC BY-NC-SA 4.0. Mantenha os créditos em `#atlasCreditosDados`** (seção Fontes).
- Correções feitas à mão ficam em `tools/familias/final.py` (`DROP_PAR`, `OV`, homônimos). Para corrigir um parentesco, edite ali e rode `parse.py` → `match.py` → `final.py` → `embed.py`.

## Reinos e Eras (v12.7)
- Dados em `<script id="atlas-reinos-dados">` (`window.ATLAS_REINOS`: id, nome, cor, eras SA/TA/GA, período, sede, governantes, aliados, inimigos, resumo, polígono em coordenadas do mapa 984×877). Script `atlas-reinos-script` cria o canvas `#m3Reinos` dentro de `#m3Plane` e o painel `#m3RealmBox`.
- O `render()` do mapa chama `window.AtlasReinos.draw(cam,W,H,relevo,zFit)`. Com relevo, os pontos são projetados com `AtlasRelevo.projector(cam,W,H)` (uma câmera por quadro). Some quando o zoom é de cena detalhada (`cam.z>zFit*7`).
- Fichas adaptadas do grot666/middle-earth-atlas (MIT): manter o crédito e o texto da licença em `#atlasCreditosDados`. Fronteiras redesenhadas em `tools/reinos/fronteiras.py`.

## Dia a dia (v12.8)
- Dados em `<script id="atlas-dias-dados">` (`window.ATLAS_DIAS` com `guerra` e `hobbit`: `cal` = rótulo de cada dia, `ev` = acontecimento por índice do dia, `tracks` = grupos com `pts` [dia, x, y, rótulo opcional]). Script `atlas-dias-script`: canvas `#m3Dias` e painel `#m3DiaBox`; desenhado pelo `render()` do mapa via `window.AtlasDias.draw`.
- O calendário segue o Condado (meses de 30 dias, com os dias de Yule e Lithe). Para regenerar: `tools/jornadas/data.py` (precisa do clone do Arda-Maps) e `integ.py`.
- "Reproduzir" é uma animação sob demanda que para no fim ou ao fechar o painel; não transformar em animação contínua.

## Calendário do Condado (v12.9)
- Seção `#calendario-condado` (aba "📆 Calendário" do grupo História), com o script `atlas-calendario-script` logo depois do `atlas-dias-script`, porque lê `window.ATLAS_DIAS` para marcar os dias com acontecimento.
- Regras (Apêndice D): o ano começa no 2º Iule, numa Trodia; o Dia do Meio do Ano e o Sobrelite não têm dia da semana; o Sobrelite entra a cada 4 anos, exceto no último ano do século. Correspondência aproximada: 9 de Afteryule ≈ 1º de janeiro.
- "Ver este dia no mapa" usa `window.AtlasDias.openAt(modo, índiceDoDia)`.

## Toque duplo no mapa (v12.11)
- No script do mapa: `m3Tap` detecta dois toques em até 350 ms e 40 px. Ele é chamado no `up()` dos ponteiros. `m3Dbl` chama `openPlace` do alfinete achado por `nearestPin`: primeiro o que está sob o dedo (`elementFromPoint`), senão o mais perto, até 60 px. O toque simples num alfinete espera 280 ms para não disputar com o toque duplo.
- `openPlace` mira dentro da cena detalhada: o deslocamento usa `deepZ`, não o zoom atual. `deepRetry` completa o voo quando `zMax()` libera o zoom.
- Os nomes do globo (`.ar-pin`) só recebem toques com `#arStage.on`. Sem isso, eles bloqueiam o mapa mesmo invisíveis.

## Barra do topo (v12.13)
- `atlas-barra-script` (fim do body) move `#atlasUxTop` para o início do body e põe `#atlasNavTabs` dentro dela. `atlas-barra-css` esconde o seletor de seção, a busca de seção e o ↑. Os elementos continuam existindo, porque outros scripts usam `#atlasUxSelect` para trocar de seção.

## Versão e atualização (v12.15)
- **A cada versão nova, atualize `window.ATLAS_VERSAO` no index.html E o arquivo `versao.json`.** O app compara os dois para avisar que há atualização.
- `window.atlasForcarAtualizacao()` remove o service worker e os caches e recarrega com `?v=`.

## Instalação (PWA)

- `manifest.webmanifest`, `sw.js` e os ícones `icon-*.png` permitem instalar o Atlas no Android. O `sw.js` usa "rede primeiro": com internet sempre baixa a versão nova; sem internet abre a última cópia. Ao mudar a lista de arquivos guardados, troque o nome do `CACHE`.

## Idioma

Os textos visíveis ficam em **português do Brasil**. Os nomes seguem a tradução brasileira de Tolkien (Bolseiro, Valfenda, Montanha da Perdição).

## Tradução de referência
- Nomes em português seguem a edição Martins Fontes (Lenita Esteves), que é a do dono: Montanha da Perdição, Templo da Colina, Rei dos Bruxos, Torre Escura, Tûk (com circunflexo, como nas árvores genealógicas impressas; o "Túk" do texto do PDF é erro de digitalização), Tuqueburgo, Terra dos Buques. Nomes de hobbits seguem as árvores do Apêndice C (Fossador, Roliço, Covas, Justa-Correia, Pé-Soberbo, Boncorpo, Corneteiro, Texugo, Jardineiro, Lindofilho).
- **Antes de revisar nomes, leia `tools/livros/REFERENCIA_MARTINS_FONTES.md`**: tabela de nomes, sobrenomes de hobbits, calendário e cuidados com os PDFs. Nunca coloque texto dos livros no repositório (ele é público); os PDFs ficam com o dono.

## Peso do index.html (12.106)
- O teste `teste_arquivo_leve.py` aceita o `index.html` até 14 MB (era 13 MB até a 12.105). O Jio liberou subir o limite em 26/12 para seguir com os lugares de perto de Beleriand, com a redução para depois.
- Pendente: reduzir o peso carregando os desenhos 3D (relevo, texturas, construções e árvores dos lugares de perto da Terra-média) só quando o leitor chega perto, como Beleriand já faz com `imagens/relevo/beleriand-*`. Quando isso sair, baixe o limite de novo.

## Beleriand em 3D (12.95)
- Segundo mapa 3D, da Primeira Era (O Silmarillion). Abre pelo botão 🌊 Beleriand do mapa e pela ficha de Beleriand no globo (`window.AtlasBeleriand.open()`), numa tela cheia própria (`#blrBox`).
- O motor do relevo virou fábrica: `window.AtlasRelevoFab({HM,LM,TEX,MW,MH,id,details,matas,models})` monta outro mapa; `window.AtlasRelevo` continua sendo a Terra-média, igual a antes (`tools/relevo/beleriand/motor_fab.py`).
- Exceção à regra de embutir: o relevo, a luz e a textura de Beleriand ficam em `imagens/relevo/beleriand-*` e só são baixados quando o leitor abre Beleriand, para não pesar na abertura do app. Por isso Beleriand só abre servido por http (site ou teste com servidor), não com o arquivo aberto direto do disco. O canal azul do relevo guarda a densidade das matas.
- Geradores em `tools/relevo/beleriand/`: `desenhar_beleriand.py` (desenho próprio; posições seguem o mapa do livro), `assar_beleriand.py` (grava os três arquivos com a impressão digital no nome), `lugares.py` (posições), `fichas.py` (fichas escritas pelo Atlas, sem trechos do livro, com o capítulo), `beleriand.js` e `beleriand.css` (o visualizador) e `integrar_beleriand.py` (põe tudo no `index.html`). Para mudar: edite, rode desenhar → assar → integrar, e apague os arquivos antigos de `imagens/relevo/beleriand-*`.
- Lugares de perto de Beleriand (desde a 12.98, Gondolin): `perto_<lugar>.py` grava o relevo e a textura em `imagens/relevo/beleriand-<lugar>-*` e um `perto_<lugar>.json` na pasta do desenho; o integrador junta todos em `ATLAS_BELERIAND.perto`. A borda do relevo de perto desce até a altura do mapa de fora nas últimas 6 unidades.
- Desde a 12.112, os lugares de perto novos usam `perto_base.py` (classe `Lugar`): o lugar só escreve `relevo`, `pinta` e `modelos`. A base cuida da luz, da emenda, do tom igual ao mapa de fora e da cor da água do mapa de fora (como o motor pinta: neve e água por cima da cor com luz), para não aparecer retângulo. `T['proprio']` marca o que é do lugar (fica fora da conta do tom); `T['agua_propria']` marca onde o lugar mudou a água do mapa (terra nova no mar, lago próprio).
- `agua_detalhe.py` (12.120) muda uma linha do motor: no lugar de perto, onde o mapa de fora tem água e a textura é azulada, conta como água inteira. Se o motor for gerado de novo, rode-o outra vez (não muda nada se já estiver).
- Árvores sorteadas (`arv`) caem também na água; num lugar com rio ou lago, prefira árvores postas uma a uma em `trees` (veja `perto_tol_galen.py`).
- Teste: `python tools/teste_beleriand.py [pasta para fotos]`.
