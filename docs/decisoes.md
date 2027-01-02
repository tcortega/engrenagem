# Decisões

## Base

- **1.20.1 Fabric**, mesmo existindo versão mais nova: é onde Tech Reborn, Powah, AE2, Zenith e Better Trims têm versão estável juntos [observed: API do Modrinth, 30/12/2026]. O custo é ficar sem o conteúdo da 1.21 em diante.
- A inspiração é o Prominence II, com as versões e parte das configs dele, mas com 124 mods no jogo em vez de 460.
- O mundo fica preso na 1.20.1.

## Ficaram de fora

- **Sophisticated Backpacks e Storage**: o port para Fabric não é oficial. No lugar: Traveler's Backpack, Iron Chests e Storage Drawers.
- **Industrial Reborn**: beta de 2024, repositório sumiu, o Soul Vial não tem lista de bloqueio e o spawner poderia clonar bosses. No lugar: Dark Utilities e Spiky Spikes.
- **Modern Industrialization, Ad Astra e Botania**: peso e repetição.
- **Estrogen, Testosterone e Create Questing**: os outros mods de Create do Prominence. Os dois primeiros não são de máquina e o Estrogen é alpha com 30 MB. O terceiro é só um tema para o livro de quests.
- **Noisium e Structure Layout Optimizer**: não mudaram o tempo de gerar mapa [observed: 29 a 30 s para 961 chunks, com e sem eles, duas rodadas de cada].
- **MoreCulling e Enhanced Block Entities**: sem ganho que apareça [observed: floresta igual ou pior, 561 baús de 79 para 81 FPS no melhor caso].
- **C2ME**: ainda é alpha para esta versão.
- **Farmer's Delight**: ninguém quer cozinhar.

## Ajustes próprios

- **Zenith**: limites de encantamento do Prominence e módulo de aventura ligado (afixos, gemas e bosses), que lá é desligado.
- **Tierify**: nenhuma qualidade piora o item e os bônus máximos foram reduzidos. Está em `tools/tiers.py`.
- **Carry On**: não carrega spawner nem máquina.
- **Explorer's Compass**: entrou na 0.11.0, difícil de conseguir. A receita pede a anima do Lich e o espinho da Flor do Vazio, cada busca custa 3 níveis e ela quebra depois de 10 achados. O conserto do mod, só com uma bússola comum, foi trocado por fragmento de eco e diamante. A lista de estruturas em português vem de `tools/estruturas.txt`.
- **Sawmill**: o cortador de pedra para madeira, na 0.12.0, com a config padrão.
  Ele gera as receitas sozinho a partir das de bancada: 1.491, em uns 60 ms, incluindo BetterNether, BetterEnd, Storage Drawers, Supplementaries e Tech Reborn [observed: servidor de teste].
  As receitas que pareciam estranhas, como o pergaminho da waystone com 5 juncos do Nether, batem com o custo na bancada [observed: receitas dos jars].
  O mod só tem integração com o JEI, então o EMI não mostra as receitas [observed: jar e jogo]. Uma nota em `ajustes/assets/emi/recipe/additions/` avisa isso na página da Serra.
  Os botões do Inventory Profiles Next cobriam a busca da Serra, e `tools/ipn-hints.py` tira eles de lá.
  O Carpinteiro e as casas dele só aparecem em vila nova. Quem puser uma Serra perto de um aldeão sem profissão também consegue um [observed].
