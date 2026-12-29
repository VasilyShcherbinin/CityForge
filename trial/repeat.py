"""Execute two independent processes and compare saved evidence."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from wall import digest, require, save

root = Path(sys.argv[1])
root.mkdir(parents=True)
reports = []
images = []
for name in ("first", "second"):
    folder = root / name
    subprocess.run([sys.executable, "trial/wall.py", str(folder)], check=True)
    report = json.loads((folder / "report.json").read_text())
    for file, info in report["artifacts"].items():
        require(digest(folder/file)==info["sha256"], "artifact changed")
    require(not report["publishable"] and report["exit"]==0, "trial state")
    reports.append(report)
    images.append(np.asarray(Image.open(folder/"south.png").convert("RGB"),dtype=float))

a,b = reports
for field in ("inputs","cases","edges","contacts","reload","failures"):
    require(a[field]==b[field],field)
for file in ("settings.json","manifest.json","wall.glb"):
    require(a["artifacts"][file]==b["artifacts"][file],file)
mae = float(np.abs(images[0]-images[1]).mean()/255)
require(mae<=1/255,"repeat")
summary = dict(rgb_mae=mae, worst_volume_error=max(abs(x["volume"]-8.01) for x in a["cases"]),
               worst_section_m=max(s["error_m"] for x in a["cases"] for s in x["sections"]),
               worst_pixel_error=max(abs(x-y) for edge in a["edges"]
                                     for x,y in zip(edge["expected"],edge["observed"])),
               reports=[digest(root/n/"report.json") for n in ("first","second")])
save(root/"comparison.json",summary)
print(summary)
