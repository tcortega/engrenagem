#!/usr/bin/env python3
"""Reescreve os bonus do Tierify: python3 -I tools/tiers.py <pasta com os jars>

O original da penalidade em quase tudo que sai comum ou incomum (~77% dos crafts).
Aqui nada piora o item, e o teto e mais baixo porque soma com os afixos do Zenith.
Peso (chance) e cor de cada qualidade continuam os do mod.
"""
import json, pathlib, sys, zipfile

OUT = pathlib.Path(__file__).resolve().parent.parent / "config/paxi/datapacks/ajustes/data/tiered/item_attributes"
TIERS = ["common", "uncommon", "rare", "epic", "legendary", "mythic"]
MUL, ADD = "MULTIPLY_BASE", "ADDITION"
REACH = "reach-entity-attributes:reach"
DURABLE = ("tiered:generic.durable", MUL, [.05, .10, .15, .20, .30, .50])
SPEED = ("generic.movement_speed", MUL, [0, .01, .015, .02, .03, .04])

# grupo -> variantes; cada variante e uma lista de (atributo, operacao, valor por qualidade)
DAMAGE = ("generic.attack_damage", MUL, [0, .03, .06, .10, .15, .20])
LUCK = ("generic.luck", ADD, [0, .5, 1, 1.5, 2, 3])
CRIT = ("zenith_attributes:crit_chance", ADD, [0, .01, .02, .04, .06, .08])
DIG = ("tiered:generic.dig_speed", MUL, [0, .05, .10, .15, .20, .30])
ARMOR = ("generic.armor", ADD, [0, .5, 1, 1.5, 2, 2.5])
TOUGH = ("generic.armor_toughness", ADD, [0, 0, .5, .5, 1, 1.5])
HEALTH = ("generic.max_health", ADD, [0, 0, 1, 2, 3, 4])
RANGED = ("tiered:generic.range_attack_damage", MUL, [0, .03, .06, .10, .15, .20])
GROUPS = {
    "melee_weapons": [[DAMAGE, LUCK], [DAMAGE, CRIT], [LUCK, CRIT, DURABLE], [DAMAGE, DURABLE]],
    "all_tools": [[DIG, DURABLE], [DIG, SPEED], [DIG, (REACH, ADD, [0, 0, .5, 1, 1, 1.5])], [DURABLE, SPEED]],
    "all_armor": [[ARMOR, TOUGH], [ARMOR, SPEED], [ARMOR, DURABLE], [TOUGH, DURABLE]],
    "ranged_weapons": [[RANGED, DURABLE], [RANGED, SPEED], [RANGED, CRIT], [DURABLE, SPEED]],
    "shields": [[ARMOR, DURABLE], [HEALTH, DURABLE], [SPEED, DURABLE], [ARMOR, HEALTH]],
    "elytra": [[HEALTH, DURABLE], [SPEED, DURABLE]],
    "fishing_rod": [[LUCK, DURABLE], [LUCK]],
}

jar = next(pathlib.Path(sys.argv[1]).glob("Tierify-*.jar"))
n = 0
with zipfile.ZipFile(jar) as z:
    for name in z.namelist():
        p = pathlib.PurePosixPath(name)
        if "item_attributes" not in p.parts or p.suffix != ".json" or p.parent.name not in GROUPS:
            continue
        d = json.loads(z.read(name))
        tier, variant = p.stem.split("_")[0], int(p.stem.rsplit("_", 1)[1]) - 1
        slots = d["attributes"][0]["optional_equipment_slots"]
        stats = [(a, op, v[TIERS.index(tier)]) for a, op, v in GROUPS[p.parent.name][variant]]
        stats = [s for s in stats if s[2]] or [(DURABLE[0], DURABLE[1], DURABLE[2][TIERS.index(tier)])]
        d["attributes"] = [{"type": a, "modifier": {"name": d["id"], "operation": op, "amount": v},
                            "optional_equipment_slots": slots} for a, op, v in stats]
        f = OUT / p.parent.name / p.name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(d, indent=2) + "\n")
        n += 1
assert n == sum(len(v) for v in GROUPS.values()) * len(TIERS), n
print(n, "qualidades do Tierify ajustadas")
