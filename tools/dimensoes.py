#!/usr/bin/env python3
"""Ajusta os mods do Nether e do End pelo datapack ajustes. Rode depois do maps.py.

- Moog's: menos netherite e nenhuma maca dourada encantada, menos na arena do dragao, que e rara.
- Fortalezas do YUNG's e do Moog's: o Olho do Nether. O End Remastered so coloca em `minecraft:chests/nether_bridge`,
  e a fortaleza do YUNG's, que substitui a comum, quase nao usa esse bau.
- BetterNether: menos cipo pendurado. Era ele que derrubava o FPS no pantano e na selva. Os dois biomas de cabeca para baixo,
  ainda piores, estao desligados em `config/bclib/biomes.json`.
- End: o navio gigante do Moog's troca lingote de netherite por fragmento, e o bau da vila do BetterEnd da uma barra
  de aeternium por vez, porque cada barra custa um lingote de netherite.
uso: python3 -I tools/dimensoes.py <pasta de mods>
"""
import json, pathlib, sys, zipfile

OUT = pathlib.Path(__file__).resolve().parent.parent / "config/paxi/datapacks/ajustes/data"
RARA = "dragon_arena/epic"
END = {"mes:mega_ship_treasure": 0, "betterend:chests/end_village_bonus_loot": 0}
TROCA = {"minecraft:netherite_ingot": "minecraft:netherite_scrap", "minecraft:enchanted_golden_apple": "minecraft:golden_apple"}
OLHO = {"betterfortresses:chests/keep": .15, "betterfortresses:chests/worship": .25, "mns:chests/mega_fortress/intact_treasure": .1}

# raridade do canteiro de cipo; o padrao do mod e 2, e 3 no golden_vine_sparse
CIPO = {"patch_black_vine": 5, "patch_blooming_vine": 5, "patch_golden_vine": 4,
        "patch_eye_vine": 6, "patch_golden_vine_sparse": 6}


def entradas(o):
    if isinstance(o, dict):
        if str(o.get("type", "")).endswith("item") and "name" in o:
            yield o
        for v in o.values():
            yield from entradas(v)
    elif isinstance(o, list):
        for v in o:
            yield from entradas(v)


mexidas, olhos, cipos = 0, set(), set()
for jar in sorted(pathlib.Path(sys.argv[1]).glob("*.jar")):
    with zipfile.ZipFile(jar) as z:
        for nome in z.namelist():
            p = nome.split("/")
            if nome.startswith("data/betternether/worldgen/placed_feature/") and p[-1][:-5] in CIPO:
                t = json.loads(z.read(nome))
                filtro, = [f for f in t["placement"] if f["type"] == "minecraft:rarity_filter"]
                filtro["chance"] = CIPO[p[-1][:-5]]
                dest = OUT / "/".join(p[1:])
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(json.dumps(t, indent=1) + "\n")
                cipos.add(p[-1][:-5])
                continue
            if len(p) < 4 or p[0] != "data" or p[1] not in ("mns", "betterfortresses", "mes", "betterend") or p[2] != "loot_tables" or not nome.endswith(".json"):
                continue
            tabela = "/".join(p[3:])[:-5]
            dest = (OUT / "/".join(p[1:])).resolve()
            assert dest.is_relative_to(OUT)
            antes = dest.read_text() if dest.exists() else z.read(nome).decode()
            t = json.loads(antes)
            mudou = False
            if p[1] == "mns" and RARA not in tabela:
                for e in entradas(t.get("pools", [])):
                    if e["name"] in TROCA:
                        e["name"] = TROCA[e["name"]]
                        mudou = True
                    if "mega_fortress" in tabela and e["name"] == "minecraft:ancient_debris" and "functions" in e:
                        e["functions"] = [f for f in e["functions"] if not f["function"].endswith("set_count")]
                        mudou = True
            chave = f"{p[1]}:{tabela}"
            if chave in END:
                for e in entradas(t["pools"]):
                    if e["name"] == "minecraft:netherite_ingot":
                        e["name"] = "minecraft:netherite_scrap"
                        END[chave] += 1
                    if e["name"] == "betterend:aeternium_ingot":
                        e["functions"] = [f for f in e["functions"] if not f["function"].endswith("set_count")]
                        END[chave] += 1
                mudou = True
            if chave in OLHO:
                t["pools"].append({"rolls": 1, "bonus_rolls": 0, "conditions": [{"condition": "minecraft:random_chance", "chance": OLHO[chave]}],
                                   "entries": [{"type": "minecraft:item", "name": "endrem:nether_eye"}]})
                olhos.add(chave)
                mudou = True
            if mudou:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(json.dumps(t, indent=1) + "\n")
                mexidas += 1
if olhos != set(OLHO):
    raise SystemExit(f"bau do Olho do Nether sumiu do mod: {set(OLHO) - olhos}")
if not all(END.values()):
    raise SystemExit(f"loot do End mudou no mod: {END}")
if cipos != set(CIPO):
    raise SystemExit(f"cipo sumiu do mod: {set(CIPO) - cipos}")
print(len(cipos), "cipos raleados,", mexidas, "loot tables do Nether e do End ajustadas")
