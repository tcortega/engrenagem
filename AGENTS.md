# Engrenagem

Modpack de Minecraft 1.20.1 Fabric, para até 5 amigos.
Um deles tem PC fraco: Ryzen 5 5500U e uns 20 GB de RAM, com vídeo integrado [inferred: o processador é de notebook e ninguém citou placa dedicada].
Todo mod novo precisa ser medido em FPS e memória contra a versão anterior.
Leia também `docs/decisoes.md` (o que entrou, o que ficou de fora e por quê), `docs/servidor.md` (hospedagem), `docs/lancamento.md` (lançamento automático), `docs/quests.md` (livro de quests) e `docs/testes.md`.

## Regras

- O nome é Engrenagem. Nunca chame de "Prominence Lite".
- Só mods oficiais para Fabric 1.20.1, leves, e nada muito quebrado ou chato.
- Não publique o `.mrpack`, o zip do servidor nem jar de mod, em release, artifact ou site: o When Dungeons Arise e outros são All Rights Reserved e o `.mrpack` leva os jars do FTB. O único jar que pode é o Tierify, que é MIT.
- O site dos jogadores (GitHub Pages) só tem a lista de mods, as configs, o Tierify e o atualizador.
- O repo é público. Só entra o que o pack declara, e `tools/so-o-pack.py` confere isso em todo lançamento.
- Endereço do servidor, senhas, nicks e o webhook do Discord não entram no repo.
- Não mexa na instância do Prism com o jogo aberto, nem nas outras instâncias.
- Mudança de mod exige servidor e jogadores na mesma versão. Avise quando for o caso.
- Correção de bug começa reproduzindo no jogo (`docs/testes.md`).

## Onde fica cada coisa

| Caminho | O que é |
|---|---|
| `pack.toml`, `index.toml`, `mods/*.pw.toml` | pack do packwiz, com versão, URL e hash de cada mod |
| `mods/Tierify-*.jar` | único jar guardado aqui, alterado por `tools/tierify-nome.py` |
| `config/` | configs do cliente e do servidor |
| `config/yosbr/` | opções iniciais do jogador, que não sobrescrevem as dele |
| `config/paxi/datapacks/ajustes/` | datapack próprio: kit inicial, loot, qualidades do Tierify |
| `server/` | Docker, `server.properties` e geração de mapa |
| `tools/` | geradores e build |
| `novidades/` | o que mudou em cada versão, postado no Discord |
| `dist/` | saída do build, fora do git |

## Arquivos gerados

Não edite à mão. Mude o gerador e rode `tools/build.sh`.

| Arquivo | Gerador |
|---|---|
| `config/ftbquests/quests/` e `ajustes/data/ajustes/advancements/quests/` | `tools/quests.py`, a partir de `tools/quests/*.toml` |
| `ajustes/assets/engrenagem/textures/quests/` | `tools/titulos.py`, à mão |
| `ajustes/data/tiered/` | `tools/tiers.py` |
| loot tables com mapa em `ajustes/data/` | `tools/maps.py` |
| loot do Nether e do End e `ajustes/data/betternether/` | `tools/dimensoes.py` |
| `ajustes/data/ae2/` | `tools/certus.py` |
| `config/inventoryprofilesnext/integrationHints/` | `tools/ipn-hints.py` |
| `mods/Tierify-*.jar` | `tools/tierify-nome.py` |
| `ajustes/assets/emi_loot/lang/pt_br.json`, só os nomes de baú | `tools/baus.py`, à mão |
| `ajustes/assets/explorerscompass/lang/pt_br.json` | `tools/baus.py`, à mão, a partir de `tools/estruturas.txt` |
| `index.toml` | `packwiz refresh` |

## Lançar uma versão

O push de uma `version` nova em `pack.toml` dispara tudo. Como funciona: `docs/lancamento.md`.

1. O packwiz fica em `~/modpacks/.tools/packwiz`, ou no caminho da variável `PACKWIZ`.
2. Suba a versão em `pack.toml` e no nome do zip do servidor no `LEIAME.md`, e escreva `novidades/<versão>.md` para os jogadores.
3. Rode `tools/build.sh`.
4. Teste em cima de um mundo da versão anterior.
5. Commit em português, curto e em minúsculas, com os arquivos gerados. Push na `main`.
6. Confira a Action. De madrugada o servidor atualiza e, se ele voltar bem, os jogadores recebem.
