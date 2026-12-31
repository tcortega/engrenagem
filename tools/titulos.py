#!/usr/bin/env python3
"""Gera as imagens de titulo do livro de quests. Rode so quando mudar uma [[faixa]] nos toml.

uv run --with pillow tools/titulos.py <Jersey15-Regular.ttf>
A fonte e a Jersey 15 (licenca OFL): https://github.com/google/fonts/tree/main/ofl/jersey15
A Pixelify Sans, usada antes, desenha o 5 igual ao S e o c cedilha parecido com g.
"""
import sys, tomllib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
FORA = RAIZ / "config/paxi/resourcepacks/ajustes/assets/engrenagem/textures/quests"


def faixa(texto, cor, fonte):
    """Letra em pixel com sombra, ampliada 3x sem borrar."""
    f = ImageFont.truetype(fonte, 27)  # 1350 unidades com grade de 50: no 27 cada pixel da fonte vale um da imagem
    topo, base = f.getbbox("Ã")[1], f.getbbox("ç")[3]
    x0, _, x1, _ = f.getbbox(texto)
    img = Image.new("RGBA", (x1 - x0 + 4, base - topo + 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    d.text((2 - x0 + 1, 1 - topo), texto, font=f, fill=(20, 20, 24, 255))
    d.text((2 - x0, -topo), texto, font=f, fill=cor)
    return img.resize((img.width * 3, img.height * 3), Image.NEAREST)


livro = tomllib.loads((RAIZ / "tools/quests/livro.toml").read_text())
FORA.mkdir(parents=True, exist_ok=True)
feitas = set()
for g in livro["grupo"]:
    for aba in g["abas"]:
        arq = RAIZ / f"tools/quests/{aba}.toml"
        for t in tomllib.loads(arq.read_text()).get("faixa", []) if arq.exists() else []:
            faixa(t["texto"], t.get("cor", g["cor"]), sys.argv[1]).save(FORA / f"{t['arquivo']}.png", optimize=True)
            feitas.add(t["arquivo"])
for velho in FORA.glob("*.png"):
    if velho.stem not in feitas:
        velho.unlink()
print(len(feitas), "titulos")
