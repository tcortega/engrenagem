#!/usr/bin/env python3
"""Refaz mods/Tierify-*.jar a partir do original, conferindo o hash.

O Tierify renomeia o item antes do Zenith e esconde o nome e a cor de raridade do Zenith.
Ele pula itens com a tag "display"; aqui a checagem passa a ser a tag "affix_data", do Zenith.
"""
import hashlib, io, struct, urllib.request, zipfile
from pathlib import Path

NAME = "Tierify-FABRIC-1.20.1-1.2.0.jar"
URL = f"https://cdn.modrinth.com/data/k4TNt1mM/versions/7ear4nmy/{NAME}"
SHA512 = "3151a273561fa761154f7d44de8915acafde7c8a5f6bae6c27af0920422e4ae81989afca1dda668483872624df29d3ae69a808ed82951f47b75bea50be6f0f70"
CLASS = "elocindev/tierify/mixin/client/ItemStackClientMixin.class"
utf8 = lambda s: b"\x01" + struct.pack(">H", len(s)) + s

req = urllib.request.Request(URL, headers={"User-Agent": "packwiz-sync"})
data = urllib.request.urlopen(req, timeout=60).read()
if hashlib.sha512(data).hexdigest() != SHA512:
    raise SystemExit("hash errado")
out = Path(__file__).resolve().parent.parent / "mods" / NAME
with zipfile.ZipFile(io.BytesIO(data)) as a, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as o:
    for i in a.infolist():
        b = a.read(i)
        if i.filename == CLASS:
            if b.count(utf8(b"display")) != 1:
                raise SystemExit("classe diferente do esperado")
            b = b.replace(utf8(b"display"), utf8(b"affix_data"))
        o.writestr(i, b)
print(out.name, "refeito")
