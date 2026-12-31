#!/usr/bin/env python3
"""Atualiza o servidor do host pela API do painel (Pterodactyl), com backup e volta automatica.

deploy-servidor.py estado
deploy-servidor.py atualizar <zip do servidor> <versao> [--esperar MIN] [--dry-run] [--saida ARQUIVO]

Variaveis: MAGNO_PAINEL (https://...), MAGNO_API_KEY, MAGNO_SERVIDOR (id), MAGNO_ENDERECO (host:porta do jogo).
So mexe em mods/, config/ e no fabric-server.jar que ele mesmo instalou. Nunca em world, server.properties ou whitelist.

Codigos: 0 certo, 75 tem gente jogando, 1 falhou e o servidor ficou como estava, 2 precisa de gente olhando.
"""
import argparse, hashlib, io, json, os, socket, struct, sys, time, urllib.error, urllib.parse, urllib.request, uuid, zipfile

MANIFESTO = "engrenagem-manifest.json"
PARTE = 80_000_000
PASSO = float(os.environ.get("DEPLOY_PASSO", "5"))  # segundos entre consultas; o teste usa menos
LIMITE = float(os.environ.get("DEPLOY_LIMITE", "1"))  # multiplica os prazos; o teste usa menos


class Falha(Exception):
    pass


