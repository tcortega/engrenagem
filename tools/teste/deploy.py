#!/usr/bin/env python3
"""Testa o deploy-servidor.py contra um painel de mentira, em 127.0.0.1: deploy.py [nome do caso...]

O painel guarda os arquivos numa pasta e "liga" um servidor falso, que responde o status do Minecraft.
Cada caso estraga uma coisa e confere duas: o que o jogador veria e o que ficou no disco.
"""
import email, email.policy, hashlib, http.server, io, json, os, re, shutil, socket, struct, subprocess, sys, tarfile, tempfile, threading, time, urllib.parse, zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "deploy-servidor.py"
CHAVE = "ptlc_teste_secreta"


class Jogo:
    """Servidor de Minecraft falso. mods/quebra.jar desliga ao iniciar, mods/trava.jar nunca termina."""

    def __init__(self, raiz):
        self.raiz, self.estado, self.online, self.ligadas = raiz, "offline", 0, []
        self.sock = socket.create_server(("127.0.0.1", 0))
        self.porta = self.sock.getsockname()[1]
        threading.Thread(target=self.atende, daemon=True).start()

    def atende(self):
        while True:
            c, _ = self.sock.accept()
            with c:
                if self.estado == "running":
                    try:
                        c.settimeout(2)
                        c.recv(1024)
                        d = json.dumps({"players": {"online": self.online, "max": 8}}).encode()
                        vi = lambda n: bytes([n & 127 | 128]) + vi(n >> 7) if n > 127 else bytes([n])
                        corpo = b"\0" + vi(len(d)) + d
                        c.sendall(vi(len(corpo)) + corpo)
                    except OSError:
                        pass

    def liga(self):
        self.estado = "starting"
        mods = sorted(f.name for f in (self.raiz / "mods").iterdir())
        self.ligadas.append(mods)
        time.sleep(0.1)
        if "trava.jar" in mods:
            return
        if "quebra.jar" in mods:
            self.estado = "offline"
            return
        (self.raiz / "logs").mkdir(exist_ok=True)
        (self.raiz / "logs/latest.log").write_text("[Server thread/INFO]: Done (3.1s)! For help, type \"help\"\n")
        self.estado = "running"


