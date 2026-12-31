#!/usr/bin/env python3
"""Gera o livro de quests a partir de tools/quests/*.toml. O formato esta em docs/quests.md.

quests.py                          gera config/ftbquests/quests e as conquistas invisiveis
quests.py --conferir <jars...>     confere itens, mobs, conquistas, nomes e teclas nos jars (mods e minecraft)
quests.py --lista premios|textos   imprime tudo de uma vez, para revisar
"""
import hashlib, io, json, re, shutil, sys, tomllib, zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "tools/quests"
OUT = RAIZ / "config/ftbquests/quests"
PACK = RAIZ / "config/paxi/datapacks/ajustes/data/ajustes/advancements/quests"
TITULOS = RAIZ / "config/paxi/resourcepacks/ajustes/assets/engrenagem/textures/quests"
s = lambda v: json.dumps(v, ensure_ascii=False)
num = lambda k: int(hashlib.sha256(k.encode()).hexdigest()[:16], 16) & 0x7FFFFFFFFFFFFFFF
qid = lambda k: f"{num(k):016X}"

# aparencia por tipo de quest: forma e tamanho
TIPOS = {"normal": ("", 1), "inicio": ("gear", 1.6), "marco": ("hexagon", 1.8), "dica": ("diamond", .9), "opcional": ("rsquare", .9),
         "secreta": ("pentagon", 1), "contrato": ("octagon", 1.2), "projeto": ("gear", 1.5), "peca": ("rsquare", .8)}
FALHAS = []


def erro(onde, msg):
    FALHAS.append(f"{onde}: {msg}")


# ---------- leitura ----------

def carregar():
    ler = lambda f: tomllib.loads((FONTE / f).read_text())
    livro = ler("livro.toml")
    abas = {}
    for nome in [a for g in livro["grupo"] for a in g["abas"]]:
        if not (FONTE / f"{nome}.toml").exists():
            erro(nome, "falta o arquivo da aba")
            for g in livro["grupo"]:
                g["abas"] = [a for a in g["abas"] if a != nome]
            continue
        aba = ler(f"{nome}.toml")
        aba["nome"] = nome
        for q in aba["quest"]:
            q["aba"] = nome
            q["chave"] = f"{nome}/{q['id']}"
        abas[nome] = aba
    return livro, abas, ler("premios.toml")["tabela"], ler("conquistas.toml")


def ids(abas):
    """chave atual -> chave que da o ID. Quest que mudou de aba guarda a chave antiga em `antigo`."""
    return {q["chave"]: q.get("antigo", q["chave"]) for a in abas.values() for q in a["quest"]}


# ---------- texto ----------

MARCA = re.compile(r"\[\[([^|\]]+)\|([^\]]+)\]\]|\[([a-z0-9_]+:[a-z0-9_/.]+)(?:\|([^\]]+))?\]|\{([a-z0-9_.:]+)\}|\*\*(.+?)\*\*")
NOMES = {}  # mod:item -> chave de traducao que nao segue o padrao
CITADOS = {"item": {}, "tecla": {}}


def nome_do(item, chaves=None):
    if item in NOMES:
        return NOMES[item]
    ns, _, p = item.partition(":")
    p = p.replace("/", ".")
    if chaves is None:
        return None
    return next((k for k in (f"block.{ns}.{p}", f"item.{ns}.{p}", f"entity.{ns}.{p}") if k in chaves), None)


def texto(t, onde, IDS):
    """Uma linha do toml -> texto do FTB Quests. So vira JSON quando tem marca."""
    if re.search("[\u2013\u2014]", t) or " - " in t:
        erro(onde, f"traco no texto: {t[:60]}")
    if not MARCA.search(t):
        return t.replace("&", "\\&")
    partes, fim = [""], 0
    for m in MARCA.finditer(t):
        if m.start() > fim:
            partes.append(t[fim:m.start()])
        alvo, rotulo, item, apelido, tecla, forte = m.groups()
        if alvo:
            if alvo in IDS:
                alvo = qid(IDS[alvo])
            elif "/" not in alvo and (FONTE / f"{alvo}.toml").exists():
                alvo = qid(alvo)
            else:
                erro(onde, f"link para {alvo}, que nao existe")
            partes.append({"text": rotulo, "color": "aqua", "underlined": True, "clickEvent": {"action": "change_page", "value": alvo}})
        elif item:
            CITADOS["item"].setdefault(item, onde)
            if apelido:
                partes.append({"text": apelido, "color": "gold"})
            else:
                partes.append({"translate": TRADUCAO.get(item, item), "color": "gold"})
        elif tecla:
            CITADOS["tecla"].setdefault(tecla, onde)
            partes.append({"keybind": tecla, "color": "green"})
        else:
            partes.append({"text": forte, "color": "yellow"})
        fim = m.end()
    if fim < len(t):
        partes.append(t[fim:])
    return s(partes)