- **Texto das duas bússolas**: na direita da tela, porque na esquerda ficava em cima do minimapa.
- **FallingTree**: limite de 300 troncos. Agachado quebra só um bloco.
- **Mapas de tesouro**: busca limitada, porque a original pode travar o servidor. Está em `tools/maps.py`.
- **`max-tick-time` de 300000**: procurar estrutura rara passa do limite padrão de 60 s.
- **Bumblezone**: baús com raridade do Zenith de uncommon a epic, como no Nether. Sem isso saía mythic, e a dimensão é fácil de entrar cedo.
- **Nether novo**: BetterNether, Moog's Nether Structures e YUNG's Better Nether Fortresses, na 0.9.0. O Prominence usa os dois primeiros e o Moog's Fortress Reimagined, que não está no Modrinth para 1.20.1 [observed: API, 31/12/2026]. Só aparece em área nova.
- **BetterNether, cipós**: o cipó pendurado derruba o FPS pela metade. Os dois biomas de cabeça para baixo estão desligados em `config/bclib/biomes.json`, e `tools/dimensoes.py` raleia os cipós dos outros.
- **BCLib**: a sincronização de mods e configs dele fica desligada nos dois lados, porque quem atualiza os jogadores é o packwiz. A tela de boas-vindas e o aviso de versão também.
- **Loot do Nether**: `tools/dimensoes.py` troca lingote de netherite por fragmento e tira a maçã dourada encantada das estruturas do Moog's, menos da arena do dragão.
- **Olho do Nether**: a fortaleza do YUNG's quase não usa o baú `nether_bridge`, o único com esse olho. `tools/dimensoes.py` põe ele nos baús dela e no tesouro da megafortaleza.
- **End novo**: BetterEnd e Moog's End Structures, na 0.10.0. Ninguém tinha ido ao End no servidor, então ele nasce inteiro novo [observed: a pasta DIM1 não tinha região]. A Floresta de Lanternas dava 30 FPS e está desligada em `config/bclib/biomes.json`.
- **Loot do End**: `tools/dimensoes.py` troca o lingote de netherite do meganavio por fragmento e limita o aeternium da vila a um por sorteio.
- **Chefes**: Bosses of Mass Destruction, com `eternalNighttime` desligado para o Lich não prender a noite do mundo [inferred: pelo nome da opção]. A versão para 1.20.1 é beta, a mesma do Prominence.
- **Things**: a Agglomeration fica desligada, como no Prominence, porque junta vários acessórios em um espaço só. O Catalisador de Endurecimento deixa um item inquebrável por uma estrela do Nether, 2 netherites e 30 níveis.
- **Friends & Foes, Mutant Monsters, Supplementaries, Ping Wheel e Magnum Torch**: entraram na 0.10.0 com a config do Prominence ou a padrão.
- **EMI Loot, EMI Trades e EMI Ores**: mostram de qual mob, baú, troca ou altura de mina o item vem. As gemas e afixos do Zenith não aparecem ali, porque são sorteados fora da tabela [observed: bytecode]. O EMI Loot está preso na 0.6.6: da 0.7.0 em diante ele pede o Fzzy Config, que deixa uma thread viva e o processo do servidor nunca termina depois do `stop`, o que travaria a atualização da madrugada [observed: 0.7.7 e 0.7.4 vivas depois de 45 e 130 s; sem ele o servidor sai em uns 35 s].
- **Supplementaries e o loot do Zenith**: ele aninha tabelas nos baús do jogo, e o Zenith perde o nome do baú. A masmorra ficava sem nenhuma gema nem afixo, e outros baús dobravam [observed: 377 tabelas, 0.9.0 contra 0.10.0]. O filtro em `ajustes/pack.mcmeta` tira essas tabelas, e as primeiras linhas de Loot Rules em `config/zenith/adventure.cfg` compensam os baús onde outro mod também aninha. O custo: semente de linho, corda, bomba, aljava e globo do Supplementaries não saem mais em baú.
- **Luck**: pesa no craft e na reforja (`luckReforgeModifier` 0.05) e nos baús.
  No Tierify original a reforja ignora o Luck [observed: bytecode], e acima de 26 o craft dá erro: o item sai sem qualidade e o material não é gasto [observed: no jogo, com 27, 30, 45 e 64].
  `tools/tierify.py` troca essas duas contas pelas de `tools/tierify/Sorte.java`, em que nenhum peso fica abaixo de 1.
  Em 3.000 sorteios por caso, de 0 a 64 de Luck, nenhum erro, e com 0 de Luck as chances são as de antes.
  Na galena, lendário ou mítico vai de 17% com 0 de Luck para 72% com 20, e para aí [observed: servidor de teste].
  O máximo possível é 64,4 de Luck, com tudo mítico e gemas perfeitas [observed: jogador de teste].
  Cada ponto dá 10% de chance de o baú sortear de novo a gema e o afixo (`ajustes/loot_modifiers/`), então 10 de Luck é um sorteio inteiro a mais. Em 120 masmorras, de 0 para 10 de Luck: gemas de 0,19 para 0,53 por baú e itens com afixo de 0,57 para 1,21 [observed: servidor de teste].
