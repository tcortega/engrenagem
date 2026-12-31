#!/usr/bin/env python3
"""Faz de verdade o que o livro.py so completa por comando: matar, entrar em estrutura e dimensao, olhar, cair, morrer.
uso: gatilhos.py mobs|mundo|corpo [pasta do servidor]. Precisa do servidor.sh no ar e do Tester dentro.
`usar:`, `entrega:` e `ok:` sao cliques: prove no cliente, com cliente.sh."""
import json, re, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent), str(AQUI)]
import quests as livro
from rcon import Rcon

J = "Tester"
parte = sys.argv[1]
SERVIDOR = Path(sys.argv[2] if len(sys.argv) > 2 else Path.home() / "modpacks/.test-servidor").expanduser()
r = Rcon()
_, abas, _, _ = livro.carregar()
tarefas = [(q["chave"], *t.split("|")[0].partition(":")[::2], livro.qid(f"{q.get('antigo', q['chave'])}/t{i}"))
           for a in abas.values() for q in a["quest"] for i, t in enumerate(q["tarefas"])]
# conquistas proprias que sao lugares: chave em conquistas.toml -> estruturas
FEITO = {"aquecimento": None, "navio": None}
# mob que completa a quest por conquista, nossa ou do proprio mod
# a Manopla fica de fora: so toma dano no olho, entao comando nao mata
MORTES = {"feito:mutante": "mutantmonsters:mutant_skeleton",
          "adv:bosses_of_mass_destruction:adventure/night_lich_defeat": "bosses_of_mass_destruction:lich",
          "adv:bosses_of_mass_destruction:adventure/void_blossom_defeat": "bosses_of_mass_destruction:void_blossom",
          "adv:bosses_of_mass_destruction:end/obsidilith_defeat": "bosses_of_mass_destruction:obsidilith"}
ruins = []


def confere(lista):
    r("save-all")
    time.sleep(1.2)
    texto = "\n".join(f.read_text() for f in (SERVIDOR / "world/ftbquests").glob("*.snbt"))
    # quest ainda trancada guarda a contagem em task_progress sem concluir
    bloco = re.search(r"\n\ttask_progress: \{(.*?)\n?\t?\}", texto, re.S)
    tem = dict(re.findall(r"([0-9A-F]{16}): (\d+)L", bloco[1])) if bloco else {}
    for chave, alvo, tid in lista:
        n = alvo.partition("*")[2].split("|")[0]
        ok = int(tem.get(tid, 0)) >= int(n or 1)
        print("ok " if ok else "NAO", chave, alvo, "" if ok else tem.get(tid))
        ok or ruins.append(chave)


if J not in r("list"):
    raise SystemExit("o Tester nao esta no servidor")
r(f"ftbquests change_progress {J} reset 1")
r(f"advancement revoke {J} everything")  # conquista ja ganha marcaria sozinha
r(f"gamemode creative {J}")

if parte == "mobs":
    r("difficulty easy"), r("gamerule doMobSpawning false")
    lista = []
    for chave, tipo, resto, tid in tarefas:
        if tipo != "mob" and f"{tipo}:{resto}" not in MORTES:
            continue
        mob, _, n = MORTES.get(f"{tipo}:{resto}", resto).partition("*")
        for _ in range(int(n or 1)):
            r(f'execute at {J} run summon {mob} ~3 ~1 ~ {{Tags:["alvo"],NoAI:1b}}')
        r(f"execute as @e[tag=alvo] run damage @s 100000 minecraft:player_attack by {J}")
        lista.append((chave, resto, tid))
    time.sleep(1)
    confere(lista)

if parte == "corpo":
    r("gamerule doImmediateRespawn true"), r(f"gamemode survival {J}"), r("difficulty peaceful")
    vistos = [t for t in tarefas if t[1] == "ver"]
    for chave, _, resto, tid in vistos:
        r(f"execute at {J} anchored eyes run setblock ^ ^ ^2 {resto}")
        time.sleep(4)
    for _ in range(5):
        r(f"effect give {J} minecraft:resistance 30 255 true")
        r(f"execute at {J} run tp {J} ~ 310 ~")
        time.sleep(7)
    r(f"effect clear {J}")
    for _ in range(25):
        r(f"kill {J}")
        time.sleep(1.1)
    time.sleep(1)
    confere([(c, a, t) for c, tipo, a, t in tarefas if tipo in ("ver", "stat")])

