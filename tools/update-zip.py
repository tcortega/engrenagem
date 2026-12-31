#!/usr/bin/env python3
"""Zip so com o que mudou no servidor: update-zip.py <zip antigo> <zip novo> <saida>"""
import sys, zipfile
old, new, out = sys.argv[1:4]
with zipfile.ZipFile(old) as a, zipfile.ZipFile(new) as b, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as o:
    crc = {i.filename: i.CRC for i in a.infolist()}
    names = {i.filename for i in b.infolist()}
    for i in b.infolist():
        if not i.is_dir() and i.filename != "server.properties" and crc.get(i.filename) != i.CRC:
            o.writestr(i.filename, b.read(i))
            print("troca" if i.filename in crc else "novo ", i.filename)
    for n in sorted(set(crc) - names):
        print("SUMIU", n)
