#!/usr/bin/env python3
"""Zip de atualizacao do jogo: client-zip.py <zip do jogo anterior> <mrpack anterior> <mrpack novo> <saida>

Junta o zip anterior com tudo o que mudou, entao serve para quem esta em qualquer versao que o anterior ja atendia.
"""
import hashlib, json, sys, urllib.request, zipfile
prev, old, new, out = sys.argv[1:5]

def ler(p):
    z = zipfile.ZipFile(p)
    ov = {n[10:]: z.read(n) for n in z.namelist() if n.startswith("overrides/") and not n.endswith("/")}
    return ov, {f["path"]: f for f in json.loads(z.read("modrinth.index.json"))["files"]}

(oa, ia), (ob, ib) = ler(old), ler(new)
with zipfile.ZipFile(prev) as z:
    files = {i.filename: z.read(i) for i in z.infolist() if not i.is_dir()}
files |= {k: v for k, v in ob.items() if oa.get(k) != v}
for k, f in ib.items():
    if k in ia and ia[k]["hashes"] == f["hashes"]:
        continue
    req = urllib.request.Request(f["downloads"][0], headers={"User-Agent": "packwiz-sync"})
    d = urllib.request.urlopen(req, timeout=120).read()
    if hashlib.sha512(d).hexdigest() != f["hashes"]["sha512"]:
        raise SystemExit(f"hash errado: {k}")
    files[k] = d
    print("novo ", k)
for k in sorted((set(ia) | set(oa)) - set(ib) - set(ob)):
    print("SUMIU", k)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as o:
    for k in sorted(files):
        o.writestr(k, files[k])
