#!/usr/bin/env python3
"""Divide um zip em partes independentes, para painel com limite de envio: split-zip.py <zip> [MB por parte]"""
import sys, zipfile
src, lim = sys.argv[1], int(sys.argv[2]) * 1_000_000 if len(sys.argv) > 2 else 90_000_000
with zipfile.ZipFile(src) as z:
    partes = []
    for i in sorted((i for i in z.infolist() if not i.is_dir()), key=lambda i: -i.compress_size):
        p = next((p for p in partes if p[0] + i.compress_size <= lim), None)
        if p is None:
            partes.append(p := [0, []])
        p[0] += i.compress_size + 300
        p[1].append(i)
    for n, (tam, itens) in enumerate(partes, 1):
        nome = src.removesuffix(".zip") + f"-parte{n}.zip"
        with zipfile.ZipFile(nome, "w", zipfile.ZIP_DEFLATED) as o:
            for i in itens:
                o.writestr(i.filename, z.read(i))
        print(nome, f"{tam / 1e6:.0f} MB", len(itens), "arquivos")
