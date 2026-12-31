#!/usr/bin/env python3
"""AE2: a drusa de certus infalivel tambem sai inteira com Toque Suave. Rode depois do maps.py.

O AE2 ja faz isso nas outras tres. A tabela daqui e a da imperfeita, um nivel acima.
uso: python3 -I tools/certus.py <pasta de mods>
"""
import json, pathlib, sys, zipfile

DIR = "data/ae2/loot_tables/blocks/"
OUT = pathlib.Path(__file__).resolve().parent.parent / "config/paxi/datapacks/ajustes"
SOBE = {"ae2:flawed_budding_quartz": "ae2:flawless_budding_quartz", "ae2:chipped_budding_quartz": "ae2:flawed_budding_quartz"}

jar, = pathlib.Path(sys.argv[1]).glob("appliedenergistics2-*.jar")
with zipfile.ZipFile(jar) as z:
    t = json.loads(z.read(DIR + "flawed_budding_quartz.json"))
com, sem = t["pools"][0]["entries"][0]["children"]
assert "silk_touch" in json.dumps(com["conditions"]) and [com["name"], sem["name"]] == list(SOBE), "o AE2 mudou a tabela da drusa"
for e in com, sem:
    e["name"] = SOBE[e["name"]]
dest = OUT / DIR / "flawless_budding_quartz.json"
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(t, indent=1) + "\n")
print("drusa infalivel sai inteira com Toque Suave")
