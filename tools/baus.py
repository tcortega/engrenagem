#!/usr/bin/env python3
"""Da nome em portugues aos baus dos mods no EMI Loot: baus.py <jars do servidor>...

Sem isso o EMI mostra "Desconhecido". Rode a mao quando entrar ou sair mod de estrutura, depois de tools/build.sh.
O nome das estruturas do When Dungeons Arise vem de tools/quests/colecoes.toml. As outras chaves do arquivo ficam como estao.
Tambem da nome as estruturas na Bussola do Explorador, a partir de tools/estruturas.txt.
"""
import io, json, re, sys, zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LANG = RAIZ / "config/paxi/resourcepacks/ajustes/assets/emi_loot/lang/pt_br.json"
ESTRUTURAS = LANG.parents[2] / "explorerscompass/lang/pt_br.json"
WDA = dict(re.findall(r"adv:dungeons_arise:find_(\w+)\|([^|\"]+)\|", (RAIZ / "tools/quests/colecoes.toml").read_text()))
# comeco do caminho -> nome, o mais comprido ganha
LUGARES = {
    "artifacts:campsite": "Acampamento", "betterdungeons:skeleton": "Masmorra de esqueletos", "betterdungeons:small_nether": "Masmorra do Nether",
    "betterdungeons:small": "Masmorra pequena", "betterdungeons:spider": "Caverna de aranhas", "betterdungeons:zombie": "Masmorra de zumbis",
    "betterend:end_village": "Vila do End", "betterend:": "Construção do End", "betterfortresses:": "Fortaleza do Nether", "betternether:city": "Cidade do Nether",
    "betternether:": "Construção do Nether", "betteroceanmonuments:": "Monumento do oceano", "betterwitchhuts:": "Cabana de bruxa",
    "bosses_of_mass_destruction:gauntlet": "Arena da Manopla", "bosses_of_mass_destruction:lich": "Torre do Lich", "bosses_of_mass_destruction:obsidilith": "Obsidilito",
    "dungeons_arise:mines": "Minas",
    "dungeons_arise:small_prairie_house": "Casa da pradaria",
    "dungeons_arise:small_blimp": "Dirigível pequeno",
    "dungeons_arise:mushroom_village": "Vila dos cogumelos",
    "dungeons_arise:mushroom_house": "Casa de cogumelo",
    "dungeons_arise:monastery": "Monastério",
    "dungeons_arise:merchant_campsite": "Acampamento do mercador",
    "dungeons_arise:lighthouse": "Farol",
    "dungeons_arise:jungle_tree_house": "Casa na árvore",
    "dungeons_arise:illager_windmill": "Moinho dos illagers",
    "dungeons_arise:illager_galley": "Galé dos illagers",
    "dungeons_arise:illager_corsair": "Corsário dos illagers",
    "dungeons_arise:illager_campsite": "Acampamento dos illagers",
    "dungeons_arise:greenwood_pub": "Taverna da floresta",
    "dungeons_arise:giant_mushroom": "Cogumelo gigante",
    "dungeons_arise:fishing_hut": "Cabana de pesca",
    "dungeons_arise:bathhouse": "Casa de banho", "friendsandfoes:abandoned": "Mina abandonada", "friendsandfoes:citadel": "Cidadela", "friendsandfoes:iceologer": "Cabana do Iceologer",
    "friendsandfoes:illusioner": "Cabana do Illusioner", "lootr:": "Navio do End", "mes:astral": "Refúgio Astral", "mes:manuscript": "Santuário do Manuscrito",
    "mes:mega_ship": "Meganavio", "mes:starlight": "Viajante Estelar", "mes:": "Construção do End", "mns:dragon": "Arena do dragão", "mns:mega": "Megafortaleza",
    "mns:large_arena": "Arena grande", "mns:small_arena": "Arena pequena", "mns:hanging": "Torre suspensa", "mns:warped": "Torre distorcida", "mns:": "Construção do Nether",
    "nova_structures:tavern": "Taverna", "nova_structures:badland": "Posto dos mineiros", "nova_structures:desert": "Ruínas do deserto", "nova_structures:hamlet": "Vilarejo",
    "nova_structures:illager_hideout": "Esconderijo dos illagers", "nova_structures:nether_skeleton": "Torre dos esqueletos", "nova_structures:witch": "Casa da bruxa",
    "nova_structures:jungle": "Ruínas da selva", "nova_structures:piglin": "Posto dos piglins", "nova_structures:stray": "Forte dos esqueletos",
    "nova_structures:conduit": "Ruína do conduíte", "nova_structures:dungeon": "Masmorra das tavernas", "nova_structures:nether_port": "Porto do Nether",
    "nova_structures:pillager_outpost": "Posto de saqueadores", "nova_structures:undead_crypt": "Cripta dos mortos-vivos", "nova_structures:": "Dungeons and Taverns", "terralith:": "Baú subterrâneo", "zenith:tome": "Torre dos livros", "zenith:spawner": "Masmorra de gerador", "zenith:": "Baú valioso",
    "minecraft:village": "Vila", "minecraft:illager_mansion": "Mansão da floresta", "minecraft:nether_fortress": "Fortaleza do Nether"}
