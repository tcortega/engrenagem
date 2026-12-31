#!/usr/bin/env python3
"""Limita a busca dos mapas de tesouro que vem em baus.

Sem isso, abrir um bau pode travar o servidor por mais de 60s procurando uma
estrutura rara. Gera copias das loot tables no datapack ajustes, com raio menor.
uso: python3 -I tools/maps.py <pasta de mods>
"""
import json, pathlib, shutil, sys, zipfile

RADIUS = 5  # em regioes da estrutura; o padrao do jogo e 50
OUT = pathlib.Path(__file__).resolve().parent.parent / "config/paxi/datapacks/ajustes/data"


def limit(o):
    n = 0
    if isinstance(o, dict):
        if str(o.get("function", "")).endswith("exploration_map"):
            o["search_radius"] = min(o.get("search_radius", 50), RADIUS)
            n = 1
        n += sum(limit(v) for v in o.values())
    elif isinstance(o, list):
        n = sum(limit(v) for v in o)
    return n


for d in OUT.glob("*/loot_tables"):
    shutil.rmtree(d)
total = 0
for jar in sorted(pathlib.Path(sys.argv[1]).glob("*.jar")):
    with zipfile.ZipFile(jar) as z:
        for name in z.namelist():
            p = name.split("/")
            if len(p) < 4 or p[0] != "data" or p[2] != "loot_tables" or not name.endswith(".json"):
                continue
            raw = z.read(name)
            if b"exploration_map" not in raw:
                continue
            table = json.loads(raw)
            if limit(table):
                dest = (OUT / "/".join(p[1:])).resolve()
                assert dest.is_relative_to(OUT)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(json.dumps(table, indent=1) + "\n")
                total += 1
print(total, "loot tables com mapa limitado")
