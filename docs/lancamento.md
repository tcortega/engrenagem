# Lançamento automático

```
push com version nova em pack.toml
  -> release.yml: monta, testa, liga um servidor de verdade e guarda como pendente
  -> noite.yml, 5h07: backup, atualiza e liga o servidor da MagnoHost
  -> publicar.yml: só se o servidor voltou bem, põe o pack no ar
  -> avisa no Discord, marcando o cargo
  -> o Prism de cada jogador baixa o que mudou ao abrir o jogo
```

- Push sem mudar a `version` só testa.
- Se o servidor não muda entre as versões, o pack sai na hora, sem esperar a noite.
- Com gente jogando às 5h07, espera até 1 hora. Se não esvaziar, fica para a madrugada seguinte. Ninguém é derrubado.
- Para não esperar: Actions > servidor e jogadores > Run workflow. Ele também só roda com o servidor vazio.
- A opção `simular` mostra o que mudaria no servidor e não mexe em nada.
- O horário automático só funciona com a variável `NOITE` = `ligada` no GitHub.
- O horário do GitHub é aproximado e pode atrasar.

## Quando falha

O GitHub manda e-mail e os jogadores continuam na versão de antes.
O `tools/deploy-servidor.py` devolve os mods e configs antigos e liga o servidor de novo.
Se nem isso der certo, ele deixa o servidor desligado, porque ligar com arquivos misturados pode estragar o mundo.
Nesse caso o log diz o nome do arquivo com os mods e configs de antes, na raiz do servidor.
Ele nunca restaura o mundo sozinho. O backup se chama `auto-antes-da-<versão>` e está no painel.

Não volte para uma versão antiga depois que alguém jogou na nova: blocos dos mods novos somem.

## Painel da MagnoHost

- A API do painel responde para as máquinas do GitHub [observed: 401 sem chave, três vezes, 31/12/2026].
- Há 2 vagas de backup, e o deploy usa uma [observed: API, 31/12/2026].
- Limite de envio: [unknown] até a primeira atualização de verdade.
- O servidor liga pelo `server.jar`, não pelo `fabric-server.jar` do zip [observed: comando de início no painel, 31/12/2026].
Por isso, trocar a versão do Fabric Loader exige trocar o `server.jar` à mão no painel.
- Diferença no `config/zenith/enchantments.cfg` é normal: o Zenith acrescenta os encantamentos dos outros mods quando liga [observed: 31/12/2026].

## Regras do deploy

- Só mexe em `mods/`, `config/` e no `fabric-server.jar` que ele instalou.
- O que ele instalou fica listado em `engrenagem-manifest.json`, na raiz do servidor. Só apaga o que está nessa lista.
- Só apaga backup que começa com `auto-`.
- Servidor desligado antes de começar é erro: alguém pode ter desligado de propósito.

## Aviso no Discord

Cada versão precisa de um `novidades/<versão>.md`, e o lançamento falha sem ele.
O texto é para o jogador: português informal, só o que muda no jogo, sem nome técnico nem travessão, até 1900 letras.
O `tools/avisar.py` posta depois que o servidor e o site já estão na versão nova.
Versão que ficou pelo caminho entra no mesmo aviso.
O webhook não depende da conta de ninguém. Se for apagado, crie outro no canal e troque o segredo.
Se só o aviso falhar, a versão já está no ar. Rode `tools/avisar.py <versão>` à mão, com as duas variáveis do Discord.

## O que é público

O repo e os logs das Actions são públicos.
O site fica em `https://tcortega.github.io/engrenagem/` e tem só a lista de mods, as configs, o Tierify e o atualizador.
Esse endereço redireciona para `unstripped.dev`, sempre em HTTPS, e o atualizador segue o redirecionamento [observed: curl e teste local, 31/12/2026].
Os outros jars nunca vão para release, artifact ou site, porque vários não podem ser redistribuídos.
Por isso a madrugada monta o zip do servidor de novo a partir da tag e compara com o `servidor.json` do que foi testado.
`tools/so-o-pack.py` barra o lançamento se aparecer qualquer arquivo que o pack não declara.

## Segredos no GitHub

| Nome | O que é |
|---|---|
| `MAGNO_PAINEL` | endereço do painel, com `https://` |
| `MAGNO_API_KEY` | chave de API da conta, começa com `ptlc_` |
| `MAGNO_SERVIDOR` | id curto do servidor, que aparece no endereço do painel |
| `MAGNO_ENDERECO` | `host:porta` do jogo |
| `DISCORD_WEBHOOK` | link do webhook do canal de novidades |
| `DISCORD_CARGO` | id do cargo que é marcado |

As cópias ficam em `~/secrets.env`.

## Atualizador dos jogadores

É o packwiz-installer 0.5.14, com versão e hash fixos em `tools/atualizador.py`.
`tools/instancia-prism.py` gera os dois zips que os jogadores usam uma vez, e eles também ficam no site.

- Ele só mexe no que ele instalou [observed: teste].
- Config que o jogador muda no jogo entra em `tools/preservar.py`, para não ser sobrescrita.
- Uma instalação 0.3.0 ou 0.7.0 vai direto para a atual [observed: teste].
- Importar o `Engrenagem.zip` em um Prism 12.0.0 zerado baixa o Java e os mods e abre o jogo [observed: Linux, modo demo].
- Um cliente instalado só pelo atualizador entra em um servidor instalado só pelo `deploy-servidor.py` [observed: 0.7.0, cliente Linux, painel de mentira, 31/12/2026].
- Windows: [unknown], ainda não testado.

## Testes

```sh
python3 tools/teste/deploy.py                    # deploy contra um painel de mentira, com 19 casos de falha e acerto
python3 tools/teste/avisar.py                    # aviso contra um Discord de mentira
python3 tools/teste/atualizador.py <pasta nova>  # atualizador em pasta vazia; aceita .mrpack antigo no fim
```