# ---------- tarefas e premios ----------

ESPECIAIS = ("xp", "ok", "adv", "feito", "tem", "usar", "mob", "dim", "struct", "bioma", "stat", "ver", "entrega", "escolha", "caixa", "time")
CRITERIOS = {}  # conquistas invisiveis geradas


def conquista(tipo, resto, onde, prontas):
    if tipo == "feito":
        if resto not in prontas:
            erro(onde, f"conquista {resto} nao esta em conquistas.toml")
            return "ajustes:quests/x"
        if any(isinstance(c, dict) and "qualquer" in c for c in prontas[resto].values()):
            erro(onde, f"em conquistas.toml, qualquer = true fica em [{resto}], nao no criterio")
        CRITERIOS[resto] = {"criteria": {n: {"trigger": c["trigger"], "conditions": json.loads(c.get("conditions", "{}"))} for n, c in prontas[resto].items() if isinstance(c, dict)}}
        if prontas[resto].get("qualquer"):
            CRITERIOS[resto]["requirements"] = [list(CRITERIOS[resto]["criteria"])]
        return f"ajustes:quests/{resto}"
    nome = f"{tipo}_{hashlib.sha256(resto.encode()).hexdigest()[:10]}"
    if tipo == "tem":  # cada quantidade vira um criterio, e basta um deles
        grupos = {}
        for parte in [resto] if resto.startswith("#") else resto.split(","):
            item, _, n = parte.partition("*")
            grupos.setdefault(n, []).append(item)
        criterios = {}
        for n, itens in grupos.items():
            item = {"tag": itens[0][1:]} if itens[0].startswith("#") else {"items": itens}
            criterios[f"n{n or 1}"] = {"trigger": "minecraft:inventory_changed", "conditions": {"items": [item | ({"count": {"min": int(n)}} if n else {})]}}
        CRITERIOS[nome] = {"criteria": criterios} | ({"requirements": [list(criterios)]} if len(criterios) > 1 else {})
    else:
        bloco = {"tag": resto[1:]} if resto.startswith("#") else {"blocks": resto.split(",")}
        CRITERIOS[nome] = {"criteria": {"a": {"trigger": "minecraft:item_used_on_block",
                                             "conditions": {"location": [{"condition": "minecraft:location_check", "predicate": {"block": bloco}}]}}}}
    return f"ajustes:quests/{nome}"


def item_snbt(item):
    return s(item)


def tarefa(bruto, chave, onde, prontas, IDS):
    corpo, *extra = bruto.split("|")
    tipo, _, resto = corpo.partition(":")
    f = {"id": s(qid(chave))}
    consome = tipo == "entrega"
    if consome:
        tipo, _, resto = resto.partition(":")
    nome, _, n = resto.partition("*")
    if consome or tipo not in ESPECIAIS:
        f |= {"type": s("item"), "item": item_snbt(f"{tipo}:{nome}")}
        if n:
            f["count"] = f"{n}L"
        if consome:
            f["consume_items"] = "true"
    elif tipo == "ok":
        f |= {"type": s("checkmark"), "title": s(resto)}
    elif tipo == "adv":
        f |= {"type": s("advancement"), "advancement": s(resto), "criterion": s("")}
    elif tipo in ("feito", "tem", "usar"):
        f |= {"type": s("advancement"), "advancement": s(conquista(tipo, resto, onde, prontas)), "criterion": s("")}
        if not extra:
            erro(onde, f"{corpo} precisa de |titulo")
    elif tipo == "mob":
        f |= {"type": s("kill"), "entity": s(nome), "value": f"{n or 1}L"}
    elif tipo == "dim":
        f |= {"type": s("dimension"), "dimension": s(resto)}
    elif tipo == "struct":
        f |= {"type": s("structure"), "structure": s(resto)}
    elif tipo == "bioma":
        f |= {"type": s("biome"), "biome": s(resto)}
    elif tipo == "stat":
        f |= {"type": s("stat"), "stat": s(nome), "value": n or 1}
    elif tipo == "ver":
        f |= {"type": s("observation"), "observe_type": 1 if resto.startswith("#") else 0, "timer": "0L", "to_observe": s(resto.lstrip("#"))}
    else:
        erro(onde, f"tarefa desconhecida: {bruto}")
    if extra:
        f["title"] = s(texto(extra[0], onde, IDS))
    if len(extra) > 1:
        f["icon"] = item_snbt(extra[1])
    return "{ " + ", ".join(f"{k}: {v}" for k, v in f.items()) + " }"


