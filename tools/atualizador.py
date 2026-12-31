"""Os dois jars do atualizador (packwiz, MIT), com versao e hash fixos. Usado por site.py e instancia-prism.py."""
import hashlib, urllib.request
from pathlib import Path

LINK = "https://tcortega.github.io/engrenagem/pack.toml"
BASE = "https://github.com/packwiz"
JARS = {
    "packwiz-installer-bootstrap.jar": (f"{BASE}/packwiz-installer-bootstrap/releases/download/v0.0.3/packwiz-installer-bootstrap.jar",
                                        "a8fbb24dc604278e97f4688e82d3d91a318b98efc08d5dbfcbcbcab6443d116c"),
    "packwiz-installer.jar": (f"{BASE}/packwiz-installer/releases/download/v0.5.14/packwiz-installer.jar",
                              "c9f646908d340d84773948a9a7d98bc1dae250d35e1016dc6e2b8459760b5598"),
}
CACHE = Path(__file__).resolve().parent.parent / "dist/atualizador"


def comando(link):
    return f'"$INST_JAVA" -jar packwiz-installer-bootstrap.jar --bootstrap-no-update {link}'


def jars():
    CACHE.mkdir(parents=True, exist_ok=True)
    for nome, (url, sha) in JARS.items():
        f = CACHE / nome
        if not f.exists():
            f.write_bytes(urllib.request.urlopen(url, timeout=60).read())
        if hashlib.sha256(f.read_bytes()).hexdigest() != sha:
            f.unlink()
            raise SystemExit(f"hash errado: {nome}")
        yield f
