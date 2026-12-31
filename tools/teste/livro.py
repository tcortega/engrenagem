#!/usr/bin/env python3
"""Prova no servidor de teste que cada quest do livro conclui. Precisa do servidor.sh no ar e do Tester dentro (cliente.sh).
uso: livro.py [pasta do servidor]
1. Zera o progresso, entrega de verdade os itens e as conquistas de cada tarefa e confere se ela marcou.
2. O que so se prova jogando (matar, entrar em estrutura, clicar, entregar) e completado por comando e listado.
3. No fim, toda quest tem que estar concluida."""
import re, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent), str(AQUI)]
import quests as livro
from rcon import Rcon

JOGADOR = "Tester"
SERVIDOR = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "modpacks/.test-servidor").expanduser()
# conquistas proprias que dependem de item com dado: o que dar para disparar
ITEM_FEITO = {"veio": 'minecraft:enchanted_book{StoredEnchantments:[{id:"veinmining:vein_mining",lvl:1s}]}',
              "raridade": 'minecraft:golden_sword{affix_data:{rarity:"zenith:rare",affixes:{}}}'}

r = Rcon()
_, abas, _, _ = livro.carregar()
quests = {q["chave"]: q for a in abas.values() for q in a["quest"]}
base = lambda q: q.get("antigo", q["chave"])
progresso = lambda: "\n".join(f.read_text() for f in (SERVIDOR / "world/ftbquests").glob("*.snbt"))


def concluidas():
    r("save-all")
    time.sleep(2)
    bloco = re.search(r"\n\tcompleted: \{(.*?)\n?\t?\}", progresso(), re.S)[1]
    return set(re.findall(r"([0-9A-F]{16}):", bloco))


def partida(t):
    corpo, *extra = t.split("|")
    tipo, _, resto = corpo.partition(":")
    return tipo, resto, extra


r(f"gamemode survival {JOGADOR}"), r("difficulty peaceful"), r(f"ftbquests change_progress {JOGADOR} reset 1")
r(f"advancement revoke {JOGADOR} everything"), r(f"clear {JOGADOR}")

itens, manuais, esperadas = [], [], {}
for k, q in quests.items():
    for i, t in enumerate(q["tarefas"]):
        tipo, resto, extra = partida(t)
        tid = livro.qid(f"{base(q)}/t{i}")
        if tipo == "adv":
            resp = r(f"advancement grant {JOGADOR} only {resto}")
            if "Granted" not in resp and "already" not in resp and "Couldn't" not in resp:
                print("conquista recusada", k, resp)
        elif tipo == "feito" and resto in ITEM_FEITO:
            itens.append((ITEM_FEITO[resto], 1))
        elif tipo == "tem":
            n = resto.partition("*")[2].split(",")[0] or 1
            itens.append((extra[1] if resto[0] == "#" else resto.split(",")[0].partition("*")[0], int(n)))
        elif tipo not in livro.ESPECIAIS:
            nome, _, n = resto.partition("*")
            itens.append((f"{tipo}:{nome}", int(n or 1)))
        else:
            manuais.append((k, t, tid))
            continue
        esperadas[tid] = f"{k}: {t}"

# em lotes que cabem no inventario; a quest olha o inventario a cada segundo
for i in range(0, len(itens), 12):
    for nome, n in itens[i:i + 12]:
        resp = r(f"give {JOGADOR} {nome} {n}")
        if "Gave" not in resp:
            print("item recusado", nome, resp)
    time.sleep(1.3)
    r(f"clear {JOGADOR}")

for _, _, tid in manuais:
    r(f"ftbquests change_progress {JOGADOR} complete {tid}")
time.sleep(1)
# o que veio antes da hora fica guardado e conclui quando a quest anterior fecha, por isso se olha so no fim
feitas = concluidas()
falhas = [v for t, v in esperadas.items() if t not in feitas]
print(f"{len(esperadas) - len(falhas)} de {len(esperadas)} tarefas marcaram sozinhas")
abertas = [k for k, q in quests.items() if livro.qid(base(q)) not in feitas]
print(f"{len(quests) - len(abertas)} de {len(quests)} quests concluidas")
print(f"por comando, para provar jogando ({len(manuais)}):", ", ".join(k for k, t, _ in manuais if not t.startswith(("ok:", "entrega:", "mob:"))))
if falhas or abertas:
    raise SystemExit("\n".join(["nao marcaram:", *falhas, "nao concluiram:", *abertas]))