PARTES = {"treasure": "tesouro", "tresure": "tesouro", "barrel": "barril", "barrels": "barril", "normal": "comum", "common": "comum", "uncommon": "incomum", "rare": "raro",
          "epic": "épico", "supply": "mantimentos", "supplies": "mantimentos", "library": "biblioteca", "map": "mapa", "forge": "forja", "smithing": "forja", "kitchen": "cozinha",
          "garden": "jardim", "gardens": "jardim", "entrance": "entrada", "top": "topo", "storage": "depósito", "equipment": "equipamento", "food": "comida", "ores": "minério",
          "gems": "gemas", "ingots": "lingotes", "rails": "trilhos", "crops": "colheita", "secret": "sala secreta", "bonus": "bônus", "tent": "barraca", "tents": "barraca",
          "bookshelf": "estante", "hall": "salão", "vault": "cofre", "crate": "caixote", "potion": "poções"}


def nome(tabela):
    ns, _, caminho = tabela.partition(":")
    caminho = caminho.replace("chests/", "", 1)
    if ns == "dungeons_arise" and (p := max((k for k in WDA if caminho.startswith(k)), key=len, default=None)):
        lugar = WDA[p]
    else:
        lugar = LUGARES.get(max((k for k in LUGARES if f"{ns}:{caminho}".startswith(k)), key=len, default=""))
    if not lugar:
        return None
    palavras = re.split(r"[/_]", caminho)
    parte = next((PARTES[w] for w in reversed(palavras) if w in PARTES), None)
    return f"{lugar}: {parte}" if parte else lugar


def jars_dentro(arquivo):
    """O jar e os que vem dentro dele: o Terralith e os do YUNG's trazem estrutura assim."""
    with zipfile.ZipFile(arquivo) as z:
        yield z
        for n in z.namelist():
            if n.startswith("META-INF/jars/") and n.endswith(".jar"):
                yield from jars_dentro(io.BytesIO(z.read(n)))


def estruturas(jars):
    chave = lambda i: "structure." + i.replace(":", ".").replace("/", ".")
    nomes, ns = {"dimension.minecraft.overworld": "Superfície", "dimension.minecraft.the_nether": "Nether", "dimension.minecraft.the_end": "End"}, ""
    for linha in (RAIZ / "tools/estruturas.txt").read_text().splitlines():
        if linha.startswith("["):
            ns = linha.strip("[]")
        elif linha and not linha.startswith("#"):
            ids, _, texto = linha.partition("=")
            nomes |= {chave(f"{ns}:{i}"): texto for i in ids.split(",")}
    nomes |= {chave(f"dungeons_arise:{k}"): v for k, v in WDA.items() if "_or_" not in k and k != "monasteries"}
    ids, prontos = set(), set()
    for jar in jars:
        for z in jars_dentro(jar):
            for n in z.namelist():
                if m := re.fullmatch(r"data/([^/]+)/worldgen/structure(?:_set)?/(.+)\.json", n):
                    ids.add(chave(f"{m[1]}:{m[2]}"))
                elif re.fullmatch(r"assets/[^/]+/lang/pt_br\.json", n):
                    prontos |= {k for k in re.findall(rb'"(structure\.[^"]+)"', z.read(n))}
    ESTRUTURAS.parent.mkdir(parents=True, exist_ok=True)
    ESTRUTURAS.write_text(json.dumps(dict(sorted(nomes.items())), indent=2, ensure_ascii=False) + "\n")
    print(len(nomes), "estruturas com nome, sem nome:", sorted(ids - set(nomes) - {p.decode() for p in prontos}) or "nenhuma",
          "| que nao existem:", sorted(k for k in nomes if k.startswith("structure.") and ".minecraft." not in k and k not in ids) or "nenhuma")


def main(jars):
    estruturas(jars)
    textos = json.loads(LANG.read_text())
    fixas = {k for k in textos if k.startswith("emi_loot.chest.minecraft:")}
    textos = {k: v for k, v in textos.items() if not k.startswith("emi_loot.chest.") or k in fixas or ".unknown" in k}
    sem = []
    for jar in jars:
        for n in zipfile.ZipFile(jar).namelist():
            m = re.fullmatch(r"data/([^/]+)/loot_tables/(.+)\.json", n)
            if not m or m[2].startswith(("blocks", "entities", "gameplay", "inject", "archaeology")) or not ("chest" in m[2] or m[1] == "mes"):
                continue
            chave = f"emi_loot.chest.{m[1]}:{m[2]}"
            if chave not in textos and m[1] != "endrem":
                if t := nome(f"{m[1]}:{m[2]}"):
                    textos[chave] = t
                else:
                    sem.append(f"{m[1]}:{m[2]}")
    LANG.write_text(json.dumps(dict(sorted(textos.items())), indent=2, ensure_ascii=False) + "\n")
    print(sum(k.startswith("emi_loot.chest.") for k in textos), "baus com nome, sem nome:", sem or "nenhum")


if __name__ == "__main__":
    main(sys.argv[1:])
