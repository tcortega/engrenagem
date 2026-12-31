#!/bin/bash
# servidor de teste local, em primeiro plano: servidor.sh <zip do servidor> [pasta]
# so escuta em 127.0.0.1:25599, sem conta original. Para com: rcon.py stop
set -euo pipefail
ZIP=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
DIR=${2:-$HOME/modpacks/.test-servidor}
JAVA=${JAVA:-$HOME/Library/Application Support/PrismLauncher/java/java-runtime-gamma/bin/java}
[ -e "$DIR" ] && { echo "$DIR ja existe, apague antes"; exit 1; }
mkdir -p "$DIR"; cd "$DIR"
unzip -q "$ZIP"
echo "eula=true" > eula.txt
grep -vE '^(white-list|enforce-whitelist|online-mode)=' server.properties > p && mv p server.properties
cat >> server.properties <<P
server-ip=127.0.0.1
server-port=25599
enable-rcon=true
rcon.port=25598
rcon.password=local-test
online-mode=false
white-list=false
enforce-whitelist=false
level-seed=4242
P
exec nice -n 10 "$JAVA" -Xms2G -Xmx4G -jar fabric-server.jar nogui < /dev/null
