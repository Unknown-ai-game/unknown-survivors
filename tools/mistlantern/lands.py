"""Build original Mistlantern terrain, prop meshes, overview art, and ambience."""

import argparse
from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

from audio import RATE, pcm_wave


GAME = Path(__file__).resolve().parents[2] / "ro-survivors-frontend-2026-12-02"
TILE = 64
ATLAS_W = 8 * TILE
ATLAS_H = 8 * TILE
NATURAL = ("field", "forest", "shore")


@dataclass(frozen=True)
class Land:
    name: str
    kind: str
    hues: tuple
    sky: str


LANDS = {
    "prt_fild08": Land("Goldreed Meadows", "field", ("#618957", "#a29859", "#b89a69", "#397c77"), "#b7d6b7"),
    "prontera": Land("Glimmerford", "town", ("#648264", "#8c9691", "#b5a58f", "#3c7b7d"), "#b4d1c6"),
    "prontera_plaza": Land("Lanterncourt", "town", ("#709366", "#8c9691", "#b6aa92", "#407e7e"), "#b4d1c6"),
    "pay_fild08": Land("Juniperwild", "forest", ("#4a775c", "#648154", "#a38964", "#437d71"), "#95bca1"),
    "prontera_field": Land("The Windrows", "field", ("#6a8e4e", "#839a55", "#b19b63", "#4b847b"), "#c1d4a7"),
    "payon_field": Land("Featherfern Reach", "forest", ("#476a62", "#587b57", "#987d63", "#38767a"), "#8eaaa2"),
    "payon_cave": Land("Hollowglass Caverns", "cave", ("#46566b", "#2e3f55", "#545a69", "#397688"), "#182a3b"),
    "sunken_deck": Land("Brinecut Docks", "ship", ("#65514a", "#99725a", "#b59a72", "#386d83"), "#799cb3"),
    "sunken": Land("Galehollow Wreck", "ship", ("#58464a", "#8a6750", "#a98c6a", "#336475"), "#58748b"),
    "prt_throne": Land("Flintward Keep", "castle", ("#776a75", "#999189", "#8e4c4e", "#414b61"), "#8c8e96"),
    "prt_sewer": Land("Siltgate Sluice", "sewer", ("#536263", "#716d64", "#9d946f", "#42726b"), "#334c53"),
    "endless": Land("The Umbral Stair", "castle", ("#555568", "#7c7a8d", "#80628f", "#333d5b"), "#5a556e"),
    "festival": Land("Mothlight Orchard", "town", ("#78975c", "#9f947b", "#baa379", "#567d79"), "#b7cc91"),
    "byalan_field": Land("Glasswater Causeway", "shore", ("#617d73", "#769592", "#9c9e7e", "#367b8d"), "#91bcc2"),
    "geffen_field": Land("Silverwind Downs", "field", ("#55785f", "#6d886f", "#a28d71", "#417680"), "#9eafa9"),
    "goblin_camp": Land("Bramblehook Encampment", "forest", ("#66624b", "#7a774f", "#b39668", "#4c685c"), "#a9a482"),
    "goblin_pit": Land("The Briar Crown", "cave", ("#544b60", "#40384d", "#805f64", "#406579"), "#5c5163"),
    "gef_fild08": Land("Runeheather", "field", ("#667d73", "#7d8d67", "#a99772", "#437982"), "#b1c3b2"),
    "gef_fild09_sur": Land("Moonsedge", "forest", ("#466e64", "#638165", "#99876d", "#357472"), "#96b7ad"),
}

THUMBNAILS = {
    "prontera":"prt_fild08", "sewer":"prt_sewer", "sunken":"sunken", "byalan":"byalan_field",
    "payon":"payon_field", "payon_cave":"payon_cave", "prt_castle":"prt_throne",
    "geffen":"geffen_field", "goblin_camp":"goblin_camp", "goblin_throne":"goblin_pit",
    "pyramid":"goblin_pit", "louyang":"festival", "ghostring":"payon_cave",
    "deviling":"gef_fild09_sur", "osiris":"goblin_pit",
}


def color(h):
    return tuple(int(h[i:i+2],16) for i in (1,3,5))


def toned(rgb, factor):
    return tuple(max(0,min(255,round(x*factor))) for x in rgb)


