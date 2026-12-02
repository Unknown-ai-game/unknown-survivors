"""Refresh the Mistlantern service-worker revisions and content sizes."""

import base64
from hashlib import sha256
import json
from pathlib import Path
import re


GAME = Path(__file__).resolve().parents[2] / "ro-survivors-frontend-2026-12-02"


def update():
    worker = GAME / "sw.js"
    script = worker.read_text()
    encoded = re.search(r"const PRECACHE = JSON.parse\(atob\('([^']+)'\)\)", script)[1]
    included = {name for name, size in json.loads(base64.b64decode(encoded))}
    included.update(("mistlantern.css", "mistlantern.js", "mistlantern-pages.css",
                     "splash/mistlantern.jpg", "splash/mistlantern-mask.png",
                     "splash/mistlantern-share.jpg"))
    shell = sha256()
    table = []
    for name in sorted(included):
        raw = (GAME / name).read_bytes()
        shell.update(name.encode() + b"\0" + sha256(raw).digest())
        table.append([name, len(raw)])
    assets = sha256()
    for file in sorted((GAME / "assets").rglob("*")):
        if file.is_file():
            assets.update(file.relative_to(GAME).as_posix().encode() + b"\0" + sha256(file.read_bytes()).digest())
    updated = base64.b64encode(json.dumps(table,separators=(",",":")).encode()).decode()
    script = script.replace(f"atob('{encoded}')",f"atob('{updated}')")
    for name, digest in (("SHELL",shell),("ASSETS",assets)):
        line = f"const {name} = 'ro-mistlantern-{name.lower()}-{digest.hexdigest()[:12]}';"
        script = re.sub(rf"const {name} = '[^']+';",lambda _:line,script,count=1)
    worker.write_text(script)
    print(f"Revised {len(table)} shell files and refreshed the assets cache key.")


if __name__ == "__main__":
    update()