def premio(bruto, chave, onde, tabelas):
    f = {"id": s(qid(chave))} if chave else {}
    if bruto.startswith("time:"):
        f["team_reward"] = "true"
        bruto = bruto[5:]
    tipo, _, resto = bruto.partition(":")
    nome, _, n = resto.partition("*")
    if tipo == "xp":
        f |= {"type": s("xp"), "xp": nome}
    elif tipo in ("escolha", "caixa"):
        if resto not in tabelas:
            erro(onde, f"tabela {resto} nao existe")
        f |= {"type": s("choice" if tipo == "escolha" else "random"), "table_id": f"{num('tabela/' + resto)}L"}
        if tipo == "escolha":
            f["exclude_from_claim_all"] = "true"
    elif tipo in ESPECIAIS:
        erro(onde, f"premio desconhecido: {bruto}")
    else:
        if chave:
            f["type"] = s("item")
        f["item"] = item_snbt(f"{tipo}:{nome}")
        if n:
            f["count"] = n
    return f


linha = lambda f: "{ " + ", ".join(f"{k}: {v}" for k, v in f.items()) + " }"


# ---------- montagem ----------

def quest(q, IDS, tabelas, prontas):
    onde, base = q["chave"], IDS[q["chave"]]
    forma, tam = TIPOS[q.get("tipo", "normal")]
    forma, tam = q.get("forma", forma), q.get("tamanho", tam)
    x, y = q["pos"]
    f = {"id": s(qid(base)), "title": s(texto(q["titulo"], onde, IDS)), "x": f"{float(x)}d", "y": f"{float(y)}d"}
    if forma:
        f["shape"] = s(forma)
    if tam != 1:
        f["size"] = f"{float(tam)}d"
    if q.get("sub"):
        f["subtitle"] = s(texto(q["sub"], onde, IDS))
    if q.get("texto"):
        f["description"] = "[\n" + "\n".join(s("{@pagebreak}" if p == "---" else texto(p, onde, IDS)) for p in q["texto"].strip().split("\n")) + "\n]"
    if q.get("icone"):
        f["icon"] = item_snbt(q["icone"])
    deps = [d if "/" in d else f"{q['aba']}/{d}" for d in q.get("depois", [])]
    for d in deps:
        if d not in IDS:
            erro(onde, f"depende de {d}, que nao existe")
    if deps:
        f["dependencies"] = "[" + ", ".join(s(qid(IDS.get(d, d))) for d in deps) + "]"
    if q.get("minimo"):  # bastam N das dependencias
        f["min_required_dependencies"] = str(q["minimo"])
    if q.get("qualquer"):  # basta uma das dependencias
        f["dependency_requirement"] = s("one_completed")
    if q.get("tipo") == "secreta":
        f["invisible"] = "true"
    if q.get("tipo") in ("opcional", "dica", "peca", "secreta"):
        f["optional"] = "true"
    if q.get("repete"):  # horas
        f |= {"can_repeat": "true", "repeat_cooldown": int(q["repete"] * 3600)}
        if any(not p.startswith("time:") for p in q.get("premios", [])):
            erro(onde, "quest que repete so pode ter premio do time (time:), senao so o primeiro recebe")
    if q.get("sem_linha"):
        f["hide_dependency_lines"] = "true"
    if q.get("travada"):  # so conta depois das dependencias
        f["progression_mode"] = s("linear")
    if q.get("some"):  # aparece quando as dependencias terminam
        f["hide_until_deps_complete"] = "true"
    f["tasks"] = "[\n" + "\n".join(tarefa(t, f"{base}/t{i}", onde, prontas, IDS) for i, t in enumerate(q["tarefas"])) + "\n]"
    f["rewards"] = "[\n" + "\n".join(linha(premio(r, f"{base}/r{i}", onde, tabelas)) for i, r in enumerate(q.get("premios", []))) + "\n]"
    return "{\n" + "\n".join(f"{a}: {b}" for a, b in f.items()) + "\n}"