- **Barra de vida**: config do Prominence, só aparece no mob que está na mira ou atacando. A tecla H dela fica desligada, porque é a de marcar ponto no mapa. Quem já tinha o pack precisa desligar à mão.
- **End Remastered**: o portal pede 12 olhos diferentes entre 16, e o olho de ender comum não serve. A mansão do Dungeons and Taverns usa baús próprios, então o Magical Eye foi apontado para `illager_mansion/library_chest`. `CAN_REMOVE_EYE` fica ligado porque um portal já gerado pode ter um olho comum preso no quadro, e sem tirar ele o portal não abre.
- **YUNG's Better End Island**: o dragão só nasce quando alguém chega perto da torre. Se alguém já visitou o End antes da 0.6.0, os pilares antigos ficam junto dos novos e são 20 cristais em vez de 10 [observed]. O mod tem o comando `/end_island reset` para isso [unknown: não testado], com backup antes.
- **Create**: entrou na 0.7.0 com os addons de máquina do Prominence (Crafts & Additions, New Age, Copycats+ e Steam 'n' Rails). A config é a padrão, quase igual à de lá.
- **Textos do Create**: `config/paxi/resourcepacks/ajustes` dá nome a três categorias do Crafts & Additions que apareciam com o código no EMI.
- **Livro de quests**: refeito na 0.8.0, com uma campanha em cinco atos e uma aba por mod. O progresso antigo continua valendo. Como escrever: `docs/quests.md`.
- **Tradução do FTB Quests**: a do mod cobre 141 de 583 textos. O resource pack `ajustes` completa os que o jogador vê.
- **Drusa de certus infalível**: sai inteira com Toque Suave desde a 0.10.1. No AE2 original ela sempre piora um nível, e as outras três já saíam inteiras [observed: loot tables do AE2 15.4.12].
- **Botões do Inventory Profiles Next**: escondidos na tela da waystone, onde cobriam a engrenagem.
- **Kit inicial**: ferramentas de madeira e 10 pães.

## Tierify e Zenith

São dois sistemas separados de raridade, e o mesmo item pode ter os dois.

- Tierify: tag `Tiered`, etiqueta antes do nome (UNCOMMON, RARE).
- Zenith: tag `affix_data`, nome inventado e colorido, encaixes de gema. Só estes entram na Salvaging Table.

Até a 0.4.0 o Tierify desenhava a dica por cima e escondia o Zenith, e aparecia `ZENITH_REMOVE_MARKER`.
A correção tem duas partes [observed: antes e depois no jogo]:

1. `tieredTooltip: false` em `config/tierify-client.json5` devolve os encaixes.
2. `tools/tierify.py` altera uma constante do jar, para o Tierify não renomear item do Zenith. A licença dele é MIT.

Ao atualizar o Tierify, refaça os dois passos e confira no jogo.

## Medidas