class Painel(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def r(self, cod, obj=None, bruto=None):
        b = bruto if bruto is not None else (json.dumps(obj).encode() if obj is not None else b"")
        self.send_response(cod)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def trata(self):
        s = self.server
        u = urllib.parse.urlparse(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        corpo = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if u.path == "/upload":
            if s.caso == "envio":
                self.connection.shutdown(socket.SHUT_RDWR)
                return
            m = email.message_from_bytes(b"Content-Type: " + self.headers["Content-Type"].encode() + b"\r\n\r\n" + corpo, policy=email.policy.HTTP)
            for parte in m.iter_parts():
                (s.raiz / parte.get_filename()).write_bytes(parte.get_payload(decode=True))
            if s.caso == "entrou":
                s.jogo.online = 1
            return self.r(200, {})
        if self.headers.get("Authorization") != "Bearer " + CHAVE:
            return self.r(401, {"errors": []})
        rota = f"{self.command} " + u.path.removeprefix("/api/client/servers/abc")
        s.pedidos.append(rota)
        arq = lambda n: s.raiz / n.lstrip("/")
        j = json.loads(corpo) if corpo and "write" not in rota else {}
        if rota == "GET ":
            return self.r(200, {"attributes": {"feature_limits": {"backups": s.vagas}}})
        if rota == "GET /resources":
            if s.caso == "instavel" and len(s.pedidos) % 3 == 0:
                return self.r(502, {})
            return self.r(200, {"attributes": {"current_state": s.jogo.estado}})
        if rota == "POST /power":
            sinal = j["signal"]
            if sinal == "start":
                threading.Thread(target=s.jogo.liga, daemon=True).start()
            elif sinal == "kill" or s.jogo.estado == "running":
                s.jogo.estado = "offline"
            s.sinais.append(sinal)
            return self.r(204)
        if rota == "GET /backups":
            return self.r(200, {"data": [{"attributes": b} for b in s.backups]})
        if rota == "POST /backups":
            assert s.jogo.estado == "offline", "backup com servidor ligado"
            b = {"uuid": f"b{len(s.pedidos)}", "name": j["name"], "is_locked": False, "is_successful": s.caso != "backup", "bytes": 5, "created_at": f"{len(s.pedidos):09}", "completed_at": "agora",
                 "mods": sorted(f.name for f in (s.raiz / "mods").iterdir())}
            s.backups.append(b)
            return self.r(200, {"attributes": b})
        if m := re.fullmatch(r"(GET|DELETE) /backups/(\w+)", rota):
            b = next(b for b in s.backups if b["uuid"] == m[2])
            if m[1] == "DELETE":
                s.backups.remove(b)
                return self.r(204)
            return self.r(200, {"attributes": b})
        if rota == "GET /files/list":
            d = arq(q["directory"])
            if not d.is_dir():
                return self.r(404, {})
            return self.r(200, {"data": [{"attributes": {"name": f.name, "size": f.stat().st_size, "is_file": f.is_file()}} for f in d.iterdir()]})
        if rota == "GET /files/contents":
            f = arq(q["file"])
            return self.r(200, bruto=f.read_bytes()) if f.exists() else self.r(404, {})
        if rota == "POST /files/write":
            arq(q["file"]).write_bytes(corpo)
            return self.r(204)
        if rota == "POST /files/delete":
            for n in j["files"]:
                f = arq(n)
                shutil.rmtree(f) if f.is_dir() else f.unlink(missing_ok=True)
            return self.r(204)
        if rota == "GET /files/upload":
            return self.r(200, {"attributes": {"url": f"http://127.0.0.1:{s.server_port}/upload?token=SEGREDO"}})
        if rota == "POST /files/compress":
            with tarfile.open(s.raiz / "archive-1.tar.gz", "w:gz") as t:
                for n in j["files"]:
                    t.add(s.raiz / n, n)
            return self.r(200, {"attributes": {"name": "archive-1.tar.gz"}})
        if rota == "POST /files/decompress":
            f = arq(j["file"])
            if f.suffix == ".zip":
                s.extraidos += 1
                if s.caso == "extrair":
                    with zipfile.ZipFile(f) as z:
                        z.extract(z.namelist()[0], s.raiz)  # metade e morre
                    return self.r(500, {})
                zipfile.ZipFile(f).extractall(s.raiz)
            else:
                if s.caso == "sem-volta":
                    return self.r(500, {})
                tarfile.open(f).extractall(s.raiz, filter="data")
            return self.r(204)
        self.r(405, {"rota": rota})

    do_GET = do_POST = do_DELETE = trata


FIXOS = {"world/level.dat": b"mundo", "server.properties": b"allow-flight=true", "whitelist.json": b"[]", "mods/outro.jar": b"extra"}
V1 = {"mods/a.jar": b"a1", "mods/velho.jar": b"v", "config/x.json": b"1", "config/fica.json": b"f", "fabric-server.jar": b"fab"}
V2 = {"mods/a.jar": b"a22", "mods/b.jar": b"b", "config/x.json": b"2", "config/fica.json": b"f", "config/n/novo.json": b"n", "fabric-server.jar": b"fab"}
h = lambda b: hashlib.sha256(b).hexdigest()


def roda(caso, novo=V2, manifesto=True, online=0, desligado=False, vagas=2, backups=(), args=()):
    T = Path(tempfile.mkdtemp(prefix="deploy-"))
    raiz = T / "servidor"
    for n, d in (V1 | FIXOS).items():
        (raiz / n).parent.mkdir(parents=True, exist_ok=True)
        (raiz / n).write_bytes(d)
    if manifesto:
        (raiz / "engrenagem-manifest.json").write_text(json.dumps({"versao": "1", "arquivos": {n: h(d) for n, d in V1.items()}}))
    with zipfile.ZipFile(T / "novo.zip", "w") as z:
        for n, d in (novo | {"server.properties": b"NAO"}).items():
            z.writestr(n, d)
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Painel)
    s.caso, s.raiz, s.vagas, s.backups, s.pedidos, s.sinais, s.extraidos = caso, raiz, vagas, list(backups), [], [], 0
    s.jogo = Jogo(raiz)
    if not desligado:
        s.jogo.liga()
    s.jogo.ligadas.clear()
    s.jogo.online = online
    threading.Thread(target=s.serve_forever, daemon=True).start()
    env = os.environ | {"MAGNO_PAINEL": f"http://127.0.0.1:{s.server_port}", "MAGNO_API_KEY": CHAVE, "MAGNO_SERVIDOR": "abc", "MAGNO_ENDERECO": f"127.0.0.1:{s.jogo.porta}", "DEPLOY_PASSO": "0.05", "DEPLOY_LIMITE": "0.006"}
    r = subprocess.run([sys.executable, SCRIPT, "atualizar", T / "novo.zip", "2", *args], env=env, capture_output=True, text=True, timeout=60)
    disco = {str(f.relative_to(raiz)): f.read_bytes() for f in raiz.rglob("*") if f.is_file() and f.parent.name != "logs"}
    s.shutdown()
    shutil.rmtree(T)
    return r, disco, s


ok_v1 = lambda d: {k: v for k, v in d.items() if k != "engrenagem-manifest.json"} == V1 | FIXOS
ok_v2 = lambda d: {k: v for k, v in d.items() if k != "engrenagem-manifest.json"} == V2 | FIXOS and json.loads(d["engrenagem-manifest.json"])["versao"] == "2"
auto = lambda i, **k: {"uuid": f"x{i}", "name": f"auto-{i}", "is_locked": False, "created_at": str(i), "completed_at": "x", "is_successful": True, "bytes": 1} | k
CASOS = {
    "certo": (dict(), lambda r, d, s: r == 0 and ok_v2(d) and s.sinais == ["stop", "start"] and "velho.jar" in s.backups[-1]["mods"]),
    "primeira vez": (dict(manifesto=False), lambda r, d, s: r == 0 and d["mods/b.jar"] == b"b" and d["config/x.json"] == b"2" and "mods/velho.jar" in d and all(d[k] == v for k, v in FIXOS.items())),
    "igual": (dict(novo=V1), lambda r, d, s: r == 0 and ok_v1(d) and not s.sinais),
    "dry-run": (dict(args=["--dry-run"]), lambda r, d, s: r == 0 and ok_v1(d) and not s.sinais and all(p.startswith("GET") for p in s.pedidos)),
    "jogador online": (dict(online=2), lambda r, d, s: r == 75 and ok_v1(d) and not s.sinais),
    "entrou": (dict(), lambda r, d, s: r == 75 and ok_v1(d) and not s.sinais),
    "ja desligado": (dict(desligado=True), lambda r, d, s: r == 1 and ok_v1(d) and not s.sinais),
    "backup": (dict(), lambda r, d, s: r == 1 and ok_v1(d) and s.jogo.estado == "running" and s.extraidos == 0),
    "sem vaga": (dict(vagas=0), lambda r, d, s: r == 1 and ok_v1(d) and s.jogo.estado == "running" and s.extraidos == 0),
    "vagas do dono": (dict(vagas=1, backups=[auto(1, name="meu backup")]), lambda r, d, s: r == 1 and ok_v1(d) and [b["name"] for b in s.backups] == ["meu backup"] and s.jogo.estado == "running"),
    "gira backup": (dict(vagas=3, backups=[auto(5), auto(2), auto(1, name="meu backup")]), lambda r, d, s: r == 0 and ok_v2(d) and [b["name"] for b in s.backups] == ["auto-5", "meu backup", "auto-antes-da-2"]),
    "envio": (dict(), lambda r, d, s: r == 1 and ok_v1(d) and not s.sinais),
    "extrair": (dict(), lambda r, d, s: r == 1 and ok_v1(d) and s.jogo.estado == "running"),
    "quebra ao iniciar": (dict(novo=V2 | {"mods/quebra.jar": b"q"}), lambda r, d, s: r == 1 and ok_v1(d) and s.jogo.estado == "running" and s.sinais[-1] == "start"),
    "trava ao iniciar": (dict(novo=V2 | {"mods/trava.jar": b"q"}), lambda r, d, s: r == 1 and ok_v1(d) and s.jogo.estado == "running" and "kill" in s.sinais),
    "primeira vez quebra": (dict(manifesto=False, novo=V2 | {"mods/quebra.jar": b"q"}), lambda r, d, s: r == 1 and ok_v1(d) and "engrenagem-manifest.json" not in d and s.jogo.estado == "running"),
    "sem-volta": (dict(novo=V2 | {"mods/quebra.jar": b"q"}), lambda r, d, s: r == 2 and s.jogo.estado == "offline" and "archive-1.tar.gz" in d and d["world/level.dat"] == b"mundo"),
    "instavel": (dict(), lambda r, d, s: r == 0 and ok_v2(d)),
    "zip estranho": (dict(novo=V2 | {"world/level.dat": b"!"}), lambda r, d, s: r == 1 and ok_v1(d) and not s.pedidos),
}
ruins = 0
for nome in sys.argv[1:] or CASOS:
    k, teste = CASOS[nome]
    r, d, s = roda(nome, **k)
    saida = r.stdout + r.stderr
    vazou = CHAVE in saida or "SEGREDO" in saida
    lixo = [n for n in d if n.startswith("engrenagem-2-") or (n.startswith("archive") and nome != "sem-volta")]
    bom = teste(r.returncode, d, s) and not vazou and not lixo and "Traceback" not in saida
    ruins += not bom
    print("ok   " if bom else "FALHA", nome)
    if not bom:
        print("   codigo", r.returncode, "sinais", s.sinais, "lixo", lixo, "vazou", vazou, sorted(d), "\n   " + saida.replace("\n", "\n   "))
raise SystemExit(1 if ruins else 0)
