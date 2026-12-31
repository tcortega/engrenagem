#!/usr/bin/env python3
"""Lista com o hash de tudo que vai para o servidor: manifesto.py <zip do servidor> <saida.json>"""
import hashlib, json, sys, zipfile
from pathlib import Path

with zipfile.ZipFile(sys.argv[1]) as z:
    tudo = {i.filename: hashlib.sha256(z.read(i)).hexdigest() for i in z.infolist() if not i.is_dir() and i.filename != "server.properties"}
Path(sys.argv[2]).write_text(json.dumps(tudo, indent=0, sort_keys=True))
print(len(tudo), "arquivos no servidor")
