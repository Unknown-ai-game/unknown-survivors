"""Draw original inventory art, cards, wearable overlays and spell textures."""

import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

from bestiary import OUTLINE, creature
from people import UNIFORMS, drawing, make_palette, palette_rows, rgb, shade


GAME = Path(__file__).resolve().parents[2] / "ro-survivors-frontend-2026-12-02"
SATIN = ("#84a5af","#c58d76","#a6b579","#b69bcc","#e0b679","#76aa9c","#c49ba5","#96a3ca")
PAPER = "#f4dbab"


def key_number(value):
    return int.from_bytes(hashlib.blake2s(value.encode(),digest_size=4).digest(),"big")


def item_kind(value, default="rune"):
    s = value.lower()
    by_kind = [
        ("potion", ("potion","elixir","bottle","flask","distil","brew","water","serum","juice","poison")),
        ("bow", ("crossbow","bow","archery","arrow","vulture")),
        ("shield", ("shield","buckler","guard","barrier")),
        ("cap", ("jewelled","hat","helm","crown","bonnet","beret","goggle","mask","headgear","bandana","hood","ribbon")),
        ("boot", ("boots","sandal","shoe","slipper")),
        ("ring", ("necklace","ring","brooch","earring","pendant","amulet","choker")),
        ("sword", ("sword","blade","cutlass","rapier","swordman","saber","sabre","bastard","falchion","bash","slash","slayer")),
        ("dagger", ("dagger","knife","dirk","stiletto","katar","throwing","gladius")),
        ("pole", ("polearm","spear","javelin","lance","trident","halberd","pike")),
        ("axe", ("axe","hammer","mace","club","morning star","pickaxe","hatchet","wrench")),
        ("lute", ("lute","harp","lyre","violin","instrument","mandolin","guitar")),
        ("staff", ("spell","staff","wand","scepter","sceptre","rod","stave","bible","book","focus")),
        ("gun", ("pistol","gun","revolver","rifle","shotgun","firearm")),
        ("coat", ("armor","armour","vest","robe","cloak","mantle","cape","mail","jerkin","gown","shirt","coat","tunic")),
        ("stone", ("stone","ore","crystal","gem","ruby","topaz","diamond","quartz","opal","sapphire")),
        ("paper", ("scroll","paper","card","book","journal","ticket","letter")),
        ("food", ("bread","cookie","fish","meat","food","carrot","fruit","cheese","pie","cake","berry","spore","herb")),
    ]
    for kind, terms in by_kind:
        if any(term in s for term in terms):
            return kind
    return default


