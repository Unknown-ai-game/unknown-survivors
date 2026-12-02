"""Draw new Mistlantern adventurers for the existing directional sprite renderer."""

import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw


GAME = Path(__file__).resolve().parents[2] / "ro-survivors-frontend-2026-12-02"
TILE = 64
DIRECTION = (0, -1, -1, -1, 0, 1, 1, 1)
GAITS = {"idle": 3, "walk": 6, "run": 6, "cast": 5, "dead": 1, "die": 1,
         "sit": 1, "ready": 3, "pickup": 4, "hurt": 3, "freeze": 1, "freeze2": 1}


@dataclass(frozen=True)
class Uniform:
    cut: str
    cloth: str
    trim: str
    tool: str = ""
    tier: int = 1


UNIFORMS = {
    "swordsman": Uniform("armor", "#7d3c35", "#e1ae69", "blade"),
    "mage": Uniform("robe", "#5c4386", "#afbbeb", "staff"),
    "archer": Uniform("cloak", "#36754d", "#e5bb68", "bow"),
    "acolyte": Uniform("robe", "#9baaa0", "#f5ce78", "focus"),
    "thief": Uniform("leather", "#3d3956", "#b78367", "dagger"),
    "merchant": Uniform("coat", "#346d79", "#d99d60", "satchel"),
    "taekwon": Uniform("wrap", "#a74843", "#eed6a9", "wrap"),
    "ninja": Uniform("leather", "#283f50", "#8cbbac", "dagger"),
    "gunslinger": Uniform("coat", "#894a2c", "#ebc073", "pistol"),
    "knight": Uniform("armor", "#913e45", "#edce82", "blade", 2),
    "knight_peco": Uniform("mounted", "#893747", "#edd087", "blade", 2),
    "crusader": Uniform("armor", "#425b80", "#e0cb8c", "shield", 2),
    "crusader_peco": Uniform("mounted", "#566982", "#e0cb8c", "shield", 2),
    "wizard": Uniform("robe", "#51378e", "#a4d4dd", "staff", 2),
    "sage": Uniform("robe", "#385f75", "#ddbe68", "book", 2),
    "hunter": Uniform("cloak", "#2e6f63", "#d2c975", "bow", 2),
    "bard": Uniform("coat", "#87426a", "#eeb472", "lute", 2),
    "priest": Uniform("robe", "#a89b78", "#f8e1a8", "focus", 2),
    "monk": Uniform("wrap", "#bc7942", "#f8d294", "wrap", 2),
    "assassin": Uniform("leather", "#353b65", "#8697ce", "dagger", 2),
    "rogue": Uniform("leather", "#4c6249", "#d8a777", "dagger", 2),
    "blacksmith": Uniform("coat", "#45596d", "#e38b5a", "hammer", 2),
    "alchemist": Uniform("coat", "#5d7058", "#c1de84", "flask", 2),
    "star_gladiator": Uniform("wrap", "#42668b", "#e2ce78", "wrap", 2),
    "soul_linker": Uniform("robe", "#566d7c", "#f1d8a2", "focus", 2),
    "paladin": Uniform("armor", "#547885", "#f0e5b2", "shield", 3),
    "professor": Uniform("robe", "#783c65", "#dabd96", "book", 3),
    "high_priest": Uniform("robe", "#b0a68d", "#ecd095", "focus", 3),
    "sniper": Uniform("cloak", "#416149", "#dac172", "bow", 3),
}

HAIR = ("#ad6e46", "#403642", "#b49b67", "#667b93", "#824965",
        "#695180", "#a94b41", "#9eaba6", "#79604b")
DYES = ("#3b7c8e", "#a84850", "#52664b", "#8060a3", "#a07544",
        "#667b94", "#704f5b", "#9d7752", "#613a55", "#51556e")


def rgb(color):
    if isinstance(color, tuple):
        return color
    return tuple(int(color[i:i+2], 16) for i in (1, 3, 5))


def shade(color, value):
    return tuple(max(0, min(255, round(c * value))) for c in rgb(color))


