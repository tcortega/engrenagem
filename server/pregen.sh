#!/bin/sh
# gera o mapa antes de jogar: raio de 3000 blocos no overworld, 1000 no nether
set -e
cd "$(dirname "$0")"
r() { docker compose exec -T mc rcon-cli "$@"; }
r chunky world minecraft:overworld; r chunky radius 3000; r chunky start
r chunky world minecraft:the_nether; r chunky radius 1000; r chunky start
echo "acompanhe com: docker compose exec mc rcon-cli chunky progress"
