# Livro de quests

O livro tem 374 quests em 20 abas, escritas em `tools/quests/`.
`tools/quests.py` transforma isso em `config/ftbquests/quests/` e em conquistas invisíveis no datapack `ajustes`.

## Como mudar

1. Edite o `.toml` da aba.
2. Rode `python3 tools/quests.py`.
3. Rode `python3 tools/quests.py --conferir <jars>`, com os jars do pack e o jar do Minecraft 1.20.1.
4. No servidor de teste, use `/ftbquests reload` e olhe a aba no jogo.

`python3 tools/quests.py --lista textos` e `--lista premios` juntam tudo em uma lista só, para revisar.

| Arquivo | O que é |
|---|---|
| `livro.toml` | grupos, ordem das abas e cor de cada grupo |
| `<aba>.toml` | as quests de uma aba |
| `premios.toml` | tabelas de escolha e de caixa sorteada |
| `conquistas.toml` | gatilhos próprios, usados por `feito:` |
| `antigas.txt` | quests que já foram lançadas, para avisar quando uma some |
| `nomes.json` | nomes que não seguem o padrão, gerado com `--nomes <jars>` |

## Uma quest

```toml
[[quest]]
id = "mochila2"
antigo = "comeco/mochila2"
pos = [2, 3]
titulo = "Mochila maior"
sub = "45 espaços e 3 melhorias"
texto = """
Na bancada de ferraria, use [travelersbackpack:iron_tier_upgrade].
"""
tarefas = ["travelersbackpack:iron"]
premios = ["travelersbackpack:blank_upgrade*2", "xp:80"]
depois = ["bau"]
```

- **Nunca mude o `id` de uma quest lançada.** O progresso dos jogadores depende dele. Para mudar de aba ou de nome, ponha o endereço de antes em `antigo`.
- `[mod:item]` escreve o nome do item no idioma de cada jogador, e `{key.sneak}` escreve a tecla que ele usa.
- `[[aba/quest|texto]]` vira link, `**texto**` destaca e `---` quebra a página.

| Tarefa | Conclui quando |
|---|---|
| `mod:item*4` | tem o item |
| `tem:a,b*3,#tag` | tem qualquer um deles |
| `entrega:mod:item*64` | entrega o item, que é consumido |
| `adv:mod:conquista` | faz a conquista de um mod |
| `feito:nome` | cumpre o gatilho de `conquistas.toml` |
| `mob:mod:mob*10` | mata, contando a partir de agora |
| `struct:mod:estrutura` ou `struct:#mod:tag` | entra na estrutura |
| `dim:`, `bioma:`, `ver:`, `usar:`, `stat:` | entra na dimensão ou no bioma, olha, clica no bloco, chega no número |
| `ok:Texto` | clica. Use só quando não der para detectar |

## Regras do conteúdo

- Cada quest diz o que é, como usa, o erro que todo mundo comete e o que ela abre.
- Nenhum prêmio é de nível acima da quest. Nada de gema boa, artefato ou máquina pronta.
- Contrato volta depois de 20 h e paga uma vez por time.
- Antes de afirmar algo sobre um mod, confira na receita, na config ou no jogo.
- Antes de pedir uma estrutura, veja a raridade dela. O donjon do Nether é 1 em 91 e o mais perto ficou a 32 mil blocos, por isso a quest aceita qualquer construção nova do Nether [observed: `nether_structures.json` do mod e `/locate` na semente de teste].

## Testes

Com o servidor e o cliente de `docs/testes.md` no ar:

```sh
python3 tools/teste/livro.py             # entrega cada item e conquista e confere que toda quest conclui
python3 tools/teste/gatilhos.py mobs     # mata de verdade
python3 tools/teste/gatilhos.py corpo    # olha, cai e morre
python3 tools/teste/gatilhos.py mundo    # entra em cada estrutura e dimensão
```

O `livro.py` sozinho não prova `mob:`, `struct:` e parecidos, porque ele conclui essas tarefas por comando.
A lista delas sai no fim.

## O que foi visto no FTB Quests 2001.4.18

- Um id inválido derruba o livro inteiro no carregamento, e o log não diz qual é [observed]. O gerador recusa id com caractere errado.
- Em modo espectador nada conta, a não ser conquista [observed].
- Imagem nova do resource pack só aparece depois de reabrir o jogo [observed].
- `/ftbquests change_progress ... reset` não grava na hora, e um `reload` logo depois traz o progresso de volta [observed].
- O botão "Submit" da entrega está fixo em inglês no código do mod [observed: `ValidItemsScreen.java`].
- Em time, as mortes e as entregas somam, cada um pega o próprio prêmio e o contrato paga só o primeiro que clicar [observed: dois clientes, 31/12/2026].
- Progresso do livro antigo continua valendo: 24 e 8 quests concluídas antes, as mesmas depois [observed: cópia do servidor aberta no livro novo].

## Títulos

As imagens de título saem de `tools/titulos.py`, com a fonte Jersey 15.
Rode de novo só quando mudar uma `[[faixa]]`.