def palette_rows(colors, target):
    palette = Image.new("RGBA", (256, len(colors)))
    for row, colorscheme in enumerate(colors):
        for index, color in enumerate(colorscheme, start=1):
            palette.putpixel((index, row), (*rgb(color), 255))
    palette.save(target, optimize=True)


def make_palette(cloth, trim, skin="#e5ae82"):
    return [
        "#222530", shade(cloth, .57), cloth, shade(cloth, 1.24),
        shade(trim, .70), trim, shade(trim, 1.15),
        "#473635", "#765746", "#a6845e",
        shade(skin, .78), skin, shade(skin, 1.12),
        "#575e70", "#8997a1", "#c4d3ce", "#ede8d5",
    ]


def drawing():
    image = Image.new("RGBA", (32, 32))
    pen = ImageDraw.Draw(image)

    def polygon(points, color, outline=None):
        pen.polygon(points, fill=(color, 0, 0, 255), outline=None if outline is None else (outline, 0, 0, 255))

    def line(points, color, width=1):
        pen.line(points, fill=(color, 0, 0, 255), width=width)

    def box(bounds, color):
        pen.rectangle(bounds, fill=(color, 0, 0, 255))

    def oval(bounds, color):
        pen.ellipse(bounds, fill=(color, 0, 0, 255))

    return image, polygon, line, box, oval


def body(uniform, gender, direction, move, phase):
    image, poly, line, box, oval = drawing()
    side = DIRECTION[direction]
    back = direction in (3, 4, 5)
    bounce = round(math.sin(phase * math.tau) * .8) if move in ("walk", "run") else 0
    lunge = round(math.sin(phase * math.pi) * 3) if move.startswith("attack") else 0
    crouch = 4 if move in ("sit", "pickup") else 0
    x = 16 + side * lunge
    y = 10 + bounce + crouch
    if move in ("dead", "die"):
        poly([(7, 24), (23, 21), (28, 25), (26, 29), (8, 29), (5, 26)], 2, 1)
        line([(10, 25), (22, 23), (25, 25)], 3)
        return image, (0, -9)
    if uniform.cut == "mounted":
        poly([(4, 20), (9, 16), (23, 17), (29, 23), (25, 27), (8, 28)], 9, 1)
        poly([(3, 21), (6, 15), (10, 17), (9, 23)], 10, 1)
        for offset in (8, 22):
            line([(offset, 25), (offset-2, 30)], 8, 2)
        y -= 5
    stride = round(math.sin(phase * math.tau) * 3) if move in ("walk", "run") else 0
    spread = 4 if uniform.cut != "robe" else 3
    for leg, step in ((-1, stride), (1, -stride)):
        foot_x = x + leg * spread + step
        sole = 28 - max(0, leg * stride)
        poly([(x+leg*3-2, y+9), (x+leg*3+2, y+9), (foot_x+2, sole-2),
              (foot_x+3+side, sole), (foot_x-2, sole)], 8, 1)
        box((foot_x-1, sole-1, foot_x+1, sole-1), 9)
    width = (7 if uniform.cut in ("armor", "mounted") else 6) - (gender == "f")
    tips = {"robe": 9, "cloak": 9, "coat": 8, "leather": 6, "wrap": 6}
    if uniform.cut in tips:
        length = 14 if uniform.cut in ("robe", "cloak") else 11
        hem = tips[uniform.cut]
        poly([(x-width, y+1), (x+width, y), (x+hem+side*bounce, y+length),
              (x+2, y+length+2), (x-hem, y+length)], 2, 1)
        poly([(x, y+2), (x+width-1, y+1), (x+hem-1, y+length-1),
              (x+2, y+length)], 3)
    poly([(x-width, y), (x-3, y-2), (x+3, y-2), (x+width, y),
          (x+width-1, y+8), (x+3, y+12), (x-4, y+11), (x-width+1, y+7)], 3, 1)
    line([(x-width+2, y+1), (x-1, y-1), (x+3, y)], 4)
    if uniform.cut in ("armor", "mounted"):
        for arm in (-1, 1):
            shoulder = x + arm * (width - 1)
            poly([(shoulder-3, y), (shoulder+2, y-2), (shoulder+4, y+2),
                  (shoulder+1, y+5), (shoulder-3, y+4)], 15, 1)
            line([(shoulder-1, y), (shoulder+2, y-1)], 16)
        poly([(x-3, y+1), (x+4, y+1), (x+3, y+7), (x, y+9), (x-3, y+6)], 14, 1)
        line([(x, y+1), (x, y+8)], 16)
    elif uniform.cut in ("cloak", "leather"):
        poly([(x-width, y+1), (x-2, y-3), (x+4, y-1), (x+width, y+2),
              (x+2, y+4), (x-3, y+5)], 4, 1)
        line([(x-4, y-1), (x-1, y-2), (x+3, y-1)], 5)
        line([(x-width+1, y+5), (x-3, y+7), (x+4, y+7)], 9)
    elif uniform.cut == "wrap":
        for offset in (2, 5, 8):
            line([(x-4, y+offset+1), (x+4, y+offset-1)], 6)
    else:
        line([(x-2, y), (x+1, y+6), (x+1, y+11)], 6, 2)
        if uniform.tier > 1:
            line([(x-width+1, y+4), (x-width+2, y+10)], 5)
    for arm in (-1, 1):
        shoulder = x + arm * width
        reach = lunge * arm * side if move.startswith("attack") else 0
        hand = shoulder + arm * 2 + reach
        hand_y = y + (1 if move == "cast" else 8 + arm * bounce)
        line([(shoulder, y+1), (shoulder+arm, y+4), (hand, hand_y)], 1, 4)
        line([(shoulder, y+2), (hand, hand_y-1)], 5 if uniform.cut == "wrap" else 2, 2)
        box((hand-1, hand_y, hand, hand_y+1), 12)
    line([(x-width+1, y+8), (x+width-1, y+7)], 8, 2)
    if not back:
        box((x-1, y+7, x+1, y+8), 7 if uniform.tier > 1 else 6)
    if uniform.tool in ("satchel", "flask", "book"):
        box((x+2, y+8, x+6, y+12), 1)
        box((x+3, y+8, x+5, y+11), 4 if uniform.tool == "flask" else 9)
        box((x+4, y+8, x+4, y+9), 6)
    elif uniform.tool == "bow":
        quiver = x + (4 if side <= 0 else -4)
        line([(quiver, y-2), (quiver+(2 if side <= 0 else -2), y+9)], 8, 3)
        for tip in (-1, 1):
            line([(quiver+tip, y-4), (quiver+tip+1, y+1)], 9)
            box((quiver+tip, y-5, quiver+tip, y-4), 7)
    return image, ((x-16)*2, (y-32)*2)


