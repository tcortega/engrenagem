# Servidor

## Onde roda

Servidor pago na MagnoHost, em São Paulo.
O plano recomendado foi o Minecraft Pro com Ryzen 7 5700X e 8 GB, a R$ 47,99 por mês em 30/12/2026 [observed: tabela em magnohost.com.br/minecraft].
Qual plano foi contratado: [unknown].
O painel é baseado no Pterodactyl [inferred].

Endereço, senha e nicks não ficam neste repo.
Uma senha de SFTP, se for usada, vai em `~/secrets.env` como `MAGNO_SFTP_PASSWORD`.

A alternativa pronta é o Docker, em `server/docker-compose.yml`, com backup diário.
O passo a passo dele está no `LEIAME.md`.

## Instalar do zero em host pago

O `.mrpack` é só para o jogo. No host vai o zip do servidor.

1. Escolha Fabric, Minecraft 1.20.1, loader 0.19.5, Java 17 e pelo menos 6 GB de RAM.
2. Ligue uma vez, aceite a EULA e desligue.
3. Se ninguém jogou ainda, apague a pasta `world`, porque ela nasceu sem os mods.
4. Envie `dist/engrenagem-server-<versão>.zip` para a pasta do `server.properties` e descompacte ali. A pasta `mods` tem que ficar direto ali.
5. O arquivo de início é o `fabric-server.jar`.
6. Ligue e espere o `Done` no console.
7. A whitelist vem ligada: `whitelist add NICK` para cada jogador e `op NICK` para admin.

## Atualizar à mão, sem perder o mundo

O caminho normal é automático, em `docs/lancamento.md`. Isto é para quando ele não puder ser usado.

Gere o zip só com o que mudou, sempre contra a versão que está no servidor:

```sh
python3 -I tools/update-zip.py dist/engrenagem-server-<antiga>.zip dist/engrenagem-server-<nova>.zip dist/atualizacao-<nova>.zip
python3 -I tools/split-zip.py dist/atualizacao-<nova>.zip   # só se o painel recusar o tamanho
python3 -I tools/client-zip.py dist/atualizacao-jogo-<antiga>.zip dist/engrenagem-<antiga>.mrpack dist/engrenagem-<nova>.mrpack dist/atualizacao-jogo-<nova>.zip
```

O script não inclui o `server.properties`, para não trocar o do host.
Uma linha `SUMIU` na saída é um arquivo que precisa ser apagado à mão no servidor.
Se o zip antigo não existe mais, volte no commit daquela versão e rode o build.

1. Todo mundo sai do jogo. Desligue o servidor e faça um backup.
2. Envie o zip para a pasta do `server.properties`, descompacte aceitando substituir e ligue.
3. Cada amigo extrai o zip do jogo dentro da pasta `minecraft` da instância, com o jogo fechado.
4. No Mac, não arraste a pasta `mods` pelo Finder: ele pode substituir a pasta inteira em vez de juntar.

## Gerar o mapa antes

Gerar terreno é o que mais pesa no servidor quando alguém explora.
O Chunky já está no servidor e faz isso com antecedência.
Rode no console do painel, sem ninguém jogando, e só depois de atualizar o pack, para as estruturas novas entrarem no terreno novo:

```
chunky world minecraft:overworld
chunky center 0 0
chunky radius 1500
chunky start
```

- `chunky progress` mostra quanto falta. `chunky pause` e `chunky continue` param e retomam.
- Cada chunk ocupou uns 27 KB [observed: 1.681 chunks, 45 MB]. Raio de 1500 dá uns 35 mil chunks e perto de 1 GB; raio de 3000 dá uns 141 mil e perto de 4 GB [inferred]. Confira o espaço do plano.
- Ele pula o que já existe, então o mundo atual não muda.

## Jogador expulso por voar

É a opção `allow-flight` do `server.properties`, que o nosso pacote já traz como `true`.
O zip de atualização não mexe nesse arquivo e o painel do host pode ter outro valor [inferred], então confira lá.
Ela só vale depois de reiniciar o servidor.

## Versões

| Versão | O que mudou | Servidor precisa? |
|---|---|---|
| 0.2.1 | primeira versão no ar | sim |
| 0.2.2 | FallingTree | só o servidor |
| 0.3.0 | Tierify, Carry On, colheita com clique direito, porta dupla, organizador de inventário, descrição de encantamento | sim, junto com os jogadores |
| 0.4.0 | Dark Utilities e Spiky Spikes | sim, junto com os jogadores |
| 0.4.1 | nome, cor e encaixes do Zenith voltam a aparecer | não, se já estiver na 0.4.0 |
| 0.5.0 | barra de vida, Nature's Compass e Bumblezone | sim, junto com os jogadores |
| 0.6.0 | Comforts, NetherPortalFix, Polymorph, End Remastered e YUNG's de End, monumento e cabana de bruxa | sim, junto com os jogadores |
| 0.7.0 | Create com Crafts & Additions, New Age, Copycats+ e Steam 'n' Rails | sim, junto com os jogadores |
| 0.8.0 | livro de quests novo, nenhum mod novo | sim, junto com os jogadores |
| 0.9.0 | Nether novo: BetterNether, Moog's Nether Structures e YUNG's Better Nether Fortresses | sim, junto com os jogadores |
| 0.10.0 | End novo, Bosses of Mass Destruction, Things, Mutant Monsters, Friends & Foes, Supplementaries, Ping Wheel, Magnum Torch, EMI Loot, EMI Trades e EMI Ores | sim, junto com os jogadores |
| 0.10.1 | a drusa de certus infalível do AE2 sai inteira com Toque Suave | sim, junto com os jogadores |
| 0.11.0 | Explorer's Compass | sim, junto com os jogadores |
| 0.11.1 | Luck no craft e na reforja, botões da mochila | sim, junto com os jogadores |
| 0.12.0 | Sawmill | sim, junto com os jogadores |
