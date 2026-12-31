#!/usr/bin/env python3
"""Gera config/ftbquests/quests. Fonte das quests: edite aqui, nao no SNBT.
Quest: chave, x, y, titulo, texto, tarefas, recompensas, dependencias.
Tarefa/recompensa: "mod:item", "mod:item*8", "xp:50", "ok:texto", "adv:id", "mob:id*3", "dim:id", "struct:id"."""
import hashlib, json, re, shutil
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "config/ftbquests/quests"
NAME = re.search(r'^name = "(.*)"', (Path(__file__).parent.parent / "pack.toml").read_text(), re.M)[1]
s = lambda v: json.dumps(v, ensure_ascii=False)
qid = lambda k: f"{int(hashlib.sha256(k.encode()).hexdigest()[:16], 16) & 0x7FFFFFFFFFFFFFFF:016X}"

def entry(raw, key, reward):
    kind, _, rest = raw.partition(":")
    name, _, n = rest.partition("*")
    f = {"id": s(qid(key))}
    if kind == "xp":
        f |= {"type": s("xp"), "xp": name}
    elif kind == "ok":
        f |= {"type": s("checkmark"), "title": s(rest)}
    elif kind == "adv":
        f |= {"type": s("advancement"), "advancement": s(name), "criterion": s("")}
    elif kind == "mob":
        f |= {"type": s("kill"), "entity": s(name), "value": f"{n or 1}L"}
    elif kind == "dim":
        f |= {"type": s("dimension"), "dimension": s(name)}
    elif kind == "struct":
        f |= {"type": s("structure"), "structure": s(name)}
    else:
        f |= {"type": s("item"), "item": s(f"{kind}:{name}")}
        if n:
            f["count"] = n if reward else f"{n}L"
    return "{ " + ", ".join(f"{k}: {v}" for k, v in f.items()) + " }"

def quest(ch, q):
    key, x, y, title, text, tasks, rewards, deps = q
    k = f"{ch}/{key}"
    f = {"id": s(qid(k)), "title": s(title), "x": f"{float(x)}d", "y": f"{float(y)}d"}
    f["description"] = "[" + ", ".join(s(p) for p in text.split("\n")) + "]"
    if deps:
        f["dependencies"] = "[" + ", ".join(s(qid(d if "/" in d else f"{ch}/{d}")) for d in deps) + "]"
    f["tasks"] = "[\n" + "\n".join(entry(t, f"{k}/t{i}", False) for i, t in enumerate(tasks)) + "\n]"
    f["rewards"] = "[\n" + "\n".join(entry(r, f"{k}/r{i}", True) for i, r in enumerate(rewards)) + "\n]"
    return "{\n" + "\n".join(f"{a}: {b}" for a, b in f.items()) + "\n}"

