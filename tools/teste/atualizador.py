#!/usr/bin/env python3
"""Testa o atualizador dos jogadores de ponta a ponta, sem internet publica nem launcher: atualizador.py <pasta de trabalho nova> [mrpack antigo...]

Serve o pack em 127.0.0.1, instala por cima de cada pasta e confere arquivo por arquivo. Depois publica uma
versao de mentira que muda, adiciona e remove um arquivo, e por fim derruba o site.
"""
import functools, hashlib, http.server, json, os, re, shutil, subprocess, sys, threading, tomllib
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "tools"))
import atualizador

T = Path(sys.argv[1]).resolve()
T.mkdir(parents=True)  # falha se ja existe
JAVA = os.environ.get("JAVA", "java")
SITE = T / "site"
subprocess.run([sys.executable, RAIZ / "tools/site.py", SITE], check=True)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(type("Q", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a: None}), directory=str(SITE)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
LINK = f"http://127.0.0.1:{srv.server_port}/pack.toml"
PACK = SITE
IPN = "config/inventoryprofilesnext/inventoryprofiles.json"
DO_JOGADOR = {"mods/outro.jar": b"x", "options.txt": b"fov:0.5\n", "xaero/world-map/x.zip": b"mapa", IPN: b'{"meu": true}'}
sha = lambda b, h="sha256": hashlib.new(h, b).hexdigest()


def roda(jogo):
    return subprocess.run([JAVA, "-jar", "packwiz-installer-bootstrap.jar", "--bootstrap-no-update", "-g", LINK], cwd=jogo, capture_output=True, text=True, timeout=300)


def esperado():
    r = {}
    for f in tomllib.loads((PACK / "index.toml").read_text())["files"]:
        if f.get("metafile"):
            m = tomllib.loads((PACK / f["file"]).read_text())
            if m["side"] in ("both", "client"):
                r[f"mods/{m['filename']}"] = (m["download"]["hash-format"], m["download"]["hash"])
        else:
            r[f["file"]] = ("sha256", f["hash"])
    return r


def confere(nome, jogo, do_jogador):
    quer = esperado()
    erros = [k for k, (h, v) in quer.items() if k not in do_jogador and (not (jogo / k).exists() or sha((jogo / k).read_bytes(), h) != v)]
    erros += [f"mudou: {k}" for k, v in do_jogador.items() if (jogo / k).read_bytes() != v]
    erros += [f"sobrou: {f.name}" for f in (jogo / "mods").glob("*.jar") if f"mods/{f.name}" not in quer | do_jogador]
    print("ok   " if not erros else "FALHA", nome, f"{len(quer)} arquivos", erros[:8])
    return not erros


casos = {"vazio": None} | {Path(m).stem: m for m in sys.argv[2:]}
certo = True
for nome, mrpack in casos.items():
    jogo = T / nome
    jogo.mkdir()
    do_jogador = {}
    if mrpack:
        subprocess.run([sys.executable, "-I", RAIZ / "tools/install-mrpack.py", mrpack, jogo], check=True, stdout=subprocess.DEVNULL)
        do_jogador = DO_JOGADOR
        for k, v in DO_JOGADOR.items():
            (jogo / k).parent.mkdir(parents=True, exist_ok=True)
            (jogo / k).write_bytes(v)
    for j in atualizador.jars():
        shutil.copy(j, jogo)
    r = roda(jogo)
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-1500:])
    certo &= r.returncode == 0 and confere(f"{nome} -> atual", jogo, do_jogador)

# versao de mentira: muda um config, adiciona outro e tira um mod
index = (PACK / "index.toml").read_text()
muda = "config/endrem.json"
(PACK / muda).write_bytes((PACK / muda).read_bytes() + b"\n")
index = re.sub(rf'(file = "{muda}"\nhash = ")\w+', rf"\g<1>{sha((PACK / muda).read_bytes())}", index)
(PACK / "config/novo.txt").write_bytes(b"novo")
index += f'\n[[files]]\nfile = "config/novo.txt"\nhash = "{sha(b"novo")}"\n'
sai = "mods/comforts.pw.toml"
jar_sai = "mods/" + tomllib.loads((PACK / sai).read_text())["filename"]
index, n = re.subn(rf'\[\[files\]\]\nfile = "{re.escape(sai)}"\nhash = "\w+"\nmetafile = true\n', "", index)
assert n == 1
(PACK / "index.toml").write_text(index)
p = (PACK / "pack.toml").read_text()
(PACK / "pack.toml").write_text(re.sub(r'(?m)^hash = "\w+"', f'hash = "{sha(index.encode())}"', p))
for nome, mrpack in casos.items():
    jogo = T / nome
    assert (jogo / jar_sai).exists()
    r = roda(jogo)
    certo &= r.returncode == 0 and confere(f"{nome} -> mentira", jogo, DO_JOGADOR if mrpack else {}) and not (jogo / jar_sai).exists()
    r = roda(jogo)
    print("      segunda vez:", (r.stdout.strip().splitlines() or ["?"])[-2:])
srv.shutdown()
srv.server_close()
antes = {f: f.stat().st_mtime_ns for f in jogo.rglob("*") if f.is_file()}
r = roda(jogo)
igual = antes == {f: f.stat().st_mtime_ns for f in jogo.rglob("*") if f.is_file()}
print("ok   " if igual else "FALHA", "site fora do ar: nada mudou na pasta, codigo", r.returncode)
raise SystemExit(0 if certo and igual else 1)
