#!/usr/bin/env python3
"""Garante que uma pasta ou zip so tem o que o pack declara: so-o-pack.py <pasta ou zip>...

Jar: o hash tem que ser de um mod do pack, do atualizador ou do Fabric. Outro arquivo: tem que ser igual ao do repo.
Tambem procura chave privada, pasta pessoal e o valor das variaveis listadas em PROIBIR (separadas por virgula).
"""
import hashlib, io, os, re, sys, tomllib, zipfile
from pathlib import Path

import atualizador

raiz = Path(__file__).resolve().parent.parent
metas = [tomllib.loads(f.read_text())["download"] for f in (raiz / "mods").glob("*.pw.toml")]
JARS = {m["hash"] for m in metas} | {h for _, h in atualizador.JARS.values()}
JARS |= {hashlib.sha256(f.read_bytes()).hexdigest() for f in (raiz / "mods").glob("*.jar")}
JARS |= set(re.findall(r"^FABRIC_SHA=(\w{64})$", (raiz / "tools/build.sh").read_text(), re.M))
FORMATOS = {m["hash-format"] for m in metas} | {"sha256"}
GERADOS = {"modrinth.index.json", "instance.cfg", "mmc-pack.json", "LEIA.txt"}
PADRAO = re.compile(rb"/(?:Users|home)/\w+/|BEGIN [A-Z ]*PRIVATE KEY")
SEGREDOS = [(n, v.encode()) for n in os.environ.get("PROIBIR", "").split(",")
            for v in {os.environ.get(n, ""), os.environ.get(n, "").rpartition(":")[0]} if len(v) > 5]  # host:porta e so o host
ruins, lidos = [], 0


def olha(nome, dados):
    global lidos
    lidos += 1
    if nome.endswith(".jar"):
        if not any(hashlib.new(f, dados).hexdigest() in JARS for f in FORMATOS):
            ruins.append(f"{nome}: jar que nao e do pack")
        return
    if m := PADRAO.search(dados):
        ruins.append(f"{nome}: {m[0].decode()}")
    ruins.extend(f"{nome}: valor de {n}" for n, v in SEGREDOS if v in dados)
    rel = nome.removeprefix("overrides/")
    if rel.endswith((".zip", ".mrpack")):
        return abre(rel, dados)
    fonte = raiz / ("server/server.properties" if rel == "server.properties" else rel)
    if rel not in GERADOS and not (fonte.is_file() and fonte.read_bytes() == dados):
        ruins.append(f"{nome}: nao e igual a nenhum arquivo do repo")


def abre(alvo, dados):
    with zipfile.ZipFile(io.BytesIO(dados)) as z:
        for i in z.infolist():
            if not i.is_dir():
                olha(i.filename, z.read(i))


for alvo in map(Path, sys.argv[1:]):
    if alvo.is_dir():
        for f in sorted(p for p in alvo.rglob("*") if p.is_file()):
            olha(f.relative_to(alvo).as_posix(), f.read_bytes())
    else:
        abre(alvo.name, alvo.read_bytes())
print(f"{lidos} arquivos conferidos, {len(ruins)} problemas")
if ruins:
    raise SystemExit("\n".join(ruins[:30]))