def head(style, gender, direction):
    image, poly, line, box, oval = drawing()
    side = DIRECTION[direction]
    x = 16 + side
    back = direction in (3, 4, 5)
    if back:
        poly([(x-6, 13), (x-4, 8), (x+3, 8), (x+6, 12), (x+6, 19),
              (x+3, 23), (x-4, 23), (x-7, 19)], 2, 1)
    else:
        poly([(x-7, 13), (x-5, 10), (x+4, 10), (x+6, 14), (x+6, 19),
              (x+3, 23), (x-3, 23), (x-7, 19)], 12, 1)
        box((x-4, 19, x-3, 20), 11)
        if side >= 0:
            box((x+2, 16, x+3, 17), 1)
        if side <= 0:
            box((x-4, 16, x-3, 17), 1)
        box((x+side, 20, x+side+1, 20), 11)
    top = 7 + style % 3
    sweep = (style % 5) - 2
    poly([(x-7, 18), (x-8, 13), (x-5, top+1), (x+sweep, top),
          (x+5, top+1), (x+7, 13), (x+6, 17), (x+3, 14),
          (x-1, 15), (x-1+sweep, 12), (x-3, 16)], 3, 1)
    line([(x-5, top+3), (x-2, top+1), (x+sweep+2, top+1)], 4)
    if (style % 4 == 0) or (gender == "f" and style % 3):
        for dx in (-6, 5):
            line([(x+dx, 14), (x+dx, 20), (x+dx+side, 24 + style % 3)], 2, 2)
            box((x+dx, 22, x+dx+1, 22), 5)
    return image, (0, 0)


