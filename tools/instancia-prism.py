#!/usr/bin/env python3
"""Zips que os amigos usam uma vez so: instancia-prism.py [outro link, so para teste]

dist/Engrenagem.zip               instancia pronta, para importar no Prism
dist/engrenagem-atualizador.zip   para quem ja tem a instancia: extrair na pasta minecraft
"""
import json, sys, tomllib, zipfile
from pathlib import Path

import atualizador

raiz = Path(__file__).resolve().parent.parent
link = sys.argv[1] if len(sys.argv) > 1 else atualizador.LINK
if not link.endswith("/pack.toml"):
    raise SystemExit("o link precisa terminar em /pack.toml")
pack = tomllib.loads((raiz / "pack.toml").read_text())
cmd = atualizador.comando(link)
cfg = f"""[General]
ConfigVersion=1.3
InstanceType=OneSix
iconKey=default
name={pack['name']}
OverrideCommands=true
PreLaunchCommand="{cmd.replace('"', chr(92) + '"')}"
OverrideMemory=true
MinMemAlloc=2048
MaxMemAlloc=5120
"""
mmc = {"formatVersion": 1, "components": [
    {"uid": "net.minecraft", "version": pack["versions"]["minecraft"], "important": True},
    {"uid": "net.fabricmc.fabric-loader", "version": pack["versions"]["fabric"]}]}
leia = f"""ATUALIZADOR DO {pack['name'].upper()} (faz uma vez so)

1. Feche o jogo.
2. Os dois arquivos .jar deste zip ficam dentro da pasta minecraft da instancia,
   a mesma que tem a pasta mods.
3. No Prism: botao direito na instancia > Editar > Configuracoes > Comandos personalizados.
   Marque a caixa de ativar e cole a linha abaixo em "Comando de pre-inicializacao":

{cmd}

4. Abra o jogo pelo Prism. Daqui pra frente ele atualiza sozinho.
"""
(raiz / "dist").mkdir(exist_ok=True)
jars = list(atualizador.jars())
with zipfile.ZipFile(raiz / "dist/Engrenagem.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("instance.cfg", cfg)
    z.writestr("mmc-pack.json", json.dumps(mmc, indent=4))
    for j in jars:
        z.write(j, f"minecraft/{j.name}")
with zipfile.ZipFile(raiz / "dist/engrenagem-atualizador.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for j in jars:
        z.write(j, j.name)
    z.writestr("LEIA.txt", leia.replace("\n", "\r\n"))
print("dist/Engrenagem.zip", "dist/engrenagem-atualizador.zip")