def forms(p, kind, main, accent, offset=(0,0), mirror=1):
    """Paint a single 32-cell icon or overlay using an injected palette."""
    dx,dy=offset
    def pts(coords):
        return [(dx+(x if mirror==1 else 31-x),dy+y) for x,y in coords]
    poly,line,box,oval = p

    def shape(points, color):
        poly(pts(points), color, 1)

    def stroke(points,color,width=1):
        line(pts(points),color,width)

    def rect(x,y,u,v,color):
        a,b=pts(((x,y),(u,v)))
        box((min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])),color)

    if kind in ("sword","dagger","pole","axe","staff"):
        end={"dagger":(23,8),"pole":(28,3),"staff":(23,7)}.get(kind,(26,5))
        stroke([(7,27),end],1,5)
        stroke([(7,27),end],9,2)
        if kind=="sword":
            shape([(13,17),(25,5),(28,4),(28,9),(17,21)], main)
            stroke([(16,18),(26,7)],17)
            stroke([(10,17),(16,23)],accent,3)
        elif kind=="dagger":
            shape([(12,20),(13,16),(24,7),(23,14),(16,21)],main)
            stroke([(14,17),(22,10)],17)
            stroke([(10,18),(16,24)],accent,2)
        elif kind=="pole":
            shape([(21,13),(22,6),(29,2),(28,10),(23,14)],main)
            stroke([(22,12),(28,5)],17)
        elif kind=="axe":
            shape([(18,8),(23,4),(28,5),(28,11),(23,13),(18,12)],main)
            stroke([(21,7),(27,6),(27,9)],17)
        else:
            shape([(19,4),(23,3),(28,7),(26,12),(22,13),(18,9)],accent)
            rect(22,7,24,9,17)
        rect(7,25,9,27,accent)
    elif kind=="bow":
        stroke([(8,5),(17,4),(22,8),(24,14),(23,21),(18,26),(9,27)],1,5)
        stroke([(8,5),(17,5),(21,9),(23,14),(22,20),(18,25),(9,27)],9,2)
        stroke([(9,6),(13,15),(9,26)],16)
        stroke([(22,13),(22,17)],accent,3)
        stroke([(5,19),(25,11)],17)
        shape([(24,9),(29,10),(26,14)],accent)
    elif kind=="lute":
        shape([(5,16),(10,12),(17,13),(22,19),(20,25),(13,29),(7,26),(4,21)],main)
        stroke([(13,21),(26,6)],1,5)
        stroke([(13,21),(26,6)],accent,2)
        stroke([(16,20),(27,8)],17)
        rect(24,6,29,7,main)
    elif kind=="cart":
        shape([(3,10),(6,7),(26,7),(29,12),(25,23),(6,23)],9)
        stroke([(4,12),(28,12)],accent,2)
        stroke([(5,19),(26,19)],main,2)
        shape([(5,22),(9,19),(13,21),(14,27),(11,30),(6,30),(3,26)],16)
        shape([(20,21),(24,19),(29,22),(29,27),(25,30),(20,28),(18,24)],16)
        rect(7,24,10,26,accent)
        rect(22,24,25,26,accent)
    elif kind=="shield":
        shape([(7,5),(24,4),(26,10),(24,20),(17,28),(9,23),(6,13)],main)
        shape([(10,8),(22,7),(22,16),(17,23),(12,19)],accent)
        stroke([(9,7),(12,9),(10,18)],17)
        shape([(15,10),(19,13),(16,18),(13,15)],main)
    elif kind=="cap":
        shape([(5,18),(8,10),(12,7),(17,5),(23,8),(25,13),(28,18),(25,22),(7,22)],main)
        shape([(6,18),(13,15),(23,17),(28,18),(26,21),(7,22)],accent)
        stroke([(11,10),(17,7),(22,10)],17)
    elif kind=="potion":
        shape([(12,5),(20,5),(20,11),(25,18),(24,24),(20,28),(12,28),(8,24),(7,18),(12,11)],16)
        shape([(9,19),(15,18),(18,20),(23,17),(23,23),(19,26),(12,26),(9,23)],main)
        rect(12,4,20,7,accent)
        rect(11,18,12,22,17)
    elif kind=="boot":
        shape([(11,5),(22,5),(22,18),(28,20),(29,25),(24,27),(9,26),(7,23),(9,19)],main)
        stroke([(10,24),(26,24)],1,2)
        stroke([(12,7),(21,7)],accent,2)
        rect(13,12,17,15,accent)
    elif kind=="coat":
        shape([(12,6),(20,6),(26,9),(30,17),(25,21),(23,15),(24,27),(8,27),(8,15),(5,21),(1,17),(6,9)],main)
        stroke([(13,7),(16,13),(19,7)],accent,2)
        stroke([(16,13),(16,26)],accent,1)
        rect(13,21,18,24,accent)
    elif kind=="ring":
        stroke([(13,12),(19,12),(23,15),(23,22),(19,27),(13,27),(8,22),(8,17),(13,12)],1,4)
        stroke([(13,13),(19,13),(22,17),(21,23),(18,25),(13,25),(10,22),(10,17),(13,13)],accent,2)
        shape([(11,9),(16,4),(23,8),(22,12),(14,14)],main)
        rect(16,7,18,9,17)
    elif kind=="gun":
        shape([(5,12),(27,9),(29,11),(27,15),(16,17),(13,25),(8,25),(9,18),(5,17)],main)
        stroke([(7,13),(27,11)],17)
        rect(12,19,13,24,accent)
    elif kind=="stone":
        shape([(8,20),(11,8),(20,4),(26,12),(24,23),(17,28)],main)
        shape([(11,9),(20,5),(21,13),(14,19),(9,20)],accent)
        stroke([(13,10),(19,7)],17)
    elif kind=="paper":
        shape([(6,6),(24,5),(27,9),(24,25),(20,27),(6,27),(4,23)],17)
        for y in (11,15,19,23):
            stroke([(9,y),(20,y-1)],main)
        shape([(19,20),(25,18),(28,21),(26,26),(22,27)],accent)
    elif kind=="food":
        shape([(7,18),(8,12),(13,11),(18,14),(21,10),(24,12),(27,17),(24,24),(18,27),(10,24)],main)
        stroke([(14,11),(18,6),(22,4)],accent,2)
        rect(10,16,12,17,17)
    else:
        shape([(16,3),(20,10),(28,14),(22,18),(20,26),(15,28),(11,21),(4,16),(10,11)],main)
        stroke([(16,7),(18,14),(24,15),(18,17),(16,23),(13,17),(8,16),(13,13),(16,7)],accent)
        rect(15,14,17,16,17)


