"""Generate the reviewed wire schemas in the repository root."""

import json
from pathlib import Path

from . import DOCUMENTS


def snapshot(cls):
    return json.dumps(cls.model_json_schema(), sort_keys=True, indent=2) + "\n"


if __name__ == "__main__":
    for cls in DOCUMENTS:
        (Path("schemas") / (cls.__name__ + ".schema.json")).write_text(snapshot(cls))
