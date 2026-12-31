#!/usr/bin/env python3
"""Baixa os jars do pack para uma pasta, conferindo o hash. Uso: sync-mods.py <destino> [server|client]"""
import hashlib, shutil, sys, tomllib, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

root = Path(__file__).resolve().parent.parent
dest, side = Path(sys.argv[1]), (sys.argv[2] if len(sys.argv) > 2 else "client")
dest.mkdir(parents=True, exist_ok=True)

def fetch(meta):
    m = tomllib.loads(meta.read_text())
    if m["side"] not in ("both", side):
        return None
    d, out = m["download"], dest / m["filename"]
    ok = lambda b: hashlib.new(d["hash-format"], b).hexdigest() == d["hash"]
    if not (out.exists() and ok(out.read_bytes())):
        req = urllib.request.Request(d["url"], headers={"User-Agent": "packwiz-sync"})
        data = urllib.request.urlopen(req, timeout=60).read()
        if not ok(data):
            raise SystemExit(f"hash errado: {m['filename']}")
        out.write_bytes(data)
    return m["filename"]

with ThreadPoolExecutor(8) as pool:
    names = {n for n in pool.map(fetch, sorted((root / "mods").glob("*.pw.toml"))) if n}
for jar in (root / "mods").glob("*.jar"):  # jars alterados, guardados no repo
    shutil.copyfile(jar, dest / jar.name)
    names.add(jar.name)
for jar in dest.glob("*.jar"):
    if jar.name not in names:
        jar.unlink()
print(f"{len(names)} mods ({side}) em {dest}")
