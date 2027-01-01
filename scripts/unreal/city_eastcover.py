"""Mixed ground and vegetation returns. The individual labels remain provisional."""

import json
from functools import cache
from pathlib import Path

from city_eastservice import Plot

REGISTER = json.loads(Path("studies/city-pass/eastcover.json").read_bytes())
KEYS = REPLACE = set(REGISTER)


@cache
def surveyed():
    v = json.loads(Path("runs/v2/glb/CityForge/report.json").read_bytes())
    return {r["id"]: r for r in v["extension"] + v["buildings"] if r["id"] in KEYS}


def build(m, key):
    obj = Plot(surveyed()[key], REGISTER[key])
    obj.generate(REGISTER[key])
    for role, parts in obj.parts.items():
        m.parts[role].extend(parts)
