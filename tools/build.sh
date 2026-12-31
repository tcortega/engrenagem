#!/bin/bash
# gera dist/: .mrpack do cliente (e do Docker) e zip do servidor para host pago
set -euo pipefail
cd "$(dirname "$0")/.."
FABRIC_SHA=2fce05bace73b3a85b2c9894d214d796a2fed29bf07ca5361f5eccc9026c2546
PW="${PACKWIZ:-$HOME/modpacks/.tools/packwiz}"
NAME=$(sed -n 's/^name = "\(.*\)"/\1/p' pack.toml)
SLUG=$(echo "$NAME" | tr "A-Z " "a-z-")
V=$(sed -n 's/^version = "\(.*\)"/\1/p' pack.toml)
S=dist/server; mkdir -p "$S/mods"
python3 tools/sync-mods.py "$S/mods" server
python3 -I tools/maps.py "$S/mods"
python3 -I tools/dimensoes.py "$S/mods"
python3 -I tools/certus.py "$S/mods"
python3 -I tools/tiers.py "$S/mods"
python3 -I tools/ipn-hints.py "$S/mods"
python3 tools/quests.py
sed -i.bak "s/^motd=.*/motd=$NAME/" server/server.properties
sed -i.bak "s/^\( *MOTD: \).*/\1$NAME/" server/docker-compose.yml
rm -f server/*.bak
python3 tools/preservar.py
"$PW" refresh
mkdir -p dist server/modpack
"$PW" modrinth export -o "dist/$SLUG-$V.mrpack"
cp "dist/$SLUG-$V.mrpack" server/modpack/modpack.mrpack
rsync -a --delete --exclude yosbr config/ "$S/config/"
cp server/server.properties "$S/"
[ -f "$S/fabric-server.jar" ] || curl -fsSL -o "$S/fabric-server.jar" https://meta.fabricmc.net/v2/versions/loader/1.20.1/0.19.5/2.0.1/server/jar
python3 -c 'import hashlib,sys; sys.exit(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest() != sys.argv[2])' "$S/fabric-server.jar" "$FABRIC_SHA" || { echo "fabric-server.jar com hash errado"; exit 1; }
rm -f "dist/$SLUG-server-$V.zip"
(cd "$S" && zip -qr "../$SLUG-server-$V.zip" mods config server.properties fabric-server.jar)
ls -lh dist | awk 'NR>1{print $5,$9}'