def montar(livro, abas, tabelas, prontas):
    """Devolve {caminho relativo: conteudo} do livro inteiro."""
    IDS, saida = ids(abas), {}
    grupos = [f"\t\t{{ id: {s(qid('grupo/' + g['id']))}, title: {s(g['titulo'])} }}" for g in livro["grupo"]]
    saida["chapter_groups.snbt"] = "{\n\tchapter_groups: [\n" + "\n".join(grupos) + "\n\t]\n}\n"
    d = {"default_autoclaim_rewards": s("disabled"), "default_consume_items": "false", "default_quest_shape": s("circle"), "default_reward_team": "false",
         "detection_delay": 20, "drop_book_on_death": "false", "drop_loot_crates": "false", "grid_scale": "0.5d", "icon": item_snbt(livro["icone"]),
         "pause_game": "false", "progression_mode": s("flexible"), "show_lock_icons": "false", "title": s(tomllib.loads((RAIZ / "pack.toml").read_text())["name"]), "version": 13}
    saida["data.snbt"] = "{\n" + "\n".join(f"\t{k}: {v}" for k, v in d.items()) + "\n}\n"
    ordem = 0
    for g in livro["grupo"]:
        for nome in g["abas"]:
            a = abas[nome]
            imgs = []
            for t in a.get("faixa", []):
                arq = TITULOS / f"{t['arquivo']}.png"
                if not arq.exists():
                    erro(nome, f"falta a imagem {arq.name}, rode tools/titulos.py")
                    continue
                w, h = png(arq)
                alt = t.get("altura", .7)
                imgs.append(f"{{ height: {float(alt)}d, image: {s('engrenagem:textures/quests/' + t['arquivo'] + '.png')}, order: -1, rotation: 0.0d, width: {alt * w / h:.4f}d, x: {float(t['pos'][0])}d, y: {float(t['pos'][1])}d }}")
            corpo = "\n".join(quest(q, IDS, tabelas, prontas) for q in a["quest"])
            links = "\n".join(f"{{ id: {s(qid(f'{nome}/link/' + l['para']))}, linked_quest: {s(qid(IDS[l['para']]))}, x: {float(l['pos'][0])}d, y: {float(l['pos'][1])}d, size: {float(l.get('tamanho', 1))}d }}" for l in a.get("atalho", []))
            foco = f"autofocus_id: {s(qid(IDS[nome + '/' + a['foco']]))}\n" if a.get("foco") else ""
            sub = "[" + ", ".join(s(x) for x in a.get("sub", [])) + "]"
            saida[f"chapters/{nome}.snbt"] = (
                f"{{\n{foco}default_quest_shape: \"\"\nfilename: {s(nome)}\ngroup: {s(qid('grupo/' + g['id']))}\nicon: {item_snbt(a['icone'])}\nid: {s(qid(nome))}\n"
                f"images: [\n" + "\n".join(imgs) + f"\n]\norder_index: {ordem}\nquest_links: [\n{links}\n]\nquests: [\n{corpo}\n]\nsubtitle: {sub}\ntitle: {s(a['titulo'])}\n}}\n")
            ordem += 1
    for i, (nome, t) in enumerate(tabelas.items()):
        itens = []
        for bruto in t["itens"]:
            corpo, _, peso = (x.strip() for x in bruto.partition("@"))
            f = premio(corpo, "", f"tabela {nome}", tabelas)
            if peso:
                f["weight"] = f"{float(peso)}f"
            itens.append(linha(f))
        saida[f"reward_tables/{nome}.snbt"] = (f"{{\nicon: {item_snbt(t['icone'])}\nid: {s(qid('tabela/' + nome))}\nloot_size: {t.get('sorteios', 1)}\norder_index: {i}\n"
                                               "rewards: [\n" + "\n".join(itens) + f"\n]\ntitle: {s(t['titulo'])}\nuse_title: true\n}}\n")
    return saida


def png(arq):
    b = arq.read_bytes()[16:24]
    return int.from_bytes(b[:4], "big"), int.from_bytes(b[4:], "big")