CH = {}
CH["comeco"] = ("Começo e Armazenamento", "minecraft:chest", [
 ("oi", 0, 0, "Bem-vindos!", "Abra o inventário: a lista à direita é o EMI, com todas as receitas.\nR mostra como fazer um item, U mostra onde ele é usado.\nCada aba deste livro é um assunto. Dá para seguir na ordem que quiser.\nJ abre este livro.", ["ok:Entendi"], ["minecraft:bread*8", "minecraft:torch*16"], []),
 ("ferro", 2, 0, "Primeiro ferro", "Quase tudo aqui começa com ferro e cobre. Guarde estanho e chumbo também.", ["minecraft:iron_ingot*16", "minecraft:copper_ingot*16"], ["xp:50"], ["oi"]),
 ("mochila", 2, -2, "Mochila", "A Standard Backpack abre com o botão direito. Vestida nas costas, abre com B.\nEla aceita upgrades de tamanho, coleta automática, ímã e bancada.", ["travelersbackpack:standard"], ["travelersbackpack:blank_upgrade*2", "xp:50"], ["oi"]),
 ("mochila2", 4, -2, "Mochila maior", "De 27 para 45 espaços, e o que está dentro fica.\nNa bancada de ferraria: couro, mochila e Iron Tier Upgrade, nessa ordem.\nDepois vêm ouro, diamante e netherite.", ["travelersbackpack:iron_tier_upgrade"], ["xp:80"], ["mochila", "ferro"]),
 ("ima", 6, -2, "Ímã", "Puxa os itens do chão para a mochila.", ["travelersbackpack:magnet_upgrade"], ["xp:80"], ["mochila2"]),
 ("bau", 4, 0, "Baú com upgrade", "Faça o Blank Chest Upgrade e depois o de cobre.\nAgache e clique com o direito em um baú já colocado: ele cresce e mantém os itens.\nBaú duplo se separa: faça uma metade de cada vez.", ["ironchests:copper_chest_upgrade"], ["ironchests:blank_chest_upgrade*2", "xp:50"], ["ferro"]),
 ("bau2", 6, 0, "Baú de ferro", "Os próximos níveis são ferro, ouro, diamante e obsidiana.", ["ironchests:iron_chest_upgrade"], ["xp:80"], ["bau"]),
 ("gaveta", 4, 2, "Gavetas", "Uma gaveta guarda muito de um item só. É perfeita para cobblestone e minério.\nClique com o botão direito para guardar e com o esquerdo para tirar.", ["storagedrawers:oak_full_drawers_1"], ["xp:50"], ["ferro"]),
 ("gaveta2", 6, 2, "Gaveta turbinada", "Os Storage Upgrades multiplicam a capacidade. O de cobre custa só 2 lingotes e um template.", ["storagedrawers:copper_storage_upgrade"], ["storagedrawers:upgrade_template*2", "xp:50"], ["gaveta"]),
 ("controle", 8, 2, "Drawer Controller", "Junta várias gavetas encostadas em um ponto só. Mais tarde, o AE2 consegue ler tudo por ele.", ["storagedrawers:controller"], ["xp:120"], ["gaveta2"]),
 ("waystone", 2, 2, "Waystone", "Ative waystones pelo mundo e viaje entre elas pagando 1 nível.\nVilas costumam ter uma. Dá para fazer a sua também.", ["ok:Ativei uma waystone"], ["minecraft:ender_pearl*2", "xp:50"], ["oi"]),
 ("veio", 0, 2, "Vein Mining", "O encantamento Vein Mining quebra o veio inteiro, ou a árvore inteira.\nFique em pé: agachado, quebra um bloco só.", ["ok:Entendi"], ["xp:30"], ["oi"]),
 ("morte", 0, -2, "Morreu?", "Seus itens ficam em um túmulo no lugar da morte. Volte lá e pegue de volta.", ["ok:Entendi"], ["minecraft:cooked_beef*8"], ["oi"]),
])
CH["techreborn"] = ("Tech Reborn", "techreborn:industrial_grinder", [
 ("treetap", 0, 0, "Seringueira", "Procure a Rubber Tree. Use o treetap nos pontos de resina do tronco para tirar sap.\nPlante algumas perto da base.", ["techreborn:treetap", "techreborn:sap*8"], ["techreborn:rubber_sapling*2", "xp:50"], []),
 ("borracha", 2, 0, "Borracha e cabos", "Asse o sap para virar borracha. Ela isola os cabos de cobre.", ["techreborn:rubber*6", "techreborn:insulated_copper_cable*3"], ["xp:50"], ["treetap"]),
 ("refinado", 2, 2, "Ferro refinado", "Asse o lingote de ferro mais uma vez. É a base das primeiras máquinas.", ["techreborn:refined_iron_ingot*8"], ["xp:50"], []),
 ("circuito", 4, 0, "Circuito eletrônico", "Você vai precisar de muitos.", ["techreborn:electronic_circuit"], ["minecraft:redstone*16", "xp:50"], ["borracha", "refinado"]),
 ("frame", 4, 2, "Machine Frame", "Oito ferros refinados. O corpo de toda máquina básica.", ["techreborn:basic_machine_frame"], ["xp:50"], ["refinado"]),
 ("gerador", 6, 2, "Primeira energia", "O Solid Fuel Generator queima carvão.\nQuem preferir pode começar pelo Furnator, do Powah.", ["techreborn:solid_fuel_generator"], ["minecraft:coal*16", "xp:80"], ["frame", "circuito"]),
 ("grinder", 8, 1, "Grinder", "Um bloco de minério vira 2 brutos. Minere com Toque Suave para levar o bloco inteiro.", ["techreborn:grinder"], ["xp:100"], ["gerador"]),
 ("forno", 8, 3, "Fornalha elétrica", "Assa sem gastar carvão.", ["techreborn:electric_furnace"], ["xp:80"], ["gerador"]),
 ("extrator", 8, -1, "Extractor", "Rende 3 borrachas por sap, contra 1 da fornalha.", ["techreborn:extractor"], ["xp:80"], ["gerador"]),
 ("liga", 10, 2, "Alloy Smelter", "Mistura metais. Cobre com estanho vira bronze.", ["techreborn:alloy_smelter", "techreborn:bronze_ingot*4"], ["xp:100"], ["grinder", "forno"]),
 ("wrench", 10, 4, "Wrench", "Agachado, ela desmonta máquinas sem perder nada.", ["techreborn:wrench"], ["xp:50"], ["liga"]),
 ("bateria", 6, 4, "Guardar energia", "O Low Voltage SU segura a sobra do gerador.", ["techreborn:low_voltage_su"], ["xp:80"], ["gerador"]),
 ("drill", 6, -2, "Furadeira", "Carregue na bateria ou em uma máquina de carga e saia minerando.", ["techreborn:basic_drill"], ["xp:80"], ["circuito"]),
 ("adv", 12, 2, "Circuito avançado", "Abre o segundo nível de máquinas.", ["techreborn:advanced_circuit*4", "techreborn:advanced_machine_frame"], ["xp:150"], ["liga"]),
 ("ibf", 14, 1, "Industrial Blast Furnace", "É um multibloco. Abra a máquina e aperte o H: ele mostra no mundo onde vai cada bloco.\nFaz aço, titânio e tungstênio, conforme o calor.", ["techreborn:industrial_blast_furnace"], ["xp:250"], ["adv"]),
 ("igrind", 14, 3, "Industrial Grinder", "Outro multibloco. Mói minério e ainda solta subprodutos.", ["techreborn:industrial_grinder"], ["xp:250"], ["adv"]),
 ("auto", 12, 4, "Auto Crafting Table", "Monta sozinha uma receita fixa. Boa antes do autocraft do AE2.", ["techreborn:auto_crafting_table"], ["xp:100"], ["adv"]),
 ("quantum", 16, 0, "Quantum Suit", "O peitoral voa. Mas voar gasta muita energia, então leve bateria.", ["techreborn:quantum_chestplate"], ["xp:500"], ["ibf"]),
 ("fusao", 16, 2, "Fusão", "O reator de fusão é o topo da energia do Tech Reborn.", ["techreborn:fusion_control_computer"], ["xp:1000"], ["ibf", "igrind"]),
])
CH["powah"] = ("Powah", "powah:reactor_starter", [
 ("pasta", 0, 0, "Dielectric Paste", "Carvão, argila e lava. É a cola de tudo no Powah.", ["powah:dielectric_paste*8"], ["minecraft:clay_ball*8", "xp:30"], []),
 ("casing", 2, 0, "Dielectric Casing", "O corpo das máquinas.", ["powah:dielectric_casing"], ["xp:50"], ["pasta"]),
 ("furnator", 4, -1, "Furnator", "Gera energia com carvão.\nA energia do Powah também alimenta o Tech Reborn e o AE2.", ["powah:furnator_starter"], ["minecraft:coal*16", "xp:80"], ["casing"]),
 ("magmator", 4, 1, "Magmator", "Gera energia com lava.", ["powah:magmator_starter"], ["xp:80"], ["casing"]),
 ("solar", 4, 3, "Painel solar", "Pouca energia, mas de graça. Precisa ver o céu.", ["powah:solar_panel_starter"], ["xp:80"], ["casing"]),
 ("cabo", 6, 0, "Cabos e célula", "O cabo leva a energia e a Energy Cell guarda.", ["powah:energy_cable_starter*4", "powah:energy_cell_starter"], ["xp:80"], ["furnator"]),
 ("orb", 8, 0, "Energizing Orb", "Ligue o Energizing Rod no orb com a wrench do Powah e dê energia para o rod.\nColoque ferro e ouro no orb para fazer Energized Steel.", ["powah:energizing_orb", "powah:energizing_rod_starter", "powah:steel_energized"], ["xp:150"], ["cabo"]),
 ("blazing", 10, -1, "Cristal Blazing", "Blaze powder energizado.", ["powah:crystal_blazing"], ["xp:150"], ["orb"]),
 ("niotic", 12, -1, "Cristal Niotic", "Diamante energizado.", ["powah:crystal_niotic"], ["xp:200"], ["blazing"]),
 ("reator", 10, 1, "Reator", "Com 36 blocos de reator na mão, coloque um em uma área livre de 3x3 com 4 de altura. Ele se monta sozinho.\nEle usa uraninite. Controle a temperatura com água.", ["powah:uraninite*8", "powah:reactor_starter*36"], ["xp:400"], ["orb"]),
 ("player", 12, 1, "Energia sem fio", "O Player Transmitter carrega o que está no seu inventário, de longe.", ["powah:player_transmitter_starter"], ["xp:250"], ["reator"]),
 ("gate", 10, 3, "Ender Gate", "Manda energia para outro lugar sem cabo.", ["powah:ender_gate_starter"], ["xp:200"], ["orb"]),
])
CH["create"] = ("Create", "create:cogwheel", [
 ("liga", 0, 0, "Andesite Alloy", "Andesito com pepita de ferro ou de zinco. É a base de tudo no Create.\nO minério de zinco só aparece em área nova do mapa, abaixo da altura 70.", ["create:andesite_alloy*16"], ["minecraft:andesite*16", "xp:50"], []),
 ("ponder", 0, 2, "Não sabe usar?", "Passe o mouse em um item do Create e segure W: abre uma animação mostrando como ele funciona.", ["ok:Entendi"], ["xp:30"], []),
 ("roda", 2, 0, "Primeira rotação", "O Create gira em vez de usar cabo. A roda de água gira com água corrente encostada nela.\nShafts e cogwheels levam o giro até as máquinas.", ["create:water_wheel", "create:shaft*8", "create:cogwheel*4"], ["create:andesite_alloy*8", "xp:80"], ["liga"]),
 ("goggles", 2, 2, "Óculos de engenheiro", "Com eles no rosto, olhe para uma máquina e veja a velocidade e quanto stress ela usa.\nSe o stress passar do limite, tudo para.", ["create:goggles"], ["xp:50"], ["liga"]),
 ("prensa", 4, 0, "Mechanical Press", "Transforma lingote em chapa. O item pode ficar no chão, em um Depot ou em uma esteira.", ["create:mechanical_press", "create:depot"], ["xp:80"], ["roda"]),
 ("mixer", 4, 2, "Mechanical Mixer", "Mistura itens e líquidos em um Basin.", ["create:mechanical_mixer", "create:basin"], ["xp:80"], ["roda"]),
 ("energia", 4, -2, "Giro vira energia", "O Alternator transforma rotação em energia, que serve para o Powah e o resto das máquinas.\nO Electric Motor faz o contrário.", ["createaddition:alternator"], ["xp:120"], ["roda"]),
 ("burner", 6, 2, "Blaze Burner", "Clique com o Empty Blaze Burner em um blaze para prender ele. Com combustível, ele esquenta o Basin.", ["create:blaze_burner"], ["xp:120"], ["mixer"]),
 ("latao", 8, 1, "Latão", "Cobre e zinco no mixer, com um Blaze Burner aceso embaixo do Basin.\nO latão do Tech Reborn também serve.", ["create:brass_ingot*8"], ["xp:120"], ["burner", "prensa"]),
 ("precisao", 10, 0, "Precision Mechanism", "É montado em etapas, na linha de montagem. Veja a sequência no EMI.", ["create:precision_mechanism"], ["xp:250"], ["latao"]),
 ("trem", 10, 2, "Trem", "Coloque trilhos e uma Train Station, e monte o trem por ela.", ["create:track*32", "create:track_station"], ["xp:250"], ["latao"]),
])
CH["ae2"] = ("Applied Energistics 2", "ae2:controller", [
 ("certus", 0, 0, "Certus Quartz", "Meteoritos têm certus e as prensas do Inscriber.\nCarregue uma bússola no Charger para achar o mais próximo.", ["ae2:charger", "ae2:meteorite_compass"], ["xp:80"], []),
 ("carregado", 2, 0, "Certus carregado", "Coloque certus no Charger com energia.", ["ae2:charged_certus_quartz_crystal*4"], ["xp:50"], ["certus"]),
 ("fluix", 4, 0, "Fluix", "Jogue na água, juntos: certus carregado, redstone e quartzo do Nether.", ["ae2:fluix_crystal*8"], ["minecraft:quartz*8", "xp:80"], ["carregado"]),
 ("prensas", 2, 2, "As quatro prensas", "Ficam no centro dos meteoritos.", ["ae2:logic_processor_press", "ae2:calculation_processor_press", "ae2:engineering_processor_press", "ae2:silicon_press"], ["xp:200"], ["certus"]),
 ("inscriber", 4, 2, "Inscriber", "Faz os processadores. Quatro em linha já dão conta do começo.", ["ae2:inscriber", "ae2:logic_processor*4"], ["ae2:silicon*8", "xp:100"], ["prensas"]),
 ("rede", 6, 1, "Sua primeira rede", "Energy Acceptor recebe a energia, Drive segura as células e o terminal mostra tudo.\nSem controller, a rede funciona com até 8 canais.", ["ae2:energy_acceptor", "ae2:drive", "ae2:item_storage_cell_1k", "ae2:crafting_terminal"], ["ae2:fluix_glass_cable*8", "xp:250"], ["fluix", "inscriber"]),
 ("bus", 8, -1, "Baús na rede", "Encoste um Storage Bus no Drawer Controller ou em um baú.\nTudo o que está lá aparece no terminal.", ["ae2:storage_bus"], ["xp:100"], ["rede"]),
 ("controller", 8, 1, "ME Controller", "Cada face do controller dá 32 canais em cabo denso.", ["ae2:controller"], ["xp:200"], ["rede"]),
 ("autocraft", 10, 1, "Autocraft", "Grave a receita em um Blank Pattern, coloque no Pattern Provider e encoste um Molecular Assembler.\nO Crafting Storage faz o papel de processador da rede.", ["ae2:pattern_provider", "ae2:molecular_assembler", "ae2:1k_crafting_storage", "ae2:pattern_encoding_terminal"], ["ae2:blank_pattern*8", "xp:300"], ["controller"]),
 ("maquina", 12, 0, "Autocraft com máquinas", "Encoste o Pattern Provider em uma máquina do Tech Reborn e use um processing pattern.\nO resultado precisa voltar para a rede. Um Import Bus resolve.", ["ok:Automatizei uma máquina"], ["xp:300"], ["autocraft"]),
 ("requester", 12, 2, "ME Requester", "Mantém um estoque mínimo e manda fabricar sozinho quando falta.", ["merequester:requester"], ["xp:250"], ["autocraft"]),
 ("wireless", 10, -1, "Terminal sem fio", "Acesse a rede de qualquer lugar perto de um Wireless Access Point.", ["ae2:wireless_crafting_terminal", "ae2:wireless_access_point"], ["xp:250"], ["controller"]),
 ("64k", 10, 3, "Célula de 64k", "Espaço não é mais problema.", ["ae2:item_storage_cell_64k"], ["xp:400"], ["controller"]),
])
CH["magia"] = ("Encantamentos e Trims", "minecraft:enchanting_table", [
 ("mesa", 0, 0, "Mesa nova", "A mesa usa três números: Eterna é o nível, Quanta é a variação e Arcana é a raridade.\nCada estante muda um deles. Passe o mouse na estante para ver.", ["minecraft:enchanting_table"], ["minecraft:lapis_lazuli*16", "xp:80"], []),
 ("hell", 2, -1, "Hellshelf", "Estante do Nether.", ["zenith:hellshelf*4"], ["xp:150"], ["mesa"]),
 ("sea", 2, 1, "Seashelf", "Estante do oceano.", ["zenith:seashelf*4"], ["xp:150"], ["mesa"]),
 ("infusao", 4, 0, "Infusão", "Alguns itens são feitos na própria mesa, com os números certos.\nO EMI mostra quais números cada receita pede.", ["zenith:infused_hellshelf"], ["xp:250"], ["hell", "sea"]),
 ("biblioteca", 6, 0, "Biblioteca", "Guarda livros encantados e devolve no nível que você quiser.", ["zenith:library"], ["xp:300"], ["infusao"]),
 ("trim", 0, 3, "Armor trim com efeito", "Aqui o material do trim dá bônus. Ferro acelera a mineração, redstone a corrida e ouro acalma piglins.\nPasse o mouse na armadura para ver o efeito.", ["adv:minecraft:adventure/trim_with_any_armor_pattern"], ["xp:150"], []),
 ("trim2", 2, 3, "Coleção de trims", "Junte moldes de estruturas diferentes. O More Armor Trims adiciona vários.", ["adv:minecraft:adventure/trim_with_all_exclusive_armor_patterns"], ["xp:1000"], ["trim"]),
])
CH["aventura"] = ("Exploração e Bosses", "minecraft:filled_map", [
 ("bau", 0, 0, "Baú de cada um", "Baús de estrutura são individuais. Os dois podem abrir o mesmo baú e pegar o próprio loot.", ["ok:Entendi"], ["xp:30"], []),
 ("mina", 2, -1, "Dungeon de zumbi", "As dungeons foram refeitas e estão bem maiores.", ["struct:betterdungeons:zombie_dungeon"], ["minecraft:golden_apple", "xp:150"], ["bau"]),
 ("donjon", 6, 1, "Donjon", "Fica no Nether, em florestas carmesim. Vá em dupla.", ["struct:nova_structures:donjon"], ["minecraft:golden_apple", "xp:300"], ["nether"]),
 ("manor", 2, 1, "Mansão dos illagers", "Aparece em florestas escuras. Leve arco e escudo.", ["struct:nova_structures:illager_manor"], ["minecraft:emerald*8", "xp:300"], ["bau"]),
 ("gigante", 0, 1, "Estruturas gigantes", "Castelos, navios, fortes e torres enormes, cheios de mobs e de baús.\nLeve comida, blocos e uma cama. Vá em dupla.", ["ok:Conquistei uma"], ["minecraft:golden_apple", "xp:300"], ["bau"]),
 ("artefato", 8, 0, "Artefatos", "Itens raros de vestir, cada um com um poder. Estão em baús e em acampamentos embaixo da terra.\nCuidado: alguns baús são mimics.\nAs Digging Claws mineram mais rápido e o Golden Hook dá mais XP. Clique com o direito para vestir.", ["ok:Achei um artefato"], ["xp:200"], []),
 ("afixo", 0, 3, "Itens com afixo", "Alguns mobs e baús dão equipamento com raridade e bônus.\nO que não servir vai para a Salvaging Table e vira material.", ["zenith:gem_dust", "zenith:salvaging_table"], ["xp:150"], []),
 ("gema", 2, 3, "Gemas", "Gemas entram em sockets do equipamento. Junte duas iguais na Gem Cutting Table para melhorar.", ["zenith:gem_cutting_table"], ["xp:150"], ["afixo"]),
 ("boss", 4, 3, "Chefes errantes", "De vez em quando um chefe aparece na superfície, com aviso na tela e brilhando.\nEle larga um item com afixo. Só enfrente se estiver bem equipado.", ["ok:Derrotei um chefe"], ["zenith:gem_dust*4", "xp:300"], ["afixo"]),
 ("reforja", 6, 3, "Reforja", "Troca os bônus do item por outros, gastando material e níveis.", ["zenith:simple_reforging_table"], ["xp:200"], ["gema"]),
 ("nether", 4, -1, "Nether", "Precisa de quartzo para o AE2 e de blaze para o resto.", ["dim:minecraft:the_nether"], ["xp:100"], ["mina"]),
 ("olhos", 6, -1, "Doze olhos", "O olho de ender comum não abre mais o portal. São 16 olhos especiais e o portal pede 12 diferentes.\nBaús: templo do deserto, templo da selva, porão do iglu, posto de saqueadores, tesouro enterrado, mina, mansão, fortaleza e bastião do Nether.\nMobs: Wither, guardião ancião, evoker, bruxa e cavalo esqueleto.\nOutros: um clérigo mestre vende, um se faz com corais e conduíte, e um pode vir ao encantar.\nJogue qualquer um deles para achar o portal.", ["ok:Juntei os 12"], ["xp:500"], ["nether"]),
 ("dragao", 8, -1, "The End", "Mate o dragão.\nNo centro da ilha tem uma torre: ele só aparece quando alguém chega perto dela.", ["adv:minecraft:end/kill_dragon"], ["xp:1000"], ["olhos"]),
])

