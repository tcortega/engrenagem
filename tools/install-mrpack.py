#!/usr/bin/env python3
"""Instala um .mrpack em uma pasta de jogo vazia, conferindo os hashes.

uso: install-mrpack.py <arquivo.mrpack> <pasta do jogo> [client|server]
"""
import concurrent.futures as cf, hashlib, json, pathlib, sys, urllib.request, zipfile

pack, dest = sys.argv[1], pathlib.Path(sys.argv[2]).resolve()
side = sys.argv[3] if len(sys.argv) > 3 else "client"
if (dest / "mods").exists():
    sys.exit(f"{dest}/mods ja existe; use uma pasta vazia")


def inside(path):
    p = (dest / path).resolve()
    if not p.is_relative_to(dest):
        sys.exit(f"caminho fora da pasta: {path}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def fetch(f):
    req = urllib.request.Request(f["downloads"][0], headers={"User-Agent": "mrpack-install"})
    data = urllib.request.urlopen(req, timeout=60).read()
    if hashlib.sha512(data).hexdigest() != f["hashes"]["sha512"]:
        raise SystemExit(f"hash errado: {f['path']}")
    inside(f["path"]).write_bytes(data)


with zipfile.ZipFile(pack) as z:
    index = json.loads(z.read("modrinth.index.json"))
    files = [f for f in index["files"] if f.get("env", {}).get(side) != "unsupported"]
    with cf.ThreadPoolExecutor(8) as ex:
        list(ex.map(fetch, files))
    for root in ("overrides/", f"{side}-overrides/"):
        for n in z.namelist():
            if n.startswith(root) and not n.endswith("/"):
                inside(n[len(root):]).write_bytes(z.read(n))
print(index["name"], index["versionId"], index["dependencies"], len(list((dest / "mods").glob("*.jar"))), "mods")