def estrutura(abas):
    """Problemas que nao dependem dos jars: IDs, dependencias, ciclos, posicoes, textos."""
    IDS, visto = ids(abas), {}
    for k, v in IDS.items():
        if v in visto:
            erro(k, f"mesmo ID de {visto[v]}")
        visto[v] = k
    deps = {q["chave"]: [d if "/" in d else f"{q['aba']}/{d}" for d in q.get("depois", [])] for a in abas.values() for q in a["quest"]}
    estado = {}

    def anda(k, caminho):
        if estado.get(k) == 1:
            erro(k, "dependencia em circulo: " + " > ".join(caminho + [k]))
        if k in estado or k not in deps:
            return
        estado[k] = 1
        for d in deps[k]:
            anda(d, caminho + [k])
        estado[k] = 2

    for k in deps:
        anda(k, [])
    for a in abas.values():
        qs = [(q["chave"], *q["pos"], q.get("tamanho", TIPOS[q.get("tipo", "normal")][1])) for q in a["quest"]]
        qs += [("atalho " + l["para"], *l["pos"], l.get("tamanho", 1)) for l in a.get("atalho", [])]
        for i, (k, x, y, t) in enumerate(qs):
            for k2, x2, y2, t2 in qs[i + 1:]:
                if max(abs(x - x2), abs(y - y2)) < (t + t2) / 2 + .1:
                    erro(k, f"em cima de {k2}")
        for q in a["quest"]:
            if not q["tarefas"]:
                erro(q["chave"], "sem tarefa")
            if len(q.get("texto", "")) > 900:
                erro(q["chave"], f"texto longo: {len(q['texto'])} letras")
    antigas = {l for l in (FONTE / "antigas.txt").read_text().split("\n") if l and l[0] != "#"}
    return sorted(antigas - set(IDS.values()))


# ---------- conferencia nos jars ----------

def indice(jars):
    nomes, dados = {}, set()

    def abre(z):
        for n in z.namelist():
            if re.fullmatch(r"assets/[^/]+/lang/en_us\.json", n):
                try:
                    nomes.update(json.loads(z.read(n), strict=False))
                except ValueError:
                    pass
            elif n.startswith("data/") and n.endswith(".json"):
                dados.add(n[5:-5])
            elif m := re.fullmatch(r"assets/([^/]+)/models/item/(.+)\.json", n):
                dados.add(f"modelo/{m[1]}:{m[2]}")
            elif n.startswith("META-INF/jars/") and n.endswith(".jar"):
                abre(zipfile.ZipFile(io.BytesIO(z.read(n))))
    for j in jars:
        abre(zipfile.ZipFile(j))
    return nomes, dados


TRADUCAO = json.loads((FONTE / "nomes.json").read_text()) if (FONTE / "nomes.json").exists() else {}


# teclas que o jogo registra de verdade: R e U do EMI, por exemplo, nao sao, e vao escritas no texto
TECLAS = set("""key.attack key.use key.sneak key.sprint key.inventory key.drop key.pickItem key.swapOffhand key.togglePerspective
key.advancements key.ftbquests.quests key.ae2.wireless_terminal key.ae2.guide key.techreborn.suitNightVision key.techreborn.quantumSuitSprint
key.travelersbackpack.inventory key.travelersbackpack.cycle_tool gui.xaero_minimap_settings gui.xaero_new_waypoint gui.xaero_waypoints_key
gui.xaero_enlarge_map gui.xaero_open_map key.zenith.toggle_radial_mining key.ponder.ponder key.pingwheel.ping_location""".split())
DESLIGADAS = ("zenith:spawner/", "zenith:village/")
DADOS = PACK.parents[2]