def check(ids):
    """Confere se todo item citado existe nos jars (ids = conjunto mod:item)."""
    return sorted({f"{r.split('*')[0]}" for _, _, qs in CH.values() for q in qs for r in q[5] + q[6]
                   if r.split(":")[0] not in ("xp", "ok", "adv", "mob", "dim", "struct")} - ids)

if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    (OUT / "chapters").mkdir(parents=True)
    (OUT / "reward_tables").mkdir()
    (OUT / "chapter_groups.snbt").write_text("{\n\tchapter_groups: [ ]\n}\n")
    (OUT / "data.snbt").write_text('{\n\tdefault_autoclaim_rewards: "disabled"\n\tdefault_consume_items: false\n\tdefault_quest_shape: "circle"\n\tdefault_reward_team: false\n\tdetection_delay: 20\n\tdrop_book_on_death: false\n\tdrop_loot_crates: false\n\tgrid_scale: 0.5d\n\tpause_game: false\n\tprogression_mode: "flexible"\n\ttitle: "' + NAME + '"\n\tversion: 13\n}\n')
    for i, (name, (title, icon, qs)) in enumerate(CH.items()):
        body = "\n".join(quest(name, q) for q in qs)
        (OUT / f"chapters/{name}.snbt").write_text(
            f'{{\ndefault_quest_shape: ""\nfilename: {s(name)}\ngroup: ""\nicon: {s(icon)}\nid: {s(qid(name))}\norder_index: {i}\nquest_links: [ ]\nquests: [\n{body}\n]\ntitle: {s(title)}\n}}\n')
    print({n: len(c[2]) for n, c in CH.items()}, sum(len(c[2]) for c in CH.values()))
