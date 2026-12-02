"""Apply the Mistlantern display vocabulary without changing game identifiers."""

from pathlib import Path
import re


GAME = Path(__file__).resolve().parents[2] / "ro-survivors-frontend-2026-12-02"

# Long display names come first. Short identifier-like words are replaced only
# when they stand alone as a display string.
PLACE_NAMES = {
    "Campos de Prontera": "Prados de la Espiga Dorada",
    "Prontera Fields": "Goldreed Meadows",
    "Prontera Field": "Goldreed Meadows",
    "普隆德拉原野": "金穗草原",
    "Alcantarillas de Prontera": "Esclusa de Limo",
    "Alcantarilla de Prontera": "Esclusa de Limo",
    "Prontera Sewers": "Siltgate Sluice",
    "Prontera Sewer": "Siltgate Sluice",
    "普隆德拉地下水道": "泥閘水道",
    "Castillo de Prontera": "Fortaleza de Pedernal",
    "Prontera Castle": "Flintward Keep",
    "普隆德拉城": "燧石城堡",
    "Plaza de la fuente": "Patio de los faroles",
    "Fountain plaza": "Lanterncourt",
    "Fountain Plaza": "Lanterncourt",
    "噴泉廣場": "燈火中庭",
    "Campos de Geffen": "Lomas del Viento de Plata",
    "Geffen Field": "Silverwind Downs",
    "吉芬原野": "銀風丘原",
    "Isla de Byalan": "Calzada del Vidriomar",
    "Byalan Island": "Glasswater Causeway",
    "柏伊亞嵐島": "玻潮堤道",
    "Bosque de Payon": "Bosque del Helecho Plumoso",
    "Payon Forest": "Featherfern Reach",
    "斐揚森林": "羽蕨森林",
    "Cueva de Payon": "Cavernas de Vidrio Hueco",
    "Payon Cave": "Hollowglass Caverns",
    "斐揚洞穴": "空晶洞窟",
    "Barco Hundido": "Pecio de Marea Hueca",
    "Barco hundido": "Pecio de Marea Hueca",
    "Sunken Ship": "Galehollow Wreck",
    "Shipwreck": "Galehollow Wreck",
    "失事輪": "風穴沉船",
    "哥布靈營地": "鉤棘營地",
    "哥布靈王座": "荊冠王座",
    "Goblin Camp": "Bramblehook Encampment",
    "Goblin Throne": "The Briar Crown",
    "Campamento Goblin": "Campamento Zarzagarfio",
    "Trono Goblin": "La Corona de Zarzas",
    "夢羅克金字塔": "黃砂陵塔",
    "Morroc Pyramid": "Sunglass Tomb",
    "Pirámide de Morroc": "Tumba de Pavesa",
    "Endless Tower": "The Umbral Stair",
    "無盡之塔": "暮影高階",
    "無盡塔": "暮影高階",
    "普隆德拉": "微光渡口",
    "吉芬": "銀風丘",
    "卡普拉": "巡燈",
    "Kafra Points": "Lantern Marks",
    "Puntos Kafra": "Marcas de farol",
    "Pontos Kafra": "Marcas de lanterna",
    "Kafra Presets": "Lantern Presets",
    "Desafío de Ms008": "Desafío de la Tejedora",
}
EXACT_NAMES = {
    "Prontera": "Glimmerford",
    "Geffen": "Silverwind",
    "Payon": "Featherfern",
    "Byalan": "Glasswater",
    "Louyang": "Mothlight",
    "Morroc": "Sunglass",
    "Mastering": "Amberhorn",
    "Poring": "Mossbell",
    "Drops": "Honeybell",
    "Poporing": "Bramblebell",
    "Lunatic": "Moonhare",
    "Golden Thief Bug": "Brassback",
    "Drake": "Captain Gale",
    "Kraken": "Gloam Leviathan",
    "Eddga": "Embertusk",
    "Moonlight Flower": "Birchmoon",
    "High Orc": "Ironbark Chief",
    "Kobold Leader": "Thistleband Chief",
    "Goblin King": "Briar Crown",
    "Osiris": "The Sand King",
    "波利之王": "琥角苔獸",
    "波利": "苔鈴怪",
    "黃金蟲": "銅殼甲蟲",
    "海盜之王": "斷浪船長",
    "魔鬼大烏賊": "暮潮巨獸",
    "虎王": "燼牙獸",
    "月夜貓": "樺月靈",
    "獸人戰士長": "鐵樹酋長",
    "犬妖首領": "薊牙首領",
    "哥布靈王": "荊冠王",
    "俄塞里斯": "砂陵王",
    "Ms008": "Lantern Weaver",
}


def rebrand(text):
    attribution = re.match(r"((?:[^\n]*?/\*! RO Survivors [^\n]*?\*/))", text)
    header = attribution[0] if attribution else ""
    body = text[len(header):]
    body = body.replace("RO Survivors","Mistlantern")
    for original,replacement in sorted(PLACE_NAMES.items(),key=lambda pair:-len(pair[0])):
        body=body.replace(original,replacement)
    pattern = re.compile(r'(?P<quote>["\'])(' + "|".join(re.escape(x) for x in EXACT_NAMES) + r')(?P=quote)')
    body = pattern.sub(lambda match: match[1]+EXACT_NAMES[match[2]]+match[1],body)
    return header+body


def main():
    for path in (GAME/"build").glob("*.js"):
        if not path.name.startswith(("main-","soul_linker-","talents-")):
            continue
        work=path.read_text()
        updated=rebrand(work)
        if updated!=work:
            path.write_text(updated)


if __name__=="__main__":
    main()