def conferir(jars, abas, tabelas, prontas):
    nomes, dados = indice(jars)
    existe = lambda i: nome_do(i, nomes) is not None or f"modelo/{i}" in dados
    dados = dados | {str(f.relative_to(DADOS).with_suffix("")) for f in DADOS.rglob("*.json")}
    onde_dado = lambda i, pasta: f"{i.partition(':')[0]}/{pasta}/{i.partition(':')[2]}" in dados
    usados = {}
    for a in abas.values():
        usados.setdefault(a["icone"], a["nome"])
        for q in a["quest"]:
            k = q["chave"]
            if q.get("icone"):
                usados.setdefault(q["icone"], k)
            for t in q["tarefas"]:
                corpo, *extra = t.split("|")
                if len(extra) > 1:
                    usados.setdefault(extra[1], k)
                tipo, _, resto = corpo.partition(":")
                nome = resto.partition("*")[0]
                if tipo == "entrega":
                    usados.setdefault(nome, k)
                elif tipo == "adv" and (not onde_dado(nome, "advancements") or nome.startswith(DESLIGADAS)):
                    erro(k, f"conquista {nome} nao existe ou esta desligada na nossa config")
                elif tipo == "mob" and f"entity.{nome.replace(':', '.')}" not in nomes:
                    erro(k, f"mob {nome} nao existe")
                elif tipo == "struct" and not onde_dado(nome.lstrip("#"), "tags/worldgen/structure" if nome[0] == "#" else "worldgen/structure"):
                    erro(k, f"estrutura {nome} nao existe")
                elif tipo == "bioma" and not onde_dado(nome.lstrip("#"), "tags/worldgen/biome" if nome[0] == "#" else "worldgen/biome"):
                    erro(k, f"bioma {nome} nao existe")
                elif tipo in ("tem", "usar"):
                    if nome[0] == "#":
                        if not any(onde_dado(nome[1:], f"tags/{x}") for x in ("items", "blocks")):
                            erro(k, f"tag {nome} nao existe")
                    else:
                        for i in resto.split(","):
                            usados.setdefault(i.partition("*")[0], k)
                elif tipo == "feito":
                    for i in re.findall(r'"structure": "([^"]+)"', str(prontas.get(nome))):
                        if not onde_dado(i, "worldgen/structure"):
                            erro(k, f"estrutura {i} nao existe")
                elif tipo not in ESPECIAIS:
                    usados.setdefault(f"{tipo}:{nome}", k)
            for r in q.get("premios", []):
                r = r.removeprefix("time:")
                if r.partition(":")[0] not in ESPECIAIS:
                    usados.setdefault(r.partition("*")[0], k)
    for n, t in tabelas.items():
        usados.setdefault(t["icone"], f"tabela {n}")
        for r in t["itens"]:
            if r.partition(":")[0] not in ESPECIAIS:
                usados.setdefault(re.split(r"[*@ ]", r)[0], f"tabela {n}")
    for i, k in usados.items():
        if not existe(i):
            erro(k, f"item {i} nao existe")
    for i, k in CITADOS["item"].items():
        if not existe(i):
            erro(k, f"item {i}, citado no texto, nao existe")
        elif TRADUCAO.get(i) not in nomes:
            erro(k, f"sem nome traduzido para {i}, rode --nomes")
    for t, k in CITADOS["tecla"].items():
        if t not in nomes or t not in TECLAS:
            erro(k, f"tecla {t} nao existe, ou falta em TECLAS")
    print(f"conferidos {len(usados)} itens e {len(CITADOS['item'])} nomes citados")


def main(args):
    livro, abas, tabelas, prontas = carregar()
    if args[:1] == ["--nomes"]:  # descobre a chave de traducao dos itens citados
        nomes, _ = indice(args[1:])
        montar(livro, abas, tabelas, prontas)
        FALHAS.clear()
        (FONTE / "nomes.json").write_text(json.dumps({i: k for i in sorted(CITADOS["item"]) if (k := nome_do(i, nomes))}, indent=0) + "\n")
        return print("nomes.json refeito")
    fora = estrutura(abas)
    saida = montar(livro, abas, tabelas, prontas)
    if args[:1] == ["--conferir"]:
        conferir(args[1:], abas, tabelas, prontas)
    elif args[:1] == ["--lista"]:
        for a in abas.values():
            for q in a["quest"]:
                print(f"{q['chave']} | {q['titulo']} | " + (" ; ".join(q["tarefas"]) + " => " + " ; ".join(q.get("premios", [])) if args[1:] == ["premios"] else q.get("sub", "") + " | " + q.get("texto", "").replace("\n", " / ")))
        return
    else:
        for pasta in (OUT, PACK):
            shutil.rmtree(pasta, ignore_errors=True)
            pasta.mkdir(parents=True)
        for nome, conteudo in saida.items():
            (OUT / nome).parent.mkdir(exist_ok=True)
            if ruins := re.findall(r'(?:item|id|type|advancement|entity|structure): "([^"]*[^"\w:/.#][^"]*)"', conteudo):
                erro(nome, f"id que o jogo nao le: {ruins}")  # um id invalido derruba o livro inteiro
            (OUT / nome).write_text(conteudo)
        for nome, c in CRITERIOS.items():
            (PACK / f"{nome}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False) + "\n")
        print({n: len(a["quest"]) for n, a in abas.items()}, sum(len(a["quest"]) for a in abas.values()), "quests,", len(CRITERIOS), "conquistas")
    if fora:
        print("quests antigas que sairam:", " ".join(fora))
    if FALHAS:
        raise SystemExit("\n".join(["problemas no livro:"] + sorted(set(FALHAS))))


if __name__ == "__main__":
    main(sys.argv[1:])
