#!/usr/bin/env python3
"""Testa o avisar.py contra um Discord de mentira, em 127.0.0.1."""
import http.server, json, os, shutil, subprocess, sys, tempfile, threading
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
T = Path(tempfile.mkdtemp(prefix="avisar-"))
(T / "tools").mkdir()
(T / "novidades").mkdir()
shutil.copy(RAIZ / "tools/avisar.py", T / "tools")
for v in ("0.9.0", "0.10.0", "0.10.1", "0.11.0"):
    (T / f"novidades/{v}.md").write_text(f"coisa da {v}")
(T / "novidades/0.12.0.md").write_text("x" * 1901)
recebidos, respostas = [], []


class D(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        m = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        cod = respostas.pop(0) if respostas else 200
        if cod == 200:
            recebidos.append(m)
        b = json.dumps({"mention_roles": m["allowed_mentions"]["roles"]}).encode()
        self.send_response(cod)
        self.send_header("Retry-After", "0.1")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), D)
threading.Thread(target=s.serve_forever, daemon=True).start()
env = os.environ | {"DISCORD_WEBHOOK": f"http://127.0.0.1:{s.server_port}/SEGREDO", "DISCORD_CARGO": "77"}
falhas = 0


def caso(nome, args, codigo, titulos, resp=()):
    global falhas
    recebidos.clear()
    respostas[:] = resp
    r = subprocess.run([sys.executable, T / "tools/avisar.py", *args], env=env, capture_output=True, text=True, timeout=30)
    vi = [e["title"].split()[1] for m in recebidos for e in m["embeds"]]
    certo = r.returncode == codigo and vi == titulos and "SEGREDO" not in r.stdout + r.stderr and "Traceback" not in r.stderr
    falhas += not certo
    print("ok   " if certo else "FALHA", nome, "" if certo else (r.returncode, vi, r.stdout, r.stderr))


caso("uma versao", ["0.10.0"], 0, ["0.10.0"])
assert recebidos[0]["content"].startswith("<@&77>") and recebidos[0]["allowed_mentions"] == {"roles": ["77"]} and recebidos[0]["flags"] == 0
caso("junta as que faltaram, em ordem", ["0.11.0", "--desde", "0.9.0"], 0, ["0.10.0", "0.10.1", "0.11.0"])
caso("nao repete", ["0.11.0", "--desde", "0.11.0"], 0, [])
caso("sem texto", ["0.13.0"], 1, [])
caso("texto grande", ["0.12.0", "--conferir"], 1, [])
caso("conferir nao posta", ["0.9.0", "--conferir"], 0, [])
caso("limite de pedidos", ["0.9.0"], 0, ["0.9.0"], [429, 502])
caso("webhook apagado", ["0.9.0"], 1, [], [404])
shutil.rmtree(T)
raise SystemExit(1 if falhas else 0)