def indexed_tools(image):
    pen=ImageDraw.Draw(image)
    def poly(pts,fill,border):
        pen.polygon(pts,fill=(fill,0,0,255),outline=(border,0,0,255))
    def line(pts,fill,width):
        pen.line(pts,fill=(fill,0,0,255),width=width)
    def box(coords,fill):
        pen.rectangle(coords,fill=(fill,0,0,255))
    def oval(coords,fill):
        pen.ellipse(coords,fill=(fill,0,0,255))
    return poly,line,box,oval


def art_tools(image, colors):
    pen=ImageDraw.Draw(image)
    def poly(pts,fill,border):
        pen.polygon(pts,fill=colors[fill],outline=colors[border])
    def line(pts,fill,width):
        pen.line(pts,fill=colors[fill],width=width)
    def box(coords,fill):
        pen.rectangle(coords,fill=colors[fill])
    def oval(coords,fill):
        pen.ellipse(coords,fill=colors[fill])
    return poly,line,box,oval


def large_icon(path,kind,key,size):
    rng=key_number(key)
    color=SATIN[rng%len(SATIN)]
    c=make_palette(color,SATIN[(rng+5)%len(SATIN)])
    rgb_palette=[(0,0,0,0)]+[(*rgb(x),255) for x in c]
    canvas=Image.new("RGBA",(32,32))
    p=ImageDraw.Draw(canvas)
    if key.startswith("icon:"):
        p.rounded_rectangle((1,1,30,30),radius=4,fill=(*shade(color,.35),255),outline="#302e42")
        for x,y in ((3,3),(28,3),(28,28),(3,28)):
            p.point((x,y),fill=(*shade(color,.93),255))
    forms(art_tools(canvas,rgb_palette),kind,3,6)
    canvas.resize((size,size),Image.Resampling.NEAREST).save(path)


def icon_size(path, cap=192):
    with Image.open(path) as image:
        return min(cap,max(16,max(image.size)))


def create_cards(assets, cards):
    for key,item in cards.items():
        relative=item.get("image")
        if not relative:
            continue
        path=assets/relative
        with Image.open(path) as old:
            size=old.size
        value=key_number(key)
        name=item.get("name","")
        shape=creature(name.lower().replace(" ","_"),"idle",0,0,96)
        art=Image.new("RGB",(110,146),shade(SATIN[value%len(SATIN)],.45))
        p=ImageDraw.Draw(art)
        p.rounded_rectangle((3,3,106,142),radius=8,outline="#d7ac76",width=2)
        p.ellipse((13,21,97,108),fill=shade(SATIN[value%len(SATIN)],.64),outline="#ba9a74")
        for i in range(10):
            x=20+((value>>(i*2))%63); y=16+(i*19%101)
            p.line((x,y-3,x,y+3),fill="#d9bd8e")
            p.point((x+2,y),fill="#d9bd8e")
        art.paste(shape,(7,22),shape)
        p.line((17,119,93,119),fill="#ae8d64")
        p.polygon(((55,125),(59,130),(55,135),(51,130)),fill=PAPER)
        art.resize(size,Image.Resampling.NEAREST).save(path)


def category_for(group, path, job, value):
    if group=="headgear":
        return "cap"
    if group=="shields":
        return "shield"
    text=path
    profile=UNIFORMS.get(job)
    if profile:
        text+=" " + profile.tool
    guessed=item_kind(text,"sword")
    return guessed if guessed in ("sword","dagger","bow","axe","staff","gun","pole","lute") else "sword"


def overlay(path,kind,number):
    atlas=Image.new("RGBA",(8*64,4*64))
    actions={}
    frames=[]
    for name in ("idle","ready","walk","attack","attack2","attack3","cast","hurt"):
        dirs=[]
        pose={"idle":0,"ready":1,"walk":1,"attack":2,"attack2":3,"attack3":2,"cast":1,"hurt":0}[name]
        for direction in range(8):
            x,y=direction*64,pose*64
            index=pose*8+direction
            dirs.append([[index,0,0]]*3)
            if any(a[0]==x and a[1]==y for a in frames):
                continue
            im=Image.new("RGBA",(32,32))
            p=indexed_tools(im)
            mirror=-1 if direction in (1,2,3) else 1
            if kind=="cap":
                forms(p,kind,3,6,(0,-9),mirror)
            elif kind=="cart":
                forms(p,kind,3,6,(0,0),mirror)
            elif kind=="shield":
                forms(p,kind,3,6,(-7 if mirror==1 else 7,8),mirror)
            else:
                image=Image.new("RGBA",(32,32))
                forms(indexed_tools(image),kind,16,6,(0,0),mirror)
                image=image.resize((23,23),Image.Resampling.NEAREST)
                im.paste(image,((12 if mirror==1 else -2)+pose*(1 if mirror==1 else -1),8-pose*2))
            atlas.paste(im.resize((64,64),Image.Resampling.NEAREST),(x,y))
            frames.append([x,y,64,64,32,46 if kind=="cap" else 64])
        actions[name]={"delay":100,"dirs":dirs}
    frames.sort(key=lambda row:(row[1],row[0]))
    atlas.save(path.with_suffix(".png"))
    palette=path.with_suffix(".pal.png")
    color=SATIN[number%len(SATIN)]
    palette_rows([make_palette(color,SATIN[(number+4)%len(SATIN)])]*16,palette)
    path.write_text(json.dumps({"image":path.with_suffix(".png").name,"palette":palette.name,
        "palettes":16,"frames":frames,"actions":actions},separators=(",",":")))


