"""Package only explicitly listed inputs. Run after verify.py and textures.py."""

import hashlib
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
project = ROOT / "unreal/CityForge"
sys.path.insert(0, str(project / "Content/Python"))
from cityforge_import import check


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def bundle(build, data, out):
    out.mkdir(parents=True, exist_ok=True)
    report = json.loads((build / "report.json").read_text())
    manifest = json.loads((data / "manifest.json").read_text())
    if (
        digest(build / "model.glb") != manifest["model"]
        or report["glb_sha256"] != manifest["model"]
        or report["triangles"] != manifest["triangles"]
    ):
        raise ValueError("Build mismatch")
    outputs = []
    for name in ("OceanVillage-UE", "Southampton-UE", "Southampton-GLB"):
        path = out / (name + ".zip")
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=5) as z:
            z.write(ROOT / "docs/UNREAL_HANDOVER.md", "CityForge/START_HERE.md")
            if name.endswith("GLB"):
                for f in ("model.glb", "report.json"):
                    z.write(build / f, "CityForge/" + f)
            else:
                for f in (
                    "CityForge.uproject",
                    "Config/DefaultEngine.ini",
                    "Content/Python/cityforge_import.py",
                ):
                    z.write(project / f, "CityForge/" + f)
                full = name == "Southampton-UE"
                files, maps = check(data, full)
                for item in files + list(maps.values()):
                    z.write(data / item["file"], "CityForge/Data/" + item["file"])
                z.write(data / "textures.json", "CityForge/Data/textures.json")
                info = dict(
                    manifest, files=files, triangles=sum(x["triangles"] for x in files)
                )
                if not full:
                    info["buildings"] = sum(
                        abs(b["target"][0]) < 480 and abs(b["target"][1]) < 460
                        for b in report["buildings"] + report["extension"]
                    )
                z.writestr(
                    "CityForge/Data/manifest.json", json.dumps(info, indent=2) + "\n"
                )
        with zipfile.ZipFile(path) as z:
            if z.testzip():
                raise ValueError(path)
        outputs.append(f"{digest(path)}  {path.name}\n")
    (out / "SHA256SUMS.txt").write_text("".join(outputs))


if __name__ == "__main__":
    bundle(*(Path(arg) for arg in sys.argv[1:]))