def save_sheet(path, palettes, draw, timing, kind):
    names = set(timing) | {"idle", "walk", "attack", "cast", "dead"}
    output = []
    frames = []
    actions = {}
    anchors = (32, 64 if kind == "body" else 46)
    for name in sorted(names):
        count = GAITS.get(name, 5 if name.startswith("attack") else 3)
        delay = 100
        if name in timing:
            row = timing[name]
            source_count = max(len(direction) for direction in row["dirs"])
            delay = max(50, round(row["delay"]*source_count/count))
        dirs = []
        for direction in range(8):
            indexes = []
            for step in range(count):
                image, offset = draw(direction, name, step / count)
                index = len(output)
                output.append(image.resize((TILE, TILE), Image.Resampling.NEAREST))
                frames.append([index % 16 * TILE, index // 16 * TILE, TILE, TILE, *anchors])
                indexes.append([index, *offset])
            dirs.append(indexes)
        actions[name] = {"delay": delay, "dirs": dirs}
    atlas = Image.new("RGBA", (TILE * 16, TILE * math.ceil(len(output) / 16)))
    for frame, image in zip(frames, output):
        atlas.paste(image, (frame[0], frame[1]))
    palette = path.with_suffix(".pal.png")
    texture = path.with_suffix(".png")
    atlas.save(texture, optimize=False, compress_level=6)
    palette_rows(palettes, palette)
    data = {"image": texture.name, "palette": palette.name,
            "palettes": len(palettes), "frames": frames, "actions": actions}
    path.write_text(json.dumps(data, separators=(",", ":")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", type=Path, default=GAME)
    args = parser.parse_args()
    root = args.game / "assets"
    manifest = json.loads((root / "manifest.json").read_text())
    people = manifest["characters"]
    assert UNIFORMS.keys() == people["bodies"].keys()
    target = root / "mistlantern" / "people"
    target.mkdir(parents=True, exist_ok=True)
    count = 0
    for key, genders in people["bodies"].items():
        for gender, info in genders.items():
            uniform = UNIFORMS[key]
            if key == "bard" and gender == "f":
                uniform = Uniform("cloak", "#834b81", "#f3ba77", "lute", 2)
            baseline = root / info["json"]
            new = target / baseline.name
            actions = json.loads(baseline.read_text())["actions"]
            rows = max(info["palettes"], 1 + max((d["row"] for d in people["dyes"]), default=0))
            palettes = [make_palette(uniform.cloth if i == 0 else DYES[(i-1)%len(DYES)], uniform.trim) for i in range(rows)]
            save_sheet(new, palettes, lambda d,a,p: body(uniform,gender,d,a,p), actions, "body")
            info["json"] = new.relative_to(root).as_posix()
            count += 1
        print(f"{key} — {UNIFORMS[key].cut}", flush=True)
    heads = 0
    for gender, styles in people["heads"].items():
        for number, info in styles.items():
            baseline = root / info["json"]
            new = target / baseline.name
            # Heads need only one facing frame. The body supplies animated offsets.
            image = Image.new("RGBA",(8*TILE,TILE))
            frames = []
            dirs = []
            for direction in range(8):
                work, _ = head(int(number),gender,direction)
                image.paste(work.resize((TILE,TILE),Image.Resampling.NEAREST),(direction*TILE,0))
                frames.append([direction*TILE,0,TILE,TILE,32,46])
                dirs.append([[direction,0,0]] * 3)
            image.save(new.with_suffix(".png"))
            hair = HAIR[int(number)%len(HAIR):]+HAIR[:int(number)%len(HAIR)]
            palette_rows([make_palette(h,"#ba965d") for h in hair[:info["palettes"]]],new.with_suffix(".pal.png"))
            new.write_text(json.dumps({"image":new.with_suffix(".png").name,"palette":new.with_suffix(".pal.png").name,
                "palettes":info["palettes"],"frames":frames,"actions":{"idle":{"delay":100,"dirs":dirs}}},separators=(",",":")))
            info["json"] = new.relative_to(root).as_posix()
            heads += 1
    (root/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,separators=(",",":")))
    print(f"{count} body sets across {len(UNIFORMS)} forms; {heads} head sets.",flush=True)


if __name__ == "__main__":
    main()
