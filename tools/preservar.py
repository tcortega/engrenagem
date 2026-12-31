#!/usr/bin/env python3
"""Marca no index.toml os arquivos que o jogador muda no jogo: o atualizador so instala se nao existirem.

Roda antes do `packwiz refresh`, que mantem a marca e refaz os hashes.
"""
import re
from pathlib import Path

PRESERVAR = ["config/inventoryprofilesnext/inventoryprofiles.json", "config/bclib/client.json"]
index = Path(__file__).resolve().parent.parent / "index.toml"
texto = index.read_text()
for f in PRESERVAR:
    bloco = re.search(rf'\[\[files\]\]\nfile = "{re.escape(f)}"\nhash = "\w+"\n(?:\w+ = .*\n)*', texto)
    if not bloco:
        raise SystemExit(f"nao esta no index.toml: {f}")
    if "preserve = true" not in bloco[0]:
        texto = texto.replace(bloco[0], bloco[0] + "preserve = true\n")
index.write_text(texto)
