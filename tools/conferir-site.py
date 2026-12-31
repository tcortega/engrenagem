#!/usr/bin/env python3
"""Baixa o pack inteiro do link publicado e compara com o repo: conferir-site.py <link do pack.toml>"""
import hashlib, sys, time, tomllib, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

raiz = Path(__file__).resolve().parent.parent
base = sys.argv[1].removesuffix("pack.toml")
if base == sys.argv[1]:
    raise SystemExit("o link precisa terminar em /pack.toml")


def baixa(nome):
    req = urllib.request.Request(base + urllib.parse.quote(nome), headers={"User-Agent": "packwiz-installer"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def certo(nome):
    try:
        return baixa(nome) == (raiz / nome).read_bytes()
    except (urllib.error.URLError, OSError):
        return False


for _ in range(20):  # a publicacao leva alguns segundos para chegar em todo lugar
    if certo("pack.toml"):
        break
    time.sleep(3)
nomes = ["pack.toml", "index.toml"] + [f["file"] for f in tomllib.loads((raiz / "index.toml").read_text())["files"]]
ruins = nomes
for espera in (0, 15, 30, 60):  # o cache do site pode demorar a trocar tudo
    time.sleep(espera)
    with ThreadPoolExecutor(12) as ex:
        ruins = [n for n, c in zip(ruins, ex.map(certo, ruins)) if not c]
    if not ruins:
        break
print(f"{len(nomes) - len(ruins)} de {len(nomes)} arquivos certos no ar")
if ruins:
    raise SystemExit("errados: " + ", ".join(ruins[:10]))