def diz(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


class Painel:
    def __init__(self):
        falta = [v for v in ("MAGNO_PAINEL", "MAGNO_API_KEY", "MAGNO_SERVIDOR", "MAGNO_ENDERECO") if not os.environ.get(v)]
        if falta:
            raise SystemExit("faltam variaveis: " + ", ".join(falta))
        self.base = f"{os.environ['MAGNO_PAINEL'].rstrip('/')}/api/client/servers/{os.environ['MAGNO_SERVIDOR']}"

    def pede(self, metodo, rota, corpo=None, bruto=None, texto=False):
        dados = bruto if bruto is not None else (json.dumps(corpo).encode() if corpo is not None else None)
        cab = {"Authorization": "Bearer " + os.environ["MAGNO_API_KEY"], "Accept": "application/json", "User-Agent": "pack-release/1.0",
               "Content-Type": "text/plain" if bruto is not None else "application/json"}
        for tentativa in range(5):
            try:
                with urllib.request.urlopen(urllib.request.Request(self.base + rota, dados, cab, method=metodo), timeout=120) as r:
                    b = r.read()
                    return b if texto else (json.loads(b) if b else None)
            except urllib.error.HTTPError as e:
                msg = e.read()[:300].decode(errors="replace")
                # so repete o que com certeza nao foi executado, ou leitura
                if e.code == 429 or (e.code >= 500 and metodo == "GET"):
                    if tentativa < 4:
                        time.sleep(PASSO * (tentativa + 1))
                        continue
                raise Falha(f"{metodo} {rota.split('?')[0]}: HTTP {e.code} {msg}") from None
            except (urllib.error.URLError, OSError) as e:
                if metodo == "GET" and tentativa < 4:
                    time.sleep(PASSO)
                    continue
                raise Falha(f"{metodo} {rota.split('?')[0]}: {e}") from None

    def estado(self):
        return self.pede("GET", "/resources")["attributes"]["current_state"]

    def energia(self, sinal):
        self.pede("POST", "/power", {"signal": sinal})

    def lista(self, pasta):
        try:
            r = self.pede("GET", "/files/list?directory=" + urllib.parse.quote("/" + pasta, safe=""))
        except Falha as e:
            if "HTTP 404" in str(e):
                return {}
            raise
        return {f["attributes"]["name"]: f["attributes"] for f in r["data"]}

    def le(self, arquivo):
        return self.pede("GET", "/files/contents?file=" + urllib.parse.quote("/" + arquivo, safe=""), texto=True)

    def escreve(self, arquivo, dados):
        self.pede("POST", "/files/write?file=" + urllib.parse.quote("/" + arquivo, safe=""), bruto=dados)

    def apaga(self, arquivos):
        for i in range(0, len(arquivos), 50):
            self.pede("POST", "/files/delete", {"root": "/", "files": arquivos[i:i + 50]})

    def extrai(self, zipe):
        self.pede("POST", "/files/decompress", {"root": "/", "file": zipe})

    def envia(self, nome, dados):
        url = self.pede("GET", "/files/upload")["attributes"]["url"]
        b = uuid.uuid4().hex
        corpo = (f'--{b}\r\nContent-Disposition: form-data; name="files"; filename="{nome}"\r\nContent-Type: application/zip\r\n\r\n').encode() + dados + f"\r\n--{b}--\r\n".encode()
        req = urllib.request.Request(url + "&directory=%2F", corpo, {"Content-Type": f"multipart/form-data; boundary={b}", "User-Agent": "pack-release/1.0"})
        try:
            urllib.request.urlopen(req, timeout=900).read()
        except (urllib.error.URLError, OSError) as e:
            raise Falha(f"envio de {nome}: {e}") from None  # sem a url, que tem um token
        if self.lista("").get(nome, {}).get("size") != len(dados):
            raise Falha(f"envio de {nome}: tamanho diferente no servidor")


def jogadores():
    """Status normal do Minecraft, o mesmo da lista de servidores. Devolve quantos estao online."""
    host, _, porta = os.environ["MAGNO_ENDERECO"].rpartition(":")
    vi = lambda n: bytes([n & 127 | 128]) + vi(n >> 7) if n > 127 else bytes([n])
    pac = lambda d: vi(len(d)) + d
    h = host.encode()
    with socket.create_connection((host, int(porta)), 10) as s:
        s.settimeout(10)
        s.sendall(pac(b"\0" + vi(763) + vi(len(h)) + h + struct.pack(">H", int(porta)) + b"\1") + pac(b"\0"))
        f = s.makefile("rb")

        def lvi():
            n = d = 0
            while True:
                b = f.read(1)
                if not b:
                    raise OSError("resposta cortada")
                n |= (b[0] & 127) << d
                d += 7
                if b[0] < 128:
                    return n

        lvi(), lvi()
        return json.loads(f.read(lvi()))["players"]["online"]


def espera(o_que, prazo, teste):
    fim = time.time() + prazo * LIMITE
    while time.time() < fim:
        if r := teste():
            return r
        time.sleep(PASSO)
    raise Falha(f"passou do prazo: {o_que}")


def vazio(minutos):
    """True se ninguem esta online. Nao conseguir perguntar conta como falha, nunca como vazio."""
    fim = time.time() + minutos * 60 * LIMITE
    while True:
        try:
            n = jogadores()
        except (OSError, ValueError, KeyError) as e:
            raise Falha(f"servidor ligado, mas nao respondeu quantos jogam: {type(e).__name__}")
        if n == 0:
            return True
        if time.time() >= fim:
            return False
        diz(f"{n} jogando, esperando")
        time.sleep(PASSO * 12)


def subiu(p):
    """Liga e espera o Done no log novo e a resposta do jogo."""
    p.energia("start")
    visto = [False]

    def pronto():
        e = p.estado()
        if e != "offline":
            visto[0] = True
        elif visto[0]:
            raise Falha("o servidor desligou sozinho ao iniciar")
        if e != "running" or b"Done (" not in p.le("logs/latest.log"):
            return False
        try:
            jogadores()
            return True
        except (OSError, ValueError, KeyError):
            return False

    espera("servidor iniciar", 900, pronto)


def desliga(p):
    p.energia("stop")
    espera("servidor desligar", 300, lambda: p.estado() == "offline")


def backup(p, versao):
    limite = p.pede("GET", "")["attributes"]["feature_limits"]["backups"]
    if not limite:
        raise Falha("o plano nao tem vaga de backup")
    todos = [b["attributes"] for b in p.pede("GET", "/backups?per_page=50")["data"]]
    if len(todos) >= limite:
        nossos = sorted((b for b in todos if b["name"].startswith("auto-") and not b["is_locked"]), key=lambda b: b["created_at"])
        if not nossos:
            raise Falha("vagas de backup cheias e nenhuma e nossa; apague um backup no painel")
        diz("apagando o backup automatico mais antigo:", nossos[0]["name"])
        p.pede("DELETE", f"/backups/{nossos[0]['uuid']}")
    nome = f"auto-antes-da-{versao}"
    b = p.pede("POST", "/backups", {"name": nome, "is_locked": False})["attributes"]["uuid"]

    def pronto():
        a = p.pede("GET", f"/backups/{b}")["attributes"]
        if a["completed_at"] and not a["is_successful"]:
            raise Falha("o painel disse que o backup falhou")
        return a["completed_at"] and (a["bytes"] or 1)

    tam = espera("backup", 1800, pronto)
    diz(f"backup {nome}: {tam / 1e6:.0f} MB")


def nosso(nome):
    return nome == "fabric-server.jar" or (nome.startswith(("mods/", "config/")) and ".." not in nome.split("/"))


def atualizar(p, a):
    with zipfile.ZipFile(a.zip) as z:
        novo = {i.filename: z.read(i) for i in z.infolist() if not i.is_dir() and i.filename != "server.properties"}
    if errado := [n for n in novo if not nosso(n)]:
        raise SystemExit(f"o zip tem arquivo fora de mods/ e config/: {errado[:5]}")
    hashes = {n: hashlib.sha256(d).hexdigest() for n, d in novo.items()}
    if p.estado() != "running":
        raise Falha("o servidor nao esta ligado; alguem pode ter desligado de proposito, entao nao mexi")

    raiz = p.lista("")
    if not {"mods", "config", "server.properties"} <= set(raiz):
        raise Falha("nao achei mods, config e server.properties na raiz do servidor")
    velho = json.loads(p.le(MANIFESTO))["arquivos"] if MANIFESTO in raiz else {}
    if any(not nosso(n) for n in velho):
        raise Falha("manifesto do servidor tem caminho estranho")
    mods = p.lista("mods")
    muda = [n for n in novo if velho.get(n) != hashes[n] or (n.startswith("mods/") and mods.get(n[5:], {}).get("size") != len(novo[n]))]
    if not velho and "fabric-server.jar" in raiz:
        muda = [n for n in muda if n != "fabric-server.jar"]  # o do host pode ser outro, e ja funciona
    sai = [n for n in velho if n not in novo]
    extra = sorted(n for n in mods if n.endswith(".jar") and f"mods/{n}" not in novo and f"mods/{n}" not in velho)
    diz(f"{len(muda)} arquivos para enviar, {len(sai)} para apagar" + ("" if velho else " (primeira vez, sem manifesto)"))
    for n in sai:
        diz("sai:", n)
    if extra:
        diz("aviso, jars no servidor que nao sao do pack (nao mexo):", ", ".join(extra))
    if a.dry_run:
        diz("dry-run, nada mudou")
        return "seco"
    if not muda and not sai:
        diz("o servidor ja esta nesta versao")
        return "igual"
    if not vazio(a.esperar):
        diz("tem gente jogando, fica para a proxima")
        return "ocupado"

    # tudo que demora e nao mexe no jogo vem antes de desligar
    partes, atual, tam = [], [], 0
    for n in sorted(muda, key=lambda n: -len(novo[n])):
        if atual and tam + len(novo[n]) > PARTE:
            partes.append(atual)
            atual, tam = [], 0
        atual.append(n)
        tam += len(novo[n]) + 500
    if atual:
        partes.append(atual)
    enviados, desligado, mexeu, volta = [], False, False, None
    novos_la = []
    try:
        for i, nomes in enumerate(partes, 1):
            b = io.BytesIO()
            with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
                for n in nomes:
                    z.writestr(n, novo[n])
            zipe = f"engrenagem-{a.versao}-{i}.zip"
            enviados.append(zipe)
            p.envia(zipe, b.getvalue())
            diz(f"enviado {zipe}: {len(b.getvalue()) / 1e6:.0f} MB")
        pastas = {n.rpartition("/")[0] for n in muda}
        la = {d: p.lista(d) for d in pastas}
        novos_la = [n for n in muda if n.rpartition("/")[2] not in la[n.rpartition("/")[0]]]
        if not vazio(0):
            diz("alguem entrou durante o envio, fica para a proxima")
            return "ocupado"
        desligado = True
        desliga(p)
        diz("servidor desligado")
        backup(p, a.versao)
        volta = p.pede("POST", "/files/compress", {"root": "/", "files": ["mods", "config"] + ([MANIFESTO] if velho else [])})["attributes"]["name"]
        mexeu = True
        for zipe in enviados:
            p.extrai(zipe)
        if sai:
            p.apaga(sai)
        la = p.lista("mods")
        if ruim := [n for n in novo if n.startswith("mods/") and la.get(n[5:], {}).get("size") != len(novo[n])]:
            raise Falha(f"mods com tamanho errado depois de extrair: {ruim[:5]}")
        p.escreve(MANIFESTO, json.dumps({"versao": a.versao, "arquivos": hashes}, indent=0).encode())
        subiu(p)
        diz(f"servidor no ar com a {a.versao}")
        return "atualizado"
    except Falha as e:
        diz("FALHOU:", e)
        if not desligado:
            raise
        try:
            if p.estado() != "offline":
                try:
                    desliga(p)
                except Falha:
                    diz("nao desligou sozinho, forcando")  # aqui o jogo novo travou ao iniciar, sem ninguem dentro
                    if not mexeu:
                        raise
                    p.energia("kill")
                    espera("servidor desligar", 60, lambda: p.estado() == "offline")
            if mexeu:
                diz("devolvendo os arquivos de antes")
                if novos_la:
                    p.apaga(novos_la)
                if not velho:
                    p.apaga([MANIFESTO])
                p.extrai(volta)
            subiu(p)
        except Falha as e2:
            volta_nome, volta = volta, None  # deixa o arquivo la para resolver a mao
            diz("NAO CONSEGUI VOLTAR:", e2)
            diz(f"olhe o painel. Mods e configs de antes: {volta_nome or 'nao mudaram'}")
            raise SystemExit(2)
        diz("servidor no ar de novo, na versao de antes")
        raise
    finally:
        try:
            if lixo := [f for f in enviados + [volta] if f and f in p.lista("")]:
                p.apaga(lixo)
        except Falha as e:
            diz("aviso, sobrou arquivo temporario na raiz:", e)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="acao", required=True)
    sub.add_parser("estado")
    at = sub.add_parser("atualizar")
    at.add_argument("zip")
    at.add_argument("versao")
    at.add_argument("--esperar", type=float, default=0)
    at.add_argument("--dry-run", action="store_true")
    at.add_argument("--saida")
    a = ap.parse_args()
    p = Painel()
    try:
        if a.acao == "estado":
            d = p.pede("GET", "")["attributes"]
            raiz = p.lista("")
            diz("estado:", p.estado(), "| vagas de backup:", d["feature_limits"]["backups"], "| usadas:", len(p.pede("GET", "/backups?per_page=50")["data"]))
            diz("versao:", json.loads(p.le(MANIFESTO))["versao"] if MANIFESTO in raiz else "sem manifesto", "| jars:", sum(n.endswith(".jar") for n in p.lista("mods")))
            diz("jogando agora:", jogadores())
            return 0
        r = atualizar(p, a)
        if a.saida:
            with open(a.saida, "a") as f:
                f.write(f"resultado={r}\n")
        return 75 if r == "ocupado" else 0
    except Falha as e:
        diz("erro:", e)
        return 1
    except OSError as e:
        diz("erro de rede:", type(e).__name__)
        return 1


if __name__ == "__main__":
    sys.exit(main())
