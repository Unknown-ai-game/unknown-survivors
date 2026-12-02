"""Draw a new pixel bestiary, NPCs, and game effect sheets."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
import random
import statistics

from PIL import Image, ImageDraw

from people import UNIFORMS, body, head, make_palette, rgb, shade


GAME = Path(__file__).resolve().parents[2] / "ro-survivors-frontend-2026-12-02"
OUTLINE = "#24283a"
HIGHLIGHT = "#e7dcac"


@dataclass(frozen=True)
class Form:
    kind: str
    hue: str
    trim: str


FORMS={
    "moss": Form("moss","#65946c","#ecbd67"),
    "beast": Form("beast","#986847","#e1c581"),
    "wings": Form("wings","#759389","#e7ce73"),
    "moth": Form("moth","#8d7490","#b9dfce"),
    "shell": Form("shell","#596e82","#e6aa66"),
    "fungus": Form("fungus","#af6e68","#efd389"),
    "wisp": Form("wisp","#7e8abf","#b6ecda"),
    "thorn": Form("thorn","#577553","#dfa950"),
    "golem": Form("golem","#7c7c79","#9be3ba"),
    "rider": Form("rider","#61576f","#d9a879"),
    "wyrm": Form("wyrm","#527d73","#d9bb71"),
    "aquatic": Form("aquatic","#53899b","#bdce81"),
}
FAMILIES={
    "moss": ("poring","drops","slime","marin","lump","flora","am"),
    "beast": ("wolf","lunatic","tarou","savage","smokie","cat","bear","raccoon","boar","yoyo","fox","tail","dog","leopard","deer","hare"),
    "wings": ("picky","bird","owl","peco","vulture","crow","condor","chicken"),
    "moth": ("creamy","moth","fly","hornet","bees","bug","beetle","bat","familiar","butterfly"),
    "shell": ("crab","turtle","snail","ant","shell","scorpion","sandman","crab"),
    "fungus": ("spore","mushroom"),
    "wisp": ("ghost","whisper","sohee","nun","phantom","mare","banshee","nightmare","deviling","angeling"),
    "thorn": ("willow","tree","vine","plant","muka","mandra","geographer","flor"),
    "golem": ("stone","golem","rock","mine","altar","doll","statue","mimic"),
    "rider": ("knight","skeleton","skel","orc","goblin","kobold","guard","soldier","arm","munak","bon_","hyegun","dokebi","zombie","pirate"),
    "wyrm": ("dragon","petite","wyvern","snake","anaconda","hydra","deviruchi"),
    "aquatic": ("kraken","merman","marina","ob","fish","swordfish","phen","vadon","tentacle","marse","seal"),
}
VARIANTS=("#649f7a","#638eaa","#8f81a6","#b28362","#ae7f82","#aab56b","#926783","#588c91")


def seeded(value):
    return int.from_bytes(hashlib.blake2s(value.encode(),digest_size=4).digest(),"big")


def ink(color,factor):
    return shade(color,factor)


def choose(key):
    for name, terms in FAMILIES.items():
        if any(term in key for term in terms if len(term)>2):
            return FORMS[name]
    return FORMS[list(FORMS)[seeded(key)%len(FORMS)]]


def delineate(draw,points,color):
    draw.polygon(points,fill=color,outline=OUTLINE)


def creature(key,action,direction,phase,size):
    arch=choose(key)
    a=arch.kind
    rng=random.Random(seeded(key))
    shade_base=rgb(arch.hue)
    tint=rgb(VARIANTS[rng.randrange(len(VARIANTS))])
    hue=tuple(round((c*2+t)/3) for c,t in zip(shade_base,tint))
    low=ink(hue,.65); hi=ink(hue,1.24); trim=arch.trim
    canvas=Image.new("RGBA",(40,40))
    d=ImageDraw.Draw(canvas)
    backward=direction%8 in (3,4,5)
    face=-1 if direction%8 in (1,2,3) else 1 if direction%8 in (5,6,7) else 0
    bob=round(math.sin(phase*math.tau)*2) if action not in ("hit","hurt","die","dead") else -1
    move=round(face*math.sin(phase*math.pi)*3) if "attack" in action else 0
    x=20+move;y=21+bob
    if action in ("die","dead"):
        d.ellipse((6,27,34,34),fill=low,outline=OUTLINE)
        d.ellipse((13,29,23,32),fill=hue)
        return canvas.resize((size,size),Image.Resampling.NEAREST)
    if a=="moss":
        for side in (-1,1):
            d.rounded_rectangle((x+side*8-3,y+6,x+side*8+3,y+11),2,fill=low,outline=OUTLINE)
        delineate(d,[(x-13,y+7),(x-13,y-2),(x-10,y-8),(x-6,y-9),(x-2,y-14),
                     (x+1,y-7),(x+7,y-8),(x+12,y-4),(x+14,y+6),(x+8,y+9),(x-7,y+9)],hue)
        d.polygon([(x-10,y-1),(x-7,y-7),(x-1,y-7),(x+6,y-4),(x+4,y),(x-5,y+1)],fill=hi)
        for i in (-5,0,5):
            d.line([(x+i,y-7),(x+i+2,y-10)],fill=trim)
    elif a in ("beast","wyrm","aquatic"):
        for side in (-1,1):
            d.polygon([(x+side*8,y+3),(x+side*12,y+10),(x+side*6,y+10),(x+side*4,y+5)],fill=low,outline=OUTLINE)
        direction=face or 1
        delineate(d,[(x-direction*8,y),(x-direction*14,y-5),
                     (x-direction*16,y-11),(x-direction*5,y-5),(x+direction*8,y-1)],low)
        d.ellipse((x-11,y-6,x+11,y+8),fill=hue,outline=OUTLINE)
        d.ellipse((x-9,y-5,x+8,y+1),fill=hi)
        center=x+face*8
        delineate(d,[(center-5,y-7),(center-5,y-13),(center-2,y-14),(center+1,y-9),
                     (center+4,y-13),(center+7,y-10),(center+7,y-3),(center+5,y+3),
                     (center-4,y+4),(center-7,y+1)],hue)
        if a!="beast":
            d.line([(x-5,y-5),(x-2,y-12),(x+1,y-7),(x+4,y-11),(x+6,y-6)],fill=trim,width=2)
            d.polygon([(x-2,y),(x-8,y-12),(x-6,y+4),(x+6,y+3)],fill=low,outline=OUTLINE)
        x=center
    elif a in ("wings","moth","wisp"):
        spread=round(3*math.sin(phase*math.tau))
        for s in (-1,1):
            wing=[(x+s*3,y-1),(x+s*(13+spread),y-9),(x+s*17,y-6),
                  (x+s*15,y+3),(x+s*9,y+9),(x+s*4,y+4)]
            delineate(d,wing,low if backward else hue)
            d.line([(x+s*4,y),(x+s*12,y-5),(x+s*13,y+1)],fill=hi,width=2)
            d.point((x+s*12,y),fill=trim)
        if a=="wisp":
            delineate(d,[(x-7,y+1),(x-8,y-7),(x-4,y-11),(x+4,y-11),(x+8,y-6),
                         (x+7,y+5),(x+2,y+10),(x-1,y+6),(x-7,y+9)],hue)
        else:
            d.ellipse((x-7,y-8,x+7,y+8),fill=hue,outline=OUTLINE)
            d.polygon([(x-4,y-6),(x-2,y-12),(x+3,y-13),(x+3,y-6)],fill=trim)
    elif a in ("shell","golem","rider"):
        head=y-7
        for s in (-1,1):
            d.rounded_rectangle((x+s*7-3,y-1,x+s*7+3,y+11),2,fill=low,outline=OUTLINE)
            box=(x+s*11-4,y-4,x+s*11+4,y+5)
            d.rounded_rectangle(box,2,fill=hue,outline=OUTLINE)
        d.rounded_rectangle((x-9,y-6,x+9,y+8),3,fill=low,outline=OUTLINE)
        delineate(d,[(x-6,head+2),(x-5,head-6),(x+3,head-7),(x+7,head-3),
                     (x+6,head+3),(x+3,head+5),(x-3,head+5)],hue)
        d.line([(x-4,head-4),(x+2,head-5),(x+4,head-3)],fill=hi,width=2)
        d.line([(x-5,y+6),(x-1,y+2),(x+4,y+5)],fill=trim,width=2)
        if a=="rider":
            delineate(d,[(x-7,head-3),(x-11,head-8),(x-8,head-9),(x-4,head-6)],trim)
            delineate(d,[(x+4,head-6),(x+8,head-9),(x+11,head-8),(x+7,head-2)],trim)
        y=head
    elif a=="fungus":
        d.rounded_rectangle((x-6,y-2,x+6,y+10),3,fill="#bfa48a",outline=OUTLINE)
        delineate(d,[(x-14,y-2),(x-10,y-10),(x-3,y-14),(x+5,y-12),(x+12,y-6),
                     (x+13,y-1),(x+9,y+2),(x-7,y+2)],hue)
        for j, k in ((-7,-7),(-2,-9),(5,-7),(7,-4)):
            d.rectangle((x+j,y+k,x+j+2,y+k+1),fill=trim)
        y+=4
    else:
        d.polygon([(x-13,y+9),(x-5,y+1),(x-7,y-5),(x-3,y-10),(x-7,y-14),
                   (x+1,y-12),(x+6,y-11),(x+10,y-5),(x+8,y+4),(x+13,y+10)],fill=hue,outline=OUTLINE)
        for side in (-1,1):
            d.line([(x+side*4,y+4),(x+side*12,y+1),(x+side*13,y-5)],fill=low,width=4)
            d.line([(x+side*9,y),(x+side*13,y-5)],fill=hi,width=2)
        d.line([(x-3,y+6),(x+1,y),(x+3,y-6)],fill=trim,width=1)
    if not backward:
        for q in ((-4,4) if face==0 else (face*3,)):
            d.rectangle((x+q-1,y-2,x+q+1,y),fill=OUTLINE)
            d.point((x+q,y-2),fill=HIGHLIGHT)
        if face==0:
            d.point((x-1,y+3),fill=low)
            d.point((x,y+3),fill=low)
    return canvas.resize((size,size),Image.Resampling.NEAREST)


def palette_image(source, colors):
    lookup=[(0,0,0,0)]+[(*rgb(x),255) for x in colors]
    out=Image.new("RGBA",source.size)
    out.putdata([lookup[r] if a else lookup[0] for r,g,b,a in source.getdata()])
    return out


def npc(key,direction,action,phase,size):
    value=seeded(key)
    roles=list(UNIFORMS.values())
    uniform=roles[value%len(roles)]
    sample,ofs=body(uniform,"f" if value%2 else "m",direction%8,action,phase)
    im=palette_image(sample,make_palette(uniform.cloth,uniform.trim))
    hair,_=head(value%18,"f" if value%2 else "m",direction%8)
    hair=palette_image(hair,make_palette(VARIANTS[value%8], "#d8c084"))
    im.alpha_composite(hair,(ofs[0]//2,ofs[1]//2+10))
    return im.resize((size,size),Image.Resampling.NEAREST)


def effect(key,action,phase,size):
    selected=seeded(key+action)
    canvas=Image.new("RGBA",(32,32))
    d=ImageDraw.Draw(canvas)
    tone=rgb(("#79bdad","#e68353","#c5dded","#bca2d8","#f0cf76","#80b6db")[selected%6])
    if key.startswith("chest"):
        d.rounded_rectangle((3,13,29,26),3,fill="#83533b",outline=OUTLINE,width=2)
        d.rounded_rectangle((3,8,29,17),3,fill="#ab7052",outline=OUTLINE,width=2)
        for x in (8,22):
            d.rectangle((x,9,x+2,24),fill=tone)
        d.rounded_rectangle((13,16,19,22),1,fill="#d1ad64",outline=OUTLINE)
        d.rectangle((15,18,17,19),fill=OUTLINE)
    elif key.startswith("ui_cursor"):
        delineate(d,[(6,3),(7,24),(14,18),(19,27),(24,24),(19,16),(25,12)],"#faf0ce")
        d.line((8,5,22,12),fill="#579f8a",width=2)
    elif key=="fx_emotion":
        body=(7,6,25,24)
        d.rounded_rectangle(body,4,fill="#f4e5b7",outline=OUTLINE,width=2)
        d.rectangle((11,12,12,14),fill=OUTLINE);d.rectangle((20,12,21,14),fill=OUTLINE)
        if selected%3==0:
            d.arc((12,15,20,21),0,180,fill="#8b554d",width=2)
        else:
            d.rectangle((14,18,18,19),fill=tone)
        d.polygon([(12,23),(13,28),(18,23)],fill="#f4e5b7")
    else:
        r=3+phase*10
        n=6 if "hit" in key else 4
        alpha=round(190*(1-phase*.63))
        for k in range(n):
            a=k*math.tau/n+selected%21/9+phase*1.4
            X=round(16+math.cos(a)*r)
            Y=round(16+math.sin(a)*r)
            d.polygon([(X,Y-3),(X+2,Y),(X,Y+3),(X-2,Y)],fill=(*tone,alpha))
        d.ellipse((15,15,17,17),fill=(*tone,alpha))
    return canvas.resize((size,size),Image.Resampling.NEAREST)


def write_sheet(key, metadata, destination):
    size=round(statistics.median(max(frame[2],frame[3]) for frame in metadata["frames"]))
    size=min(132,max(19,size))
    original_actions=metadata["actions"]
    actions={}
    frames=[]
    images=[]
    cache={}
    special=key.startswith(("ui_","fx_","chest_"))
    for name,action in original_actions.items():
        dirs=[]
        for di,source in enumerate(action["dirs"]):
            direction=[]
            for j,ignored in enumerate(source):
                phase=(j*6//max(len(source),1))/6
                signature=(name,di%8,phase)
                if signature not in cache:
                    idx=len(images)
                    cache[signature]=idx
                    if special:
                        art=effect(key,name,phase,size)
                    elif key.startswith("npc_"):
                        art=npc(key,di,name,phase,size)
                    else:
                        art=creature(key,name,di,phase,size)
                    images.append(art)
                    frames.append([idx%16*size,idx//16*size,size,size,size//2,
                                   size//2 if key.startswith("fx_") else round(size*.86)])
                direction.append(cache[signature])
            if not direction:
                direction=[0]
            dirs.append(direction)
        actions[name]={"delay":action["delay"],"dirs":dirs,"sounds":action.get("sounds",{})}
    if not images:
        return False
    atlas=Image.new("RGBA",(min(16,len(images))*size,math.ceil(len(images)/16)*size))
    for (x,y,*_),image in zip(frames,images):
        atlas.paste(image,(x,y))
    atlas.save(destination.with_suffix(".png"))
    destination.write_text(json.dumps({"image":destination.with_suffix(".png").name,
                                                 "frames":frames,"actions":actions},separators=(",",":")))
    return True


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game",type=Path,default=GAME)
    args=parser.parse_args()
    assets=args.game/"assets"
    m=json.loads((assets/"manifest.json").read_text())
    # The emotion UI also fetches its sprite sheet by a literal legacy path.
    folder=assets/"mistlantern"/"bestiary"
    folder.mkdir(parents=True,exist_ok=True)
    for index,(key,name) in enumerate(m["sprites"].items(),1):
        base=assets/name
        target=assets/"sprites/fx_emotion.json" if key=="fx_emotion" else folder/base.name
        if write_sheet(key,json.loads(base.read_text()),target):
            m["sprites"][key]=target.relative_to(assets).as_posix()
        if index%25==0:
            print(f"{index}/{len(m['sprites'])} sprite families",flush=True)
    (assets/"manifest.json").write_text(json.dumps(m,ensure_ascii=False,separators=(",",":")))
    print(f"{len(m['sprites'])} sprite routes redrawn.",flush=True)


if __name__=="__main__":
    main()
