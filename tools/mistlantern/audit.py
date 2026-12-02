"""Audit physical files and required asset links in the Mistlantern build."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import wave

from audio import SCORES
from lands import LANDS
from people import UNIFORMS

GAME = Path(__file__).resolve().parents[2] / "ro-survivors-frontend-2026-12-02"
ASSETS = GAME / "assets"
EXT = re.compile(r"^(?:[\w.%+-]+/)+[\w.%+-]+\.(?:png|wav|mp3|json|jpg)$")


def leaves(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for entry in node.values():
            yield from leaves(entry)
    elif isinstance(node, list):
        for entry in node:
            yield from leaves(entry)


def check_terrain(source):
    data=json.loads(source.read_text())
    w,h=data["width"],data["height"]
    folder=source.parent
    for field,count in (("cells",8),("heights",4)):
        assert (folder/data[field]).stat().st_size==w*h*count*4, (source,field)
    walk=(folder/data["collision"]["file"]).read_bytes()
    assert len(walk)==w*h*4 and set(walk)=={0,1}, source
    assert (folder/data["altitude"]["file"]).stat().st_size==w*h*64, source
    points = [data.get("start",[w,h])]
    points.extend(warp[end] for warp in data.get("warps",[]) for end in ("from","to"))
    for point in points:
        x,y=map(int,point)
        assert walk[y*w*2+x], (source,point)
    models=json.loads((folder/data["models"]).read_text())
    floats=(folder/"models.bin").stat().st_size//4
    for mesh in (mesh for model in models["models"] for mesh in model["meshes"]):
        assert mesh["offset"]+mesh["count"]*5<=floats and mesh["tex"]<len(models["textures"]), (source,mesh)


def check():
    m=json.loads((ASSETS/"manifest.json").read_text())
    assert m["bgm"].keys()==SCORES.keys()
    assert m["maps"].keys()==LANDS.keys()
    assert m["characters"]["bodies"].keys()==UNIFORMS.keys()
    references={entry for entry in leaves(m) if EXT.fullmatch(entry)}
    missing=[]
    for entry in sorted(references):
        if not (ASSETS/entry).is_file():
            missing.append(entry)
    for entry in sorted(references):
        if not entry.endswith(".json"):
            continue
        source=ASSETS/entry
        data=json.loads(source.read_text())
        values=[data.get(k) for k in ("image","palette","models","ambient","atlas","cells","heights","walls","minimap","light","shadow")]
        values.extend(tex for layer in data.get("layers",[]) for tex in layer.get("tex",[]))
        values.extend(row["cells"] for row in data.get("themes",[]))
        for name in ("collision","altitude"):
            if data.get(name):
                values.append(data[name]["file"])
        if data.get("models"):
            mdl=json.loads((source.parent/data["models"]).read_text())
            values.extend(mdl["textures"]+["models.bin"])
        if data.get("ambient"):
            ambient=json.loads((source.parent/data["ambient"]).read_text())
            values.extend(ambient["files"])
        missing.extend(str((source.parent/file).relative_to(ASSETS)) for file in values if file and not (source.parent/file).is_file())
    assert not missing, missing
    for reference in m["maps"].values():
        check_terrain(ASSETS/reference)
    for reference in m["sounds"].values():
        with wave.open(str(ASSETS/reference)) as sound:
            assert sound.getnframes()>0 and sound.getframerate()==24000
    for reference in m["bgm"].values():
        assert (ASSETS/reference).read_bytes()[:3]==b"ID3"
    baseline=subprocess.check_output(["git","ls-tree","-rz","HEAD","--",str(ASSETS.relative_to(GAME.parent))],cwd=GAME.parent)
    same=[]
    for row in baseline.split(b"\0"):
        if not row:
            continue
        meta,name=row.split(b"\t",1)
        file=GAME.parent/name.decode()
        if not file.is_file() or file.suffix.lower() not in (".png",".jpg",".wav",".mp3",".bin",".svg"):
            continue
        raw=file.read_bytes()
        val=hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest().encode()
        if meta.endswith(val):
            same.append(file.relative_to(ASSETS).as_posix())
    print("Active maps, BGM, sounds, body forms, and sprite families:",
          len(m["maps"]),len(m["bgm"]),len(m["sounds"]),len(m["characters"]["bodies"]),len(m["sprites"]))
    print("Direct asset links verified:",len(references))
    print("Unchanged asset bytes in working tree:",dict(Counter(x.split("/")[0] for x in same)))
    if same:
        print(", ".join(same[:18]))


if __name__=="__main__":
    check()