if parte == "mundo":
    prontas = livro.tomllib.loads((livro.FONTE / "conquistas.toml").read_text())
    lugares, dims, biomas = [], [], []
    for chave, tipo, resto, tid in tarefas:
        if tipo == "struct" or tipo == "feito" and resto in FEITO:
            alvo = resto if tipo == "struct" else re.search(r'"structure": "([^"]+)"', str(prontas[resto]))[1]
            lugares.append((chave, alvo, tid))
        elif tipo == "dim":
            dims.append((chave, resto, tid))
        elif tipo == "bioma":
            biomas.append((chave, resto, tid))
    # uma funcao por estrutura, so no mundo de teste, varre a area e poe o jogador em um ponto de dentro dela
    pasta = SERVIDOR / "world/datapacks/gatilhos"
    for s in ("predicates", "functions"):
        (pasta / "data/gatilhos" / s).mkdir(parents=True, exist_ok=True)
    (pasta / "pack.mcmeta").write_text('{"pack": {"pack_format": 15, "description": "teste"}}')
    achados, memoria = [], SERVIDOR / "gatilhos-lugares.json"
    guardado = json.loads(memoria.read_text()) if memoria.exists() else {}
    for n, (chave, alvo, tid) in enumerate(lugares):
        # procurar demora e trava o servidor, entao o lugar achado fica guardado: a semente do teste e fixa
        for dim in ("overworld", "the_nether", "the_end"):
            if alvo in guardado:
                dim, texto = guardado[alvo]
            else:
                texto = r(f"execute in minecraft:{dim} positioned 1200 60 1200 run locate structure {alvo}")
            m = re.search(r"nearest (\S+)(?: \((\S+)\))? is at \[(-?\d+), \S+, (-?\d+)\]", texto)
            if m:
                guardado[alvo] = [dim, texto]
                break
        else:
            print("NAO", chave, "nao existe perto", alvo)
            ruins.append(chave)
            continue
        x, z = int(m[3]), int(m[4])
        (pasta / f"data/gatilhos/predicates/p{n}.json").write_text(json.dumps({"condition": "minecraft:location_check", "predicate": {"structure": m[2] or m[1]}}))
        (pasta / f"data/gatilhos/functions/f{n}.mcfunction").write_text("\n".join(
            f"execute unless entity @s[tag=dentro] positioned {x + dx} {y} {z + dz} if predicate gatilhos:p{n} run tp @s ~ ~ ~\n"
            f"execute unless entity @s[tag=dentro] at @s if predicate gatilhos:p{n} run tag @s add dentro"
            for y in range(-56, 250, 5) for dx in range(-24, 41, 8) for dz in range(-24, 41, 8)))
        achados.append((n, chave, alvo, tid, dim, x, z))
    memoria.write_text(json.dumps(guardado))
    r('datapack enable "file/gatilhos"'), r("reload")
    r(f"gamemode spectator {J}")
    time.sleep(4)
    for n, chave, alvo, tid, dim, x, z in achados:
        r(f"tag {J} remove dentro")
        r(f"execute in minecraft:{dim} run tp {J} {x} 120 {z}")
        for _ in range(8):
            time.sleep(1)
            r(f"execute as {J} at {J} run function gatilhos:f{n}")
            if "passed" in r(f"execute if entity @a[name={J},tag=dentro]"):
                break
        else:
            print("sem ponto dentro de", chave, alvo, dim, x, z)
        # o livro nao conta nada em modo espectador
        r(f"effect give {J} minecraft:slow_falling 5 0 true"), r(f"gamemode creative {J}")
        r(f"execute as {J} at {J} run tp @s ~ ~ ~")
        time.sleep(1.6)
        r(f"gamemode spectator {J}")
    # a dimensao so conta na hora de entrar, e nao em modo espectador
    r(f"gamemode creative {J}")
    for _, alvo, _ in dims:
        for d in ("minecraft:overworld", alvo):
            r(f"execute in {d} run tp {J} 0 200 0")
            time.sleep(2)
    r(f"gamemode spectator {J}")
    for chave, alvo, tid in biomas:
        for dim in ("the_nether", "overworld", "the_end"):
            m = re.search(r"at \[(-?\d+), (-?\d+), (-?\d+)\]", r(f"execute in minecraft:{dim} positioned 1200 60 1200 run locate biome {alvo}"))
            if m:
                r(f"execute in minecraft:{dim} run tp {J} {m[1]} {m[2]} {m[3]}"), r(f"gamemode creative {J}")
                time.sleep(4)
                r(f"gamemode spectator {J}")
                break
    confere([(c, a, t) for _, c, a, t, *_ in achados] + dims + biomas)
    r(f"tag {J} remove dentro"), r('datapack disable "file/gatilhos"'), r(f"execute in minecraft:overworld run tp {J} 0 200 0")

if ruins:
    raise SystemExit("falharam: " + ", ".join(ruins))
