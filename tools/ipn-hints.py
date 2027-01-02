#!/usr/bin/env python3
"""Telas de maquina nao sao bau: python3 -I tools/ipn-hints.py <pasta com os jars>

Sem isto o Inventory Profiles Next mostra os botoes de organizar por cima das maquinas
e o clique do meio mexe nos slots delas. Nessas telas ele so organiza o inventario do jogador.
Na mochila os botoes de mover ficavam em cima do botao de equipar e roubavam o clique.
"""
import json, pathlib, re, sys, zipfile

OUT = pathlib.Path(__file__).resolve().parent.parent / "config/inventoryprofilesnext/integrationHints"
SCREENS = {
    "techreborn": ("TechReborn-", r"techreborn/client/gui/Gui\w+|techreborn/client/screen/\w+"),
    "reborncore": ("RebornCore-", r"reborncore/client/gui/Gui\w+"),
    "powah": ("Powah-", r"owmii/powah/(client/screen/container|lib/client/screen/container)/\w+Screen\w*"),
    "zenith": ("zenith_renewed-", r"dev/shadowsoffire/apotheosis/\w+/(\w+/)*\w*Screen"),
    "create": ("create-fabric-", r"com/simibubi/create/content/(?:\w+/)+(?:Blueprint|Toolbox|FactoryPanelSetItem|AttributeFilter|Filter|PackageFilter|PackagePort|"
               r"RedstoneRequester|StockKeeperCategory|StockKeeperRequest|LinkedController|Schematicannon|SchematicTable|Schedule)Screen"),
    "tierify": ("Tierify-", r"elocindev/tierify/screen/client/\w+Screen"),
    "fwaystones": ("wraith-waystones-", r"wraith/fwaystones/screen/\w+Screen"),
    "sawmill": ("sawmill-", r"net/mehvahdjukaar/sawmill/SawmillScreen"),
    "travelersbackpack": ("travelersbackpack-", r"com/tiviacz/travelersbackpack/client/screens/\w+Screen"),
}
# telas sem inventario nenhum: nenhum botao do IPN
SEM_INVENTARIO = ("fwaystones",)
# a mochila e bau de verdade e ja tem botoes de organizar. O IPN 1.10.20 ignora o "hide" nos botoes dele,
# so a posicao funciona: os de mover vao para a esquerda dos botoes da mochila (12 px cada, contando os 3
# que o "..." abre) e os de organizar saem da tela. O clique do meio continua organizando.
FORA = {"horizontalOffset": 5000}
MOCHILA = {"buttonHints": {"MOVE_TO_CONTAINER": {"horizontalOffset": 49}, "MOVE_TO_PLAYER": {"horizontalOffset": 61},
                           "SORT": FORA, "SORT_COLUMNS": FORA, "SORT_ROWS": FORA}}
HINT = {"playerSideOnly": True, "buttonHints": {b: {"hide": True} for b in
        ("CONTINUOUS_CRAFTING", "MOVE_TO_CONTAINER", "MOVE_TO_PLAYER")}}

OUT.mkdir(parents=True, exist_ok=True)
for name, (prefix, pattern) in SCREENS.items():
    jar = next(p for p in pathlib.Path(sys.argv[1]).glob("*.jar") if p.name.lower().startswith(prefix.lower()))
    found = sorted(m[1].replace("/", ".") for n in zipfile.ZipFile(jar).namelist()
                   if (m := re.fullmatch(f"({pattern})\\.class", n)))
    assert found, name
    (OUT / f"{name}.json").write_text(json.dumps({c: {"ignore": True} if name in SEM_INVENTARIO else MOCHILA if name == "travelersbackpack" else HINT for c in found}, indent=2) + "\n")
    print(name, len(found), "telas")
