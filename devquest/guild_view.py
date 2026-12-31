"""Build the offline guild from the same state as the README panels."""
from base64 import b64encode
from functools import lru_cache
import json
from pathlib import Path
import re
from zipfile import ZipFile

import guild

ROOT = Path(__file__).resolve().parent
ATLAS = json.loads((ROOT / "atlas.json").read_text(encoding="utf8"))


def weapon(player, tech):
    return ATLAS["weapons"][player["image"]] + " " + ATLAS["trails"][tech]["suffix"]


def url(mime, data):
    return "data:image/" + mime + ";base64," + b64encode(data).decode("ascii")


@lru_cache(maxsize=1)
def assets():
    art = {}
    for name in ("forms", "arms", "extras", "miniatures"):
        with ZipFile(ROOT / (name + ".zip")) as archive:
            for entry in archive.namelist():
                if name == "miniatures" and not entry.startswith(("pet-", "owl-", "aid-", "outfit-", "relic-")):
                    continue
                art[Path(entry).stem] = url("webp" if entry.endswith(".webp") else "jpeg", archive.read(entry))
    return art


def build(folder, player, party, user, date, level, points, floor, target, badges, levels, xp, proof, steps):
    if not re.fullmatch(r"[A-Za-z0-9-]+", user):
        raise ValueError("Invalid profile owner")
    trails = ATLAS["trails"]
    if list(trails) != list(levels):
        raise ValueError("Check the order of trails in atlas.json and trilhas.txt")
    stats = [dict(data, key=t, lv=levels[t], xp=xp[t], proof=sorted(proof[t])) for t, data in trails.items()]
    aides = [dict(guild.GUIDES[tool], tool=tool, count=n, rank=guild.stage(n, guild.GUIDE_MARKS))
             for tool, n in sorted(party["aides"].items(), key=lambda p: (-p[1], p[0])) if n]
    finish = next(label for start, label, color in reversed(guild.FINISHES) if party["active"] >= start)
    profile = dict(party, user=user, cls=list(guild.CLASSES)[player["image"]], sex=int(player["portrait"]=="female"),
                   level=level, points=points, floor=floor, target=target, badges=badges, finish=finish,
                   aides=aides, focus=list(trails).index(guild.featured(levels, xp)), xp=steps[1:], bonds=guild.BONDS)
    art = dict(assets(), original=url("svg+xml", (folder/"hero.svg").read_bytes()),
               mobile=url("svg+xml", (folder/"hero-mobile.svg").read_bytes()))
    variables = dict(guild=guild.DATA, stats=stats, types=ATLAS["weapons"], plural=ATLAS["plural"],
                     profile=profile, art=art)
    js = "\n".join("const " + key + "=" + json.dumps(value, separators=(",", ":")).replace("<", "\\u003c") + ";"
                   for key, value in variables.items())
    template = (ROOT/"guild_ui.html").read_text(encoding="utf8")
    controller = (ROOT/"guild_ui.js").read_text(encoding="utf8")
    html = template.replace("{{USER}}", user).replace("{{DATE}}", str(date))
    html = html.replace("{{CONTROLLER}}", controller).replace("{{DATA}}", js)
    (folder/"Guilda.html").write_bytes(html.encode("utf8"))
