#!/usr/bin/env python3
"""Monta a pasta que vai para o GitHub Pages: site.py <saida>

So entra o que esta no index.toml, com o hash conferido, e os dois zips que os jogadores usam uma vez.
Os jars dos mods nao vao: cada jogador baixa da origem.
"""
import hashlib, shutil, sys, tomllib
from pathlib import Path

raiz = Path(__file__).resolve().parent.parent
saida = Path(sys.argv[1])
if saida.exists():
    shutil.rmtree(saida)
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()

pack = tomllib.loads((raiz / "pack.toml").read_text())
if sha(raiz / "index.toml") != pack["index"]["hash"]:
    raise SystemExit("index.toml desatualizado, rode tools/build.sh")
arquivos = tomllib.loads((raiz / "index.toml").read_text())["files"]
if fora := [f["file"] for f in arquivos if not f["file"].startswith(("mods/", "config/"))]:
    raise SystemExit(f"arquivo que nao e do jogo no index.toml, ponha no .packwizignore: {fora}")
for f in arquivos:
    if sha(raiz / f["file"]) != f["hash"]:
        raise SystemExit(f"hash errado: {f['file']}, rode tools/build.sh")
for nome in ["pack.toml", "index.toml"] + [f["file"] for f in arquivos]:
    (saida / nome).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(raiz / nome, saida / nome)
for z in ("Engrenagem.zip", "engrenagem-atualizador.zip"):
    if (raiz / "dist" / z).exists():
        shutil.copyfile(raiz / "dist" / z, saida / z)
print(f"{pack['name']} {pack['version']}: {len(arquivos)} arquivos em {saida}")
