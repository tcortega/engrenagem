# Engrenagem

Minecraft 1.20.1, Fabric.
Tech Reborn, Powah, AE2, encantamentos do Zenith, trims com efeito, mochila, baús com upgrade e quests.

## Instalar

1. Baixe o [Prism Launcher](https://prismlauncher.org) e entre com a sua conta.
2. Clique em Adicionar instância > Importar e cole este link: `https://tcortega.github.io/engrenagem/Engrenagem.zip`
3. Abra o jogo. Na primeira vez demora mais, porque ele baixa os mods.
4. Em Multijogador, adicione o endereço do servidor.

A memória já vem certa. Não coloque mais: não ajuda e pode travar.

### Quem já joga pelo Prism

Uma vez só, com o jogo fechado:

1. Baixe o [atualizador](https://tcortega.github.io/engrenagem/engrenagem-atualizador.zip) e extraia dentro da pasta `minecraft` da instância, a que tem a pasta `mods`.
2. Clique na instância > Editar > Configurações > Comandos personalizados e ative.
3. Cole a linha do `LEIA.txt` em Comando de pré-inicialização.

### Quem joga por outro launcher

Mude para o Prism, porque é ele que roda o atualizador.
Depois de importar e abrir uma vez, feche o jogo e copie da pasta antiga para a pasta `minecraft` nova: `options.txt` e a pasta `xaero`, que tem o mapa.
O personagem e a base ficam no servidor, então nada se perde.

## Teclas

| Tecla | O que faz |
|---|---|
| J | livro de quests |
| R / U | no inventário, receita e usos do item |
| B | abre a mochila vestida |
| M | mapa |
| H | marca um ponto no mapa |
| K | terminal sem fio do AE2 |
| Clique do meio (rodinha) | organiza o inventário ou o baú |
| Agachado + clique direito, mão vazia | pega baú ou animal no colo |
| Agachado ao quebrar um tronco | quebra só aquele bloco, não a árvore |

## Se ficar lento

Antes de mexer no jogo, principalmente em notebook:

1. Jogue com o carregador ligado e com o modo de energia do Windows em Melhor desempenho.
2. Atualize o driver de vídeo pelo site da AMD, Intel ou Nvidia.
3. Feche navegador, Overwolf e outros programas pesados.
4. Se o notebook tem placa dedicada, aperte F3 e veja se o nome dela aparece à direita.

Depois mude uma coisa por vez, nesta ordem, em Opções > Configurações de vídeo:

1. Distância de renderização: 10 para 8, depois 6.
2. Resolução da tela: 1920x1080 para 1600x900. É o que mais ajuda em vídeo integrado.
3. Partículas: Mínimo.
4. Sincronização vertical: desligada, se o jogo fica abaixo de 60 FPS.

Não aumente a memória e não cole argumentos de Java da internet: neste pack não ajuda.

Se continuar ruim, digite `/sparkc profiler start --timeout 60`, jogue por um minuto e mande o link que aparecer.
Esse link é público para quem o tiver.

## Atualizar

É automático: toda vez que você abre o jogo pelo Prism, ele confere e baixa só o que mudou.
As versões novas saem de madrugada, junto com o servidor.
Se não conseguir entrar, feche o jogo e abra de novo pelo Prism.
Se aparecer um erro de internet na atualização, clique em `Continue without updating` para jogar assim mesmo.
Suas opções, teclas e mapa ficam como estão.

## Servidor

### Com Docker

1. Copie a pasta `server/` para a máquina.
2. Copie `.env.example` para `.env` e preencha.
   `PLAYERS` são os nicks que podem entrar, separados por vírgula.
   `EULA=TRUE` significa que você leu e aceita a [EULA](https://aka.ms/MinecraftEULA).
3. Rode `docker compose up -d`.
4. Antes de jogar, rode `./pregen.sh` para gerar o mapa.

O backup roda uma vez por dia, em `backups/`, e guarda 7 dias.

### Em host pago

Escolha Java 17 e pelo menos 6 GB de RAM.
Envie o conteúdo de `engrenagem-server-0.11.1.zip` e use `fabric-server.jar` como arquivo de início.
A whitelist vem ligada: adicione os nicks com `whitelist add NICK` no console.

## Mexer no pack

- O kit inicial fica em `config/paxi/datapacks/ajustes/data/ajustes/functions/kit_inicial.mcfunction`.
- As quests ficam em `tools/quests/`, não nos arquivos `.snbt`. Veja `docs/quests.md`.
- `tools/build.sh` gera tudo de novo em `dist/`.
- Não publique o `.mrpack` nem o zip do servidor: eles levam mods que não podem ser redistribuídos.
