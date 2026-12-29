"""Probe rejection paths as separate processes against a successful trial."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from wall import (Manifest, build, glb_json, mapping, measure, read_arrays,
                  render, require, save)

cases = {
    "filled": ("s0_window_2", 1),
    "count": ("array descriptor", 1),
    "oversized": ("array size", 1),
    "missing_buffer": ("buffer", 1),
    "missing_blender": ("renderer_missing", 1),
    "timeout": ("timeout", 124),
    "primitive": ("primitive", 1),
}


def probe(root, case):
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        manifest = Manifest.model_validate_json((root/"manifest.json").read_bytes())
        if case == "filled":
            measure(build(.00001,0,filled=True),0)
        elif case in ("count","oversized"):
            read_arrays(root/("meshes.npz" if case=="count" else "oversized.npz"),(25,48))
        elif case == "missing_buffer":
            glb_json(root/"missing.glb")
        elif case == "primitive":
            mapping(root/"wall.glb",manifest.model_copy(update={"primitive":1}))
        elif case == "missing_blender":
            render(str(work/"absent"),work,1)
        elif case == "timeout":
            render("blender",work,.001)


if len(sys.argv)==3:
    try:
        probe(Path(sys.argv[1]),sys.argv[2])
    except ValueError as error:
        print(json.dumps({"diagnostic":str(error),"publishable":False}))
        sys.exit(124 if str(error)=="timeout" else 1)
else:
    root = Path(sys.argv[1])
    results = {}
    for case,(reason,code) in cases.items():
        result = subprocess.run([sys.executable,__file__,str(root),case],
                                capture_output=True,text=True)
        require(result.returncode==code,result.stderr or case)
        data = json.loads(result.stdout)
        require(data==dict(diagnostic=reason,publishable=False),case)
        results[case]=dict(exit=result.returncode,**data)
    save(root.parent/(root.name+"-failures.json"),results)