def replace_overlays(assets, manifest):
    target=assets/"mistlantern"/"equipment"
    target.mkdir(parents=True,exist_ok=True)
    def assign(node,group,keys=()):
        if isinstance(node,dict):
            return {key:assign(value,group,(*keys,key)) for key,value in node.items()}
        if not isinstance(node,str) or not node.endswith(".json"):
            return node
        if node.startswith("mistlantern/equipment/"):
            return node
        job=keys[0] if len(keys)>2 else ""
        number=key_number(node)%len(SATIN)
        kind=category_for(group,node,job,number)
        title=f"{kind}-{number}"
        path=target/(title+".json")
        if not path.exists():
            overlay(path,kind,number)
        return path.relative_to(assets).as_posix()
    for group,data in manifest["equipment"].items():
        manifest["equipment"][group]=assign(data,group)
    for i,relative in enumerate(manifest["carts"]):
        # Original ash-wood handcarts share the portable sprite format.
        path=target/f"cart-{i}.json"
        overlay(path,"cart",i+1)
        manifest["carts"][i]=path.relative_to(assets).as_posix()


def fx_texture(path,label):
    with Image.open(path) as image:
        size=image.size
    n=key_number(label)
    key=SATIN[n%len(SATIN)]
    if any(s in label for s in ("fire","meteor","explosion")):
        key="#ea9d62"
    if any(s in label for s in ("ice","snow","cold")):
        key="#8bcdd5"
    canvas=Image.new("RGBA",(64,64))
    p=ImageDraw.Draw(canvas)
    center=32
    for step in range(13):
        r=27-step*2
        alpha=18+step*13
        x=center-r
        p.ellipse((x,x,center+r,center+r),fill=(*rgb(key),alpha))
    for i in range(8):
        angle=i*math.tau/8+(n % 30)/40
        x=round(center+24*math.cos(angle))
        y=round(center+24*math.sin(angle))
        p.polygon(((x,y-3),(x+2,y),(x,y+3),(x-2,y)),fill=(*rgb(key),155))
    p.ellipse((30,30,34,34),fill=(252,240,207,206))
    canvas.resize(size,Image.Resampling.NEAREST).save(path)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game",type=Path,default=GAME)
    args=parser.parse_args()
    assets=args.game/"assets"
    manifest=json.loads((assets/"manifest.json").read_text())
    paths={}
    for key,data in manifest["items"].items():
        for field in ("icon","art"):
            if data.get(field):
                name=data.get("name",key)
                paths[data[field]]=(item_kind(name),"item:"+name,160 if field=="art" else 48)
    for key,path in manifest["icons"].items():
        paths.setdefault(path,(item_kind(key),"icon:"+key,48))
    for path in (assets/"runitems").glob("*.png"):
        kind="potion" if path.stem.startswith(("p_","e_")) else "rune"
        paths[path.relative_to(assets).as_posix()]=(kind,"run:"+path.stem,64)
    for relative,(kind,key,cap) in paths.items():
        path=assets/relative
        large_icon(path,kind,key,icon_size(path,cap))
    create_cards(assets,manifest["cards"])
    replace_overlays(assets,manifest)
    textures=set(manifest["fxTextures"].values())
    for name in manifest["str"].values():
        source=assets/name
        layers=json.loads(source.read_text())["layers"]
        textures.update((source.parent/tex).relative_to(assets).as_posix()
                        for layer in layers for tex in layer.get("tex",[]))
    for name in sorted(textures):
        fx_texture(assets/name,name)
    (assets/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,separators=(",",":")))
    print(f"{len(paths)} item and skill graphics, {len(manifest['cards'])} cards, {len(textures)} effects.",flush=True)


if __name__=="__main__":
    main()
