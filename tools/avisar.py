#!/usr/bin/env python3
"""Posta as novidades no Discord: avisar.py <versao> [--desde VERSAO] [--mudo] | avisar.py <versao> --conferir

Le novidades/<versao>.md. Com --desde, junta as versoes que ficaram pelo caminho (no maximo 3).
--mudo marca o cargo sem tocar notificacao. --conferir so ve se o texto existe e cabe.
Variaveis: DISCORD_WEBHOOK (link do webhook), DISCORD_CARGO (id do cargo que e marcado).
"""
import argparse, json, os, re, time, urllib.error, urllib.request
from pathlib import Path

PASTA = Path(__file__).resolve().parent.parent / "novidades"
SITE = "https://tcortega.github.io/engrenagem"
LIMITE = 1900  # o Discord aceita 6000 somando tudo
num = lambda v: tuple(int(n) for n in v.split("."))

a = argparse.ArgumentParser()
a.add_argument("versao")
a.add_argument("--desde", default="")
a.add_argument("--mudo", action="store_true")
a.add_argument("--conferir", action="store_true")
a = a.parse_args()


def texto(v):
    f = PASTA / f"{v}.md"
    t = f.read_text().strip() if f.exists() else ""
    if not t:
        raise SystemExit(f"falta novidades/{v}.md: escreva em portugues o que mudou para o jogador")
    if len(t) > LIMITE:
        raise SystemExit(f"novidades/{v}.md tem {len(t)} letras, o maximo e {LIMITE}")
    return t


texto(a.versao)
if a.conferir:
    print(f"novidades da {a.versao} ok")
    raise SystemExit
versoes = [a.versao]
if a.desde:
    todas = [f.stem for f in PASTA.glob("*.md") if re.fullmatch(r"\d+(\.\d+)+", f.stem)]
    versoes = sorted((v for v in todas if num(a.desde) < num(v) <= num(a.versao)), key=num)[-3:]
if not versoes:
    print(f"a {a.versao} ja tinha sido avisada")
    raise SystemExit

cargo = os.environ["DISCORD_CARGO"]
msg = {
    "content": f"<@&{cargo}> o servidor já tá na **{a.versao}**. Fecha o jogo e abre de novo pelo Prism que ele baixa sozinho.",
    "allowed_mentions": {"roles": [cargo]},
    "flags": 4096 if a.mudo else 0,
    "embeds": [{"title": f"Engrenagem {v}", "description": texto(v), "color": 0xC8813A} for v in versoes],
}
msg["embeds"][-1]["footer"] = {"text": "Ainda não instalou? Olha a mensagem fixada."}
req = urllib.request.Request(os.environ["DISCORD_WEBHOOK"] + "?wait=true", json.dumps(msg).encode(),
                             {"Content-Type": "application/json", "User-Agent": f"DiscordBot ({SITE}, 1.0)"})
for tentativa in range(5):
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            m = json.load(r)
        break
    except urllib.error.HTTPError as e:  # nunca mostra o link do webhook: ele e secreto e o log e publico
        if e.code != 429 and e.code < 500 or tentativa == 4:
            raise SystemExit(f"o Discord recusou: {e.code} {e.read()[:200]!r}")
        time.sleep(min(float(e.headers.get("Retry-After") or 5), 30))
    except urllib.error.URLError as e:
        raise SystemExit(f"sem conexao com o Discord: {type(e.reason).__name__}")
print("avisado:", ", ".join(versoes), "| marcou o cargo:", cargo in m.get("mention_roles", []))
