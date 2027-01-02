#!/usr/bin/env python3
"""Refaz mods/Tierify-*.jar a partir do original, conferindo o hash. Precisa do javac 17.

Nome: o Tierify renomeia o item antes do Zenith e esconde o nome e a cor de raridade do Zenith.
Ele pula itens com a tag "display"; aqui a checagem passa a ser a tag "affix_data", do Zenith.
Luck: o craft da erro acima de 26 de Luck e a reforja ignora o Luck. As contas passam para tools/tierify/Sorte.java.
"""
import hashlib, io, struct, subprocess, tempfile, urllib.request, zipfile
from pathlib import Path

NAME = "Tierify-FABRIC-1.20.1-1.2.0.jar"
URL = f"https://cdn.modrinth.com/data/k4TNt1mM/versions/7ear4nmy/{NAME}"
SHA512 = "3151a273561fa761154f7d44de8915acafde7c8a5f6bae6c27af0920422e4ae81989afca1dda668483872624df29d3ae69a808ed82951f47b75bea50be6f0f70"
CLIENTE = "elocindev/tierify/mixin/client/ItemStackClientMixin.class"
SORTEIO = "draylar/tiered/api/ModifierUtils.class"
SORTE = "elocindev/tierify/Sorte"
# so o que o javac precisa enxergar do jogo para compilar o Sorte.java
STUBS = {
    "net/minecraft/class_1657": "package net.minecraft; public class class_1657 { public native float method_7292(); }",
    "net/minecraft/class_1792": "package net.minecraft; public class class_1792 {}",
    "net/minecraft/class_2960": "package net.minecraft; public class class_2960 {}",
    "net/minecraft/class_4309": "package net.minecraft; public class class_4309 {}",
    "net/fabricmc/api/ModInitializer": "package net.fabricmc.api; public interface ModInitializer { void onInitialize(); }",
    "net/fabricmc/fabric/api/resource/SimpleSynchronousResourceReloadListener":
        "package net.fabricmc.fabric.api.resource; public interface SimpleSynchronousResourceReloadListener {}",
}
AQUI = Path(__file__).resolve().parent
utf8 = lambda s: b"\x01" + struct.pack(">H", len(s)) + s


def troca(b, velho, novo):
    if b.count(velho) != 1 or (len(velho) != len(novo) and velho[:1] != b"\x01"):
        raise SystemExit("classe diferente do esperado")
    return b.replace(velho, novo)


class Constantes:
    """Le a tabela de constantes de um .class e acrescenta metodos no fim dela."""
    TAMANHO = {3: 4, 4: 4, 5: 8, 6: 8, 7: 2, 8: 2, 9: 4, 10: 4, 11: 4, 12: 4, 15: 3, 16: 2, 17: 4, 18: 4, 19: 2, 20: 2}

    def __init__(self, b):
        self.b, self.itens, self.novas = b, {}, b""
        self.n, p, i = struct.unpack(">H", b[8:10])[0], 10, 1
        while i < self.n:
            t = b[p]
            tam = 2 + struct.unpack(">H", b[p + 1:p + 3])[0] if t == 1 else self.TAMANHO[t]
            self.itens[i] = (t, b[p + 1:p + 1 + tam])
            p += 1 + tam
            i += 2 if t in (5, 6) else 1
        self.fim = p

    def texto(self, i):
        return self.itens[i][1][2:].decode()

    def indice(self, nome, desc=None):
        """indice do metodo ou campo com este nome, em 2 bytes"""
        achados = []
        for i, (t, d) in self.itens.items():
            if t in (9, 10, 11):
                n, tipo = struct.unpack(">HH", self.itens[struct.unpack(">H", d[2:])[0]][1])
                if self.texto(n) == nome and desc in (None, self.texto(tipo)):
                    achados.append(i)
        if len(achados) != 1:
            raise SystemExit(f"{nome}: {len(achados)} na classe, esperava 1")
        return struct.pack(">H", achados[0])

    def metodo(self, classe, nome, desc):
        n = self.n
        self.novas += (utf8(classe.encode()) + b"\x07" + struct.pack(">H", n) + utf8(nome.encode()) + utf8(desc.encode())
                       + b"\x0c" + struct.pack(">HH", n + 2, n + 3) + b"\x0a" + struct.pack(">HH", n + 1, n + 4))
        self.n += 6
        return struct.pack(">H", n + 5)

    def classe(self, corpo):
        return self.b[:8] + struct.pack(">H", self.n) + self.b[10:self.fim] + self.novas + corpo


def sorteio(b):
    c = Constantes(b)
    luck, config, taxa = c.indice("method_7292"), c.indice("CONFIG"), c.indice("luckReforgeModifier")
    sorteia = c.indice("getRandomAttributeForQuality")
    peso = c.metodo(SORTE, "peso", "(IF)I")
    reforja = c.metodo(SORTE, "reforja", "(Ljava/util/List;Lnet/minecraft/class_1792;Lnet/minecraft/class_1657;)Lnet/minecraft/class_2960;")
    corpo = b[c.fim:]
    # (int) (peso * (1 - CONFIG.luckReforgeModifier * jogador.getLuck()))  ->  Sorte.peso(peso, jogador.getLuck())
    velho = b"\x86\x0c\xb2" + config + b"\xb4" + taxa + b"\x2a\xb6" + luck + b"\x6a\x66\x6a\x8b"
    corpo = troca(corpo, velho, (b"\x2a\xb6" + luck + b"\xb8" + peso).ljust(len(velho), b"\0"))
    # getRandomAttributeForQuality(qualidades, item, reforja)  ->  Sorte.reforja(qualidades, item, jogador)
    corpo = troca(corpo, b"\x1c\xb8" + sorteia, b"\x2a\xb8" + reforja)
    return c.classe(corpo)


def compila(jar):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        (d / "mod.jar").write_bytes(jar)
        for nome, fonte in STUBS.items():
            f = d / "stubs" / f"{nome}.java"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(fonte)
        subprocess.run(["javac", "--release", "17", "-proc:none", "-implicit:none", "-g:none", "-cp", d / "mod.jar",
                        "-sourcepath", d / "stubs", "-d", d / "out", AQUI / "tierify/Sorte.java"], check=True)
        return (d / "out" / f"{SORTE}.class").read_bytes()


if __name__ == "__main__":
    req = urllib.request.Request(URL, headers={"User-Agent": "packwiz-sync"})
    data = urllib.request.urlopen(req, timeout=60).read()
    if hashlib.sha512(data).hexdigest() != SHA512:
        raise SystemExit("hash errado")
    out = AQUI.parent / "mods" / NAME
    pronto = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as a, zipfile.ZipFile(pronto, "w", zipfile.ZIP_DEFLATED) as o:
        for i in a.infolist():
            b = a.read(i)
            if i.filename == CLIENTE:
                b = troca(b, utf8(b"display"), utf8(b"affix_data"))
            if i.filename == SORTEIO:
                b = sorteio(b)
            o.writestr(i, b)
        novo = zipfile.ZipInfo(f"{SORTE}.class")
        novo.compress_type = zipfile.ZIP_DEFLATED
        o.writestr(novo, compila(data))
    out.write_bytes(pronto.getvalue())
    print(out.name, "refeito")