- 150 baús de `simple_dungeon`: 60 itens do Zenith, 13 raros [observed: servidor de teste, 0.4.0].
- 40 blazes por bloco da farm: espinho de ferro 20 varas sem XP, espinho de diamante 19 varas com XP, diamante com Looting IV 94 varas com XP, placa de dano de jogador 16 varas com XP, placa de dano comum nada [observed].
- 100 zumbis por bloco da farm: nenhuma gema do Zenith [observed].
- Bumblezone, 0.4.1 contra 0.5.0: memória do cliente de 445 para 478 MB depois do GC, tempo de abertura parecido, 20 TPS explorando a dimensão com um jogador [observed]. Dos 83 MB do jar, 74 são música.
- Explorer's Compass: a busca é dividida entre os ticks, mas o servidor para enquanto monta uma estrutura gigante. Pior caso de 4,5 s na Fortaleza Kayra e 3,1 s no Palácio de Shiraz, com o servidor recém-ligado. Depois, de 0,6 a 1,5 s na pior busca de cada rodada, e quase todas sem parada [observed: servidor de teste, 1/1/2027]. Diminuir o raio não resolve, porque uma amostra só já causa a parada. O Structure Layout Optimizer não mudou isso [observed: mesma semente, 15 buscas com e 15 sem]. O Antonio aceitou essas paradas.
- 0.10.1 contra 0.11.0: memória do cliente igual, 1,0 GB depois do GC. FPS máximo de 53 com a bússola e de 52 a 55 sem, no mesmo ponto [observed]. A máquina de teste estava ocupada e as médias variaram demais, então uma diferença pequena de FPS é [unknown].
- 0.11.1 contra 0.12.0, mesmo mundo e mesmos pontos: montanha com média de 56 e 57 FPS, vila 48 e 48. Memória do cliente depois do GC: 1.041 e 1.043 MB [observed: cliente de teste desenhando pelo processador, 720p, distância 5, 2/1/2027].
- Nature's Compass, pior caso (bioma que não existe na dimensão): 24.532 amostras em cerca de 1 s, a 20 TPS [observed].
- Teleporte por comando para 2000 blocos em área nunca gerada: o servidor trava uns 10 s, com ou sem Bumblezone [observed].
- Linhas `POI data mismatch` no log aparecem ao gerar a Bumblezone, umas 20 por sessão de teste [observed]. Parecem inofensivas [inferred].
- Chance de cada olho por baú, em 200 baús: deserto 6%, selva 48%, iglu 69%, posto de saqueadores 33%, tesouro enterrado 36%, mina 24%, mansão (biblioteca) 10%, fortaleza 27%, bastião 50%. Por mob, em 60 mortes: Wither 100%, guardião ancião 33%, evoker 5%, bruxa 10% (pupila), cavalo esqueleto 33% (alma) [observed].
- Portal aberto no jogo em quadros comuns com 12 olhos: olho repetido e olho comum são recusados [observed].
- FPS, 0.3.0 contra 0.6.0, mesmo mundo e mesmo ponto: floresta com lago 53 e 52, vila na neve 75 e 74, Nether 122 e 121. Bumblezone na 0.6.0: 62 [observed: cliente de teste desenhando pelo processador, 720p, distância 5]. O número no PC fraco será outro; o que vale é a diferença.
- Memória do cliente na 0.6.0 depois do GC: 498 MB, medida depois de visitar 3 dimensões.
- Create, 0.6.0 contra 0.7.0: floresta com média de 48 e 51 FPS sem ele, 52 e 50 com ele, ou seja, sem diferença. 288 engrenagens girando na tela: 71 FPS [observed: mesmo cliente de teste].
- Create, memória do cliente depois do GC, no mesmo ponto: de 504 para 808 MB. O processo inteiro foi de 2,5 para 3,6 GB [observed].
- Create, servidor: 20 TPS com 288 engrenagens, prensa e alternador, e 470 MB de memória depois do GC, com um jogador [observed].
- Create com os outros mods: a prensa aceita latão do Tech Reborn e o Alternator carrega a célula do Powah [observed].
- Livro de quests, 0.7.0 contra 0.8.0, mesmo mundo e mesmo ponto: memória do cliente depois do GC 819 e 820 MB, entrada no servidor em 2 s nas duas. O livro novo abre em menos de 0,1 s [observed: cliente de teste, 31/12/2026].
- Minério de zinco do Create: 251 blocos em 4 chunks novos e nenhum em 4 chunks antigos [observed].

- Nether, 0.8.0 contra 0.9.0, mesmo mundo, média em cada ponto: antes de 50 a 82 FPS, agora de 44 a 99 na maioria dos biomas. Pântanos de 41 a 73 e selva de 36 a 50, contra 49 na floresta da superfície. Os biomas de cabeça para baixo davam de 22 a 33 e saíram [observed: cliente de teste desenhando pelo processador, 720p, distância 5].
- Nether novo, memória do cliente depois do GC: de 848 para 924 MB. Gerar 256 chunks do Nether: de 4,3 para uns 6,7 s [observed].
- Olho do Nether em 200 baús: `keep` 18%, `worship` 27%, `nether_bridge` 35%, tesouro da megafortaleza 10% [observed].
- End novo, FPS médio na 0.10.0: de 43 a 75 na maioria dos biomas, 38 na selva de guarda-chuvas, contra 53 a 58 na superfície. A Floresta de Lanternas dava 30 e saiu [observed: cliente de teste desenhando pelo processador, 720p].
- 0.9.0 contra 0.10.0, mesmos três pontos exatos: superfície 63 e 72 FPS antes, 62 e 66 agora; Nether 49 antes, 46 agora. Memória do cliente depois do GC, com três dimensões ou pontos visitados: de 885 para 1132 MB. Gerar 256 chunks do End: de 1,6 para 5,5 s [observed: cliente de teste].

## Em aberto

- Trens, montagem grande do Create e reator do New Age não foram testados.
- Não dá para pular segurando Ctrl no macOS. A causa é [unknown].
- Uma vez, na 0.9.0, o servidor de teste travou para sempre gerando mapa (`Missing Palette entry for index 6`, na luz) [observed]. Depois disso foram 11.776 chunks na 0.9.0 e 13.568 na 0.10.0 sem repetir [observed]. A causa é [unknown].
- A luta com a Manopla do Nether não foi jogada até o fim: ela só toma dano no olho, e comando não mata.
- NetherPortalFix e Polymorph só foram testados até carregar e entrar no servidor.
- Dois jogadores ao mesmo tempo, TPS com base grande e FPS no PC fraco não foram medidos.