def hashed(text):
    return int.from_bytes(hashlib.blake2s(text.encode(),digest_size=4).digest(),"big")


def tile_texture(base, kind, material, rng):
    xx, yy = np.meshgrid(np.arange(TILE),np.arange(TILE))
    jitter = rng.normal(0,3,(TILE,TILE)) + rng.normal(0,4,(16,16)).repeat(4,0).repeat(4,1)
    img = Image.fromarray(np.clip(np.array(base) + jitter[:,:,None],0,255).astype(np.uint8))
    p = ImageDraw.Draw(img)
    shadow = toned(base,.72)
    gleam = toned(base,1.18)
    if (kind in ("castle","sewer") and material in (0,1,2)) or (kind=="town" and material in (1,2)) or (kind=="cave" and material==1):
        brick = 13 if kind=="town" else 15
        for y in range(1,TILE,brick):
            p.line((0,y,63,y),shadow)
            p.line((0,y+1,63,y+1),gleam)
            for x in range((y//brick)%2*9,TILE,19):
                p.line((x,y,x,min(y+brick,63)),shadow)
    elif kind=="ship" and material!=3:
        for y in range(2,TILE,10):
            p.line((0,y,63,y),shadow)
            p.line((0,y+1,63,y+1),gleam)
            p.line((int(rng.integers(5,18)),y,int(rng.integers(18,20)),min(y+9,63)),shadow)
    elif material==3:
        for y in range(8,62,7):
            for x in (int(rng.integers(0,40)),int(rng.integers(32,60))):
                p.line((x,y,min(x+int(rng.integers(4,12)),63),y),gleam)
    elif kind=="cave":
        for i in range(12):
            x,y=map(int,rng.integers(2,53,2))
            dx,dy=map(int,rng.integers(2,10,2))
            p.line(((x,y), (x+dx,y+1), (x+dx+3,y+dy)),fill=shadow,width=2)
            p.line(((x,y+2), (x+dx,y+3), (x+dx+3,y+dy+2)),fill=gleam)
    else:
        for _ in range(64):
            x,y=map(int,rng.integers(2,62,2))
            if material==2:
                p.point((x,y),shadow if _%3 else gleam)
            else:
                ink=gleam if _%5 else shadow
                p.line((x,y,x+1,y-2),ink)
                if _%17==0 and kind in ("forest","field","shore"):
                    p.line((x,y-3,x+2,y-3),(211,190,113) if _%34 else (219,153,110))
    return img


def build_atlas(land,rng):
    atlas=Image.new("RGB",(ATLAS_W,ATLAS_H))
    for m,h in enumerate(land.hues):
        base=color(h)
        for v in range(8):
            factor=.92+v*.024
            atlas.paste(tile_texture(toned(base,factor),land.kind,m,rng),(v*TILE,m*TILE))
    if land.kind in NATURAL:
        # Shared tile corners keep the path fringe continuous on adjacent tiles.
        fractions = np.linspace(0, 1, TILE)
        x, y = np.meshgrid(fractions, fractions)
        corners = ((1-x)*(1-y), x*(1-y), (1-x)*y, x*y)
        noise = np.sin(x*math.tau*3) * np.sin(y*math.tau*5) * .10
        dirt = np.asarray(atlas.crop((3*TILE, 2*TILE, 4*TILE, 3*TILE)), dtype=float)
        for material in (0, 1):
            grass = np.asarray(atlas.crop((3*TILE, material*TILE, 4*TILE, (material+1)*TILE)), dtype=float)
            for mask in range(16):
                weight = sum(corner * bool(mask & (1 << i)) for i, corner in enumerate(corners))
                alpha = np.clip((weight + noise - .19) / .62, 0, 1)[:, :, None]
                blended = Image.fromarray((grass * (1-alpha) + dirt * alpha).astype("u1"))
                atlas.paste(blended, ((mask % 8)*TILE, (4+material*2+mask//8)*TILE))
    return atlas


def feather_paths(rows, variants):
    path = (rows == 2).astype("u1")
    padded = np.pad(path, 1, mode="edge")
    h, w = rows.shape
    votes = sum(padded[y:y+h+1, x:x+w+1] for y in (0, 1) for x in (0, 1))
    # A corner belongs to the path if at least half of its cells are road.
    inside = votes >= 2
    mask = inside[:-1, :-1] + inside[:-1, 1:] * 2 + inside[1:, :-1] * 4 + inside[1:, 1:] * 8
    fringe = (rows != 3) & (mask != 0) & (mask != 15)
    return np.where(fringe, 4 + np.minimum(rows, 1)*2 + mask//8, rows), np.where(fringe, mask % 8, variants)


def ground_plan(land,w,h,rng,key):
    yy,xx=np.mgrid[:h,:w]
    X=(xx+.5)/w-.5
    Y=(yy+.5)/h-.5
    kind=land.kind
    scatter=rng.normal(0,.14,(h,w))
    swell=np.sin(X*20+np.sin(Y*11))+np.cos(Y*18-X*9)
    grids=np.where(swell+scatter>.36,0,1)
    walk=np.ones((h,w),dtype=np.uint8)
    curve=.17*np.sin(7*Y)+.072*np.cos((Y+.13)*16)
    if kind in ("field","forest"):
        road=(abs(X-curve)<.030)|(abs(Y+.21-.10*np.sin(X*11))<.022)
        stream=abs(X-.32-.07*np.cos(12*Y))<.020
        ford=abs(Y-.14)<.035
        grids=np.where(stream&~ford,3,grids)
        grids=np.where(road|(stream&ford),2,grids)
        walk[stream&~ford]=0
    elif kind=="shore":
        tide=X+.075*np.sin(11*Y)
        grids=np.where(tide>.26,3,np.where(tide>.16,2,grids))
        grids[np.abs(Y-.05)<.04]=2
        walk[(tide>.26)&(abs(Y-.05)>=.04)]=0
    elif kind=="town":
        radial=np.hypot(X*1.06,Y)
        grids=np.where(radial<.39,1,0)
        grids[(abs(X)<.09)|(abs(Y+.025)<.06)|(abs(radial-.29)<.039)] = 2
        court=np.hypot(X+.002,Y+.11)
        grids[court<.11]=1
        grids[(court>.072)&(court<.081)]=2
    elif kind=="castle":
        hall=(abs(X)<.33)|(abs(Y)<.13)
        grids=np.where(hall,np.where((xx//6+yy//6)%2,0,1),3)
        cross=(abs(X)<.085)|(abs(Y-.16)<.046)
        grids[cross&hall]=2
        walk[~hall]=0
    elif kind=="cave":
        ridge=.16*np.sin(9*Y)+.07*np.cos(14*Y)
        chambers=(abs(X-ridge)<.30)|(np.hypot(X+.23,Y-.19)<.22)|(np.hypot(X-.19,Y+.26)<.24)
        path=abs(X-ridge)<.082
        grids=np.where(chambers,np.where(path,2,0),1)
        pool=chambers & (abs(X+.23)<.075) & (Y>-.26)&(Y<.15) & ~path
        grids[pool]=3
        walk[~chambers|pool]=0
    elif kind=="ship":
        if key == "sunken":
            # The wreck has two separate hulls reached through named story portals.
            west = ((xx-42)/39)**2 + ((yy-48)/57)**2 < 1
            east = ((xx-154)/44)**2 + ((yy-55)/46)**2 < 1
            captain = ((xx-151)/16)**2 + ((yy-32)/11)**2 < 1
            bulkhead = (yy>=41)&(yy<=47)&(abs(xx-151)<22)
            deck = west | (east & ~bulkhead) | captain
        else:
            deck=np.maximum(abs(X)*1.12,abs(Y)*.92)<.415
        grids=np.where(deck,np.where((xx//5+yy//18)%3==0,1,0),3)
        grids[deck & ((abs(Y)<.05)|((xx%23)<2))]=2
        walk[~deck]=0
    else:
        drain=(abs(X-curve)>.19)&(abs(X-curve)<.25)
        bridge=abs(((Y+.5)*4)%1-.5)<.16
        grids=np.where(drain&~bridge,3,np.where(abs(X-curve)<.10,2,1))
        walk[drain&~bridge]=0
    # Give the participant generous entry space at the middle and leave a border.
    if key != "sunken":
        walk[(abs(X)<.16)&(abs(Y)<.13)]=1
    walk[:2,:]=walk[-2:,:]=0
    walk[:,:2]=walk[:,-2:]=0
    variants=np.clip(((1+swell/2)*2.8+2+scatter*7).astype(int),0,7)
    return grids,variants,walk


def tex_coords(rows,variants):
    u=(variants*TILE+1.5)/ATLAS_W
    v=(rows*TILE+1.5)/ATLAS_H
    U=u+(TILE-3)/ATLAS_W
    V=v+(TILE-3)/ATLAS_H
    return np.stack((u,v,U,v,u,V,U,V),axis=-1).astype("<f4")


def cube(mesh, material, x,y,z,w,h,d):
    # Model units use downward Y, so the top sits at a negative coordinate.
    points=[(x,y,z),(x+w,y,z),(x+w,y,z+d),(x,y,z+d),
            (x,y-h,z),(x+w,y-h,z),(x+w,y-h,z+d),(x,y-h,z+d)]
    for a,b,c,d in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):
        for vertex,uv in ((a,(0,1)),(b,(1,1)),(c,(1,0)),(a,(0,1)),(c,(1,0)),(d,(0,0))):
            mesh.setdefault(material,[]).extend((*points[vertex],*uv))


def pyramid(mesh,material,x,y,z,half,height,tip=0):
    base=[(x-half,y,z-half),(x+half,y,z-half),(x+half,y,z+half),(x-half,y,z+half)]
    top=(x+tip,y-height,z)
    for i in range(4):
        for point,uv in ((base[i],(0,1)),(base[(i+1)%4],(1,1)),(top,(.5,0))):
            mesh.setdefault(material,[]).extend((*point,*uv))


def conifer_layer(mesh, material, x, y, z, radius, height, phase):
    ring = []
    for i in range(16):
        angle = phase + i * math.tau / 16
        spread = radius * ((.62, 1, .68, .87)[i % 4])
        ring.append((x + spread*math.cos(angle), y+radius*.14*(i % 3), z + spread*math.sin(angle)))
    tip = (x + radius*.12, y-height, z-radius*.12)
    for i, end in enumerate(ring):
        start = ring[i-1]
        for point, uv in ((start, (0, 1)), (end, (1, 1)), (tip, (.5, 0))):
            mesh.setdefault(material, []).extend((*point, *uv))


def prop_library():
    fir={};cube(fir,0,-2,0,-2,4,29,4)
    for i, (x,y,z,spread,height) in enumerate(((0,-11,0,16,21),(-2,-18,1,13,23),
                                                (1,-27,-2,11,20),(-1,-36,0,7,16))):
        conifer_layer(fir,1+i%2,x,y,z,spread,height,i*.17)
    boulder={};pyramid(boulder,7,0,0,0,8,8,-2);pyramid(boulder,7,7,0,4,5,5,1)
    lantern={};cube(lantern,0,-1.2,0,-1.2,2.4,19,2.4)
    cube(lantern,4,-3,-18,-3,6,7,6);pyramid(lantern,0,0,-25,0,4,4)
    wall={};cube(wall,3,-15,0,-5,30,18,10)
    for x in (-15,-3,9): cube(wall,3,x,-18,-5,6,4,10)
    pillar={};cube(pillar,3,-5,0,-5,10,4,10);cube(pillar,3,-3,-4,-3,6,24,6)
    cube(pillar,3,-6,-27,-6,12,4,12);cube(pillar,4,-2,-31,-2,4,5,4)
    crystals={}
    for x,z,w,h in ((0,0,6,21),(7,3,4,13),(-4,5,4,10)):
        cube(crystals,5,x-w/2,0,z-w/2,w,h*.51,w)
        pyramid(crystals,5,x,-h*.51,z,w/2,h*.49,1)
    awning={};cube(awning,0,-12,0,-7,24,8,14)
    for x in (-11,9):
        for z in (-6,5): cube(awning,0,x,-7,z,2,13,2)
    cube(awning,6,-13,-20,-9,26,3,18)
    beacon={};cube(beacon,3,-16,0,-15,32,3,30);cube(beacon,3,-12,-3,-11,24,3,22)
    cube(beacon,3,-8,-6,-8,16,14,16);cube(beacon,4,-5,-19,-5,10,12,10)
    pyramid(beacon,0,0,-31,0,8,7)
    crate={};cube(crate,0,-7,0,-7,14,11,14);cube(crate,0,4,0,0,12,9,10)
    return (fir,boulder,lantern,wall,pillar,crystals,awning,beacon,crate)


def place_props(land,walk,rng,map_id,start):
    h,w=walk.shape
    locations=[]
    def put(kind,x,y,scale=1,rot=0):
        if 3<x<w-3 and 3<y<h-3:
            locations.append((kind,x,y,scale,rot))
    def random_props(number,kinds,central=.14):
        for _ in range(number):
            x,y=rng.uniform(4,[w-4,h-4])
            if (abs(x/w-.5)<central and abs(y/h-.5)<central) or not walk[int(y),int(x)]:
                continue
            put(int(rng.choice(kinds)),x,y,float(rng.uniform(.63,1.22)),float(rng.uniform(0,359)))
    if land.kind=="town":
        put(7,w*.50,h*.427,1.22)
        for rel_x,rel_y in ((-.10,-.065),(.10,-.065),(-.08,.073),(.085,.070)):
            put(2,w*(.50+rel_x),h*(.50+rel_y),.78)
        for xside in (.24,.76):
            for yside in (.24,.69,.82):
                put(6,w*xside,h*yside,.92,180 if xside>.5 else 0)
        for i in range(12):
            angle=i*math.tau/12
            put(2,w*(.5+.28*math.cos(angle)),h*(.5+.28*math.sin(angle)),1.03)
        random_props(32,(0,1),.27)
    elif land.kind=="castle":
        for x in (.18,.82):
            for y in np.linspace(.21,.81,7):
                put(3,w*x,h*y,1,90)
        for x in (.39,.61):
            for y in np.linspace(.23,.78,7):
                put(4,w*x,h*y,.82)
        if map_id!="endless": put(7,w*.5,h*.30,1.22)
        random_props(24,(2,8),.25)
    elif land.kind=="cave":
        random_props(180,(5,5,1),.18)
    elif land.kind in ("ship","sewer"):
        random_props(90,(8,8,2,4),.15)
    else:
        random_props(240 if land.kind=="forest" else 144,(0,0,0,1,2),.115)
    if land.kind != "town":
        entry_x,entry_y = (start[0]/2,start[1]/2) if start else (w/2,h/2)
        near={
            "field": (0,1,0,2,0,1), "forest": (0,0,1,0,2,0),
            "castle": (4,2,4,3,2,4), "cave": (5,1,5,1,5,5),
            "shore": (1,2,1,8,2,8), "ship": (8,2,8,4,8,2),
            "sewer": (4,8,2,8,4,2),
        }[land.kind]
        for (x,y),kind in zip(((-6,-2),(-6,4),(5,-4),(8,1),(4,4),(0,-7)),near):
            put(kind,entry_x+x,entry_y+y,.72 if kind==0 else .88,22+x*3)
        if land.kind in ("castle","cave"):
            left,right = ((3,4) if land.kind=="castle" else (1,5))
            for i,y in enumerate(range(-10,14,4)):
                x=8+math.sin(i*.9)*2
                put(left,entry_x-x,entry_y+y,1.31,77+i*5)
                put(right,entry_x+x,entry_y+y,1.18,18+i*7)
    return locations


def render_models(folder,land,locations,w,h):
    definitions=[]
    geometry=[]
    for prop in prop_library():
        chunks=[]
        for mat,vertices in sorted(prop.items()):
            chunks.append({"tex":mat,"offset":len(geometry),"count":len(vertices)//5})
            geometry.extend(vertices)
        definitions.append({"meshes":chunks})
    colors=("#735238","#36543c","#65805a","#91938f","#e3ba66","#67aabb","#985c52","#696a68")
    textures=[]
    for i,hue in enumerate(colors):
        out=f"prop-{i}.png"
        kind=["ship","forest","field","castle","town","shore","ship","cave"][i]
        tile_texture(color(hue),kind,0,np.random.default_rng(hashed(out))).save(folder/out)
        textures.append(out)
    np.asarray(geometry,dtype="<f4").tofile(folder/"models.bin")
    models={"textures":textures,"models":definitions,
            "instances":[{"m":kind,"pos":[round((x-w/2)*10,3),0,round((h/2-y)*10,3)],
                          "rot":[0,round(rot,2),0],"scale":[round(scale,3)]*3}
                         for kind,x,y,scale,rot in locations],
            "light":{"longitude":47,"latitude":55,"ambient":[.73,.73,.78],
                     "diffuse":[.52,.49,.43]}}
    (folder/"models.json").write_text(json.dumps(models,separators=(",",":")))


def minimap(land,rows,variants,locations,walk):
    hue=np.array([color(x) for x in land.hues],dtype=np.float32)
    shading=(.79+variants*.047) * np.where(walk,.99,.78)
    img=Image.fromarray(np.clip(hue[rows]*shading[:,:,None],0,255).astype(np.uint8))
    img=img.resize((512,512),Image.Resampling.NEAREST)
    h,w=rows.shape
    p=ImageDraw.Draw(img)
    for prop,x,y,scale,_ in locations:
        X=x*512/w
        Y=y*512/h
        R=scale*(5 if prop in (0,6,7) else 3)
        shade=("#365846","#444c46","#e0b96b","#50535e","#e5bb6e","#78bcbf","#b57555","#f8ce78","#694f3d")[prop]
        p.ellipse((X-R,Y-R,X+R,Y+R),fill=shade)
    return img


def ambience(key,land,folder,rng):
    length=5
    count=RATE*length
    t=np.arange(count)/RATE
    deep=sum(np.sin(2*math.pi*(int(rng.integers(3,190))/length)*t+float(rng.uniform(0,6.2)))*rng.uniform(.002,.007) for _ in range(14))
    foam=rng.normal(0,1,count)
    low=sum(np.roll(foam,i) for i in range(42))/42
    rain=.16*low*(.77+.23*np.sin(2*math.pi*.4*t))
    splash=.05*np.sin(2*math.pi*(.2*round(85*5))*t)*np.power(np.sin(math.pi*.6*t),18)
    y=deep+rain+(splash if land.kind in ("shore","sewer","cave","ship") else 0)
    pcm_wave(str(folder/"windbed.wav"),y)
    (folder/"ambient.json").write_text(json.dumps({"files":["windbed.wav"],
        "emitters":[{"s":0,"pos":[0,0,0],"vol":.25,"range":2200,"cycle":5}]}))


def generate(folder,land,source,key):
    folder.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(hashed("mistlantern-land:"+key))
    w,h=source["width"],source["height"]
    atlas=build_atlas(land,rng)
    atlas.save(folder/"atlas.png")
    rows,variants,walk=ground_plan(land,w,h,rng,key)
    warps=source.get("warps",[])
    for warp in warps:
        for endpoint in ("from", "to"):
            x,y=(int(n//2) for n in warp[endpoint])
            walk[y-2:y+3,x-2:x+3]=1
            rows[y-2:y+3,x-2:x+3]=2
    start=source.get("start")
    if start or source.get("center"):
        x,y=(n//2 for n in start) if start else (w//2+round(source["center"][0]/10), h//2+round(source["center"][1]/10))
        if not walk[y,x]:
            # Bring isolated entries onto the nearest traversable area.
            floors = np.argwhere(walk)
            target_y,target_x = min(floors,key=lambda cell: (cell[0]-y)**2+(cell[1]-x)**2)
            steps = max(abs(target_y-y),abs(target_x-x))+1
            for row,col in zip(np.linspace(y,target_y,steps,dtype=int),np.linspace(x,target_x,steps,dtype=int)):
                walk[max(2,row-2):min(h-2,row+3),max(2,col-2):min(w-2,col+3)]=1
                rows[max(2,row-2):min(h-2,row+3),max(2,col-2):min(w-2,col+3)]=2
        walk[max(2,y-7):min(h-2,y+8),max(2,x-7):min(w-2,x+8)]=1
    uv_rows,uv_variants = feather_paths(rows,variants) if land.kind in NATURAL else (rows,variants)
    tex_coords(uv_rows,uv_variants).tofile(folder/"cells.bin")
    np.zeros((h,w,4),dtype="<f4").tofile(folder/"heights.bin")
    walk.repeat(2,0).repeat(2,1).astype("u1").tofile(folder/"walk.bin")
    np.zeros((2*h,2*w,4),dtype="<f4").tofile(folder/"altitude.bin")
    if key=="endless":
        border=[]
        for (x,y),(X,Y) in (((2,2),(w-2,2)),((w-2,2),(w-2,h-2)),
                             ((w-2,h-2),(2,h-2)),((2,h-2),(2,2))):
            border.extend([x,y,0,X,Y,0,x,y,-14,X,Y,-14,.01,.26,.11,.26,.01,.49,.11,.49])
        np.array(border,dtype="<f4").tofile(folder/"walls.bin")
    else:
        (folder/"walls.bin").write_bytes(b"")
    locations=place_props(land,walk,rng,key,start)
    day=214 if land.kind in (*NATURAL,"town") else 194
    shadow=Image.fromarray(np.uint8(day+8*np.cos(variants))).resize((w*4,h*4),Image.Resampling.BILINEAR)
    paint=ImageDraw.Draw(shadow)
    for prop,x,y,scale,_ in locations:
        radius=(8 if prop in (0,3,6,7) else 4)*scale
        px,py=x*4+radius*.55,y*4+radius*.3
        paint.ellipse((px-radius,py-radius*.65,px+radius,py+radius*.65),fill=day-43)
    shadow.filter(ImageFilter.GaussianBlur(2)).convert("RGB").save(folder/"shadow.png")
    Image.new("RGB",(w,h)).save(folder/"light.png")
    render_models(folder,land,locations,w,h)
    preview=minimap(land,rows,variants,locations,walk)
    preview.save(folder/"minimap.png")
    ambience(key,land,folder,rng)
    data={"name":key,"models":"models.json","ambient":"ambient.json","collision":{"file":"walk.bin","w":w*2,"h":h*2},
          "altitude":{"file":"altitude.bin","w":w*2,"h":h*2},"width":w,"height":h,"lightmapCell":6,
          "atlas":"atlas.png","cells":"cells.bin","heights":"heights.bin","walls":"walls.bin",
          "zoom":10,"shadow":"shadow.png","light":"light.png","minimap":"minimap.png"}
    if start:
        data["start"]=start
    if warps:
        data["warps"]=warps
    if "center" in source:
        data["center"]=source["center"]
    if key=="endless":
        themes=[]
        for index,theme in enumerate(("prontera","sewer","sunken","byalan","payon","payon_cave")):
            fname=f"theme-{theme}.bin"
            tex_coords((rows+index)%4,(variants+index*2)%8).tofile(folder/fname)
            themes.append({"id":theme,"cells":fname})
        data["themes"]=themes
    (folder/"map.json").write_text(json.dumps(data,separators=(",",":")))
    return preview


def thumbnail(preview,land,target,code):
    # Terrain-derived map card with an old survey chart border.
    card=ImageOps.fit(preview,(480,270),Image.Resampling.NEAREST,centering=(.50,.53)).convert("RGB")
    colors=ImageDraw.Draw(card)
    colors.rectangle((13,13,466,256),outline="#302f34",width=3)
    colors.rectangle((15,15,464,254),outline="#ecd2a0",width=1)
    for x,y in ((26,26),(454,26),(26,244),(454,244)):
        colors.polygon(((x,y-5),(x+5,y),(x,y+5),(x-5,y)),fill="#e7bb76")
    card.save(target,quality=91,optimize=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game",type=Path,default=GAME)
    cfg=parser.parse_args()
    root=cfg.game/"assets"
    manifest=json.loads((root/"manifest.json").read_text())
    assert LANDS.keys()==manifest["maps"].keys()
    previews={}
    for key,land in LANDS.items():
        source=json.loads((root/manifest["maps"][key]).read_text())
        folder=root/"mistlantern"/"lands"/key
        previews[key]=generate(folder,land,source,key)
        manifest["maps"][key]=(folder/"map.json").relative_to(root).as_posix()
        print(key,land.kind,land.name,flush=True)
    for name,source in THUMBNAILS.items():
        thumbnail(previews[source],LANDS[source],root/"stages"/(name+".jpg"),name)
    (root/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,separators=(",",":")))
    print(f"{len(LANDS)} original terrain sets and ambient loops.",flush=True)


if __name__=="__main__":
    main()
