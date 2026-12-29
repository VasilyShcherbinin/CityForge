"""Independent wall trial. Run from repo root with a fresh output directory."""
import hashlib
import io
import json
import platform
import resource
import struct
import subprocess
import sys
import time
import zipfile
from pathlib import Path

import manifold3d as md
import numpy as np
import shapely
import trimesh
from PIL import Image
from pydantic import BaseModel, ConfigDict
from shapely.geometry import box, LineString
from shapely.ops import polygonize, unary_union

M = md.Manifold
LIMIT = 64 * 1024**2
AXIS = np.array([[1,0,0],[0,0,1],[0,-1,0]])
HERE = Path(__file__).resolve().parent


class Manifest(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)
    fixture_id: str = "trial_wall"
    glb_hash: str
    wall_node: int
    primitive: int
    openings: tuple[str,...] = ("s0_window_2","s0_door_6")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, obj):
    path.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+"\n")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def checked(solid):
    require(solid.status() == md.Error.NoError, str(solid.status()))
    return solid


def build(margin, angle, filled=False):
    def block(size, offset):
        return M.cube(size).translate(offset).rotate((0,0,angle))

    wall = block((12,.25,3),(0,0,0))
    for x,z,h in [(6,0,2.1),(2,.9,1.2)]:
        if x == 2 and filled:
            continue
        drop = margin if z == 0 else 0
        wall = checked(wall - block((1.2,.25+2*margin,h+drop),(x-.6,-margin,z-drop)))
    raw = wall.to_mesh64()
    v = np.array(raw.vert_properties[:,:3],dtype="<f8")
    f = np.array(raw.tri_verts,dtype="<i8")
    return trimesh.Trimesh(v,f,process=False)


def sections(mesh, angle):
    a = np.radians(angle)
    c,s = np.cos(a),np.sin(a)
    local = mesh.copy()
    local.vertices = mesh.vertices @ np.array([[c,-s,0],[s,c,0],[0,0,1]])
    measurements = []
    for z, intervals in [(.45,[(0,5.4),(6.6,12)]),
                         (1.5,[(0,1.4),(2.6,5.4),(6.6,12)]),
                         (2.55,[(0,12)])]:
        lines = trimesh.intersections.mesh_plane(local,[0,0,1],[0,0,z])
        cross = unary_union(list(polygonize([LineString(np.round(l[:,:2],10)) for l in lines])))
        expected = unary_union([box(x,0,y,.25) for x,y in intervals])
        require(not cross.is_empty,"empty section")
        if z == 1.5:
            require(cross.intersection(box(1.401,0,2.599,.25)).area < 1e-9,"s0_window_2")
        err = cross.boundary.hausdorff_distance(expected.boundary)
        require(err <= .001 and cross.symmetric_difference(expected).area <= .001,"section mismatch")
        measurements.append(dict(z=z,expected=intervals,observed=sorted(
            g.bounds for g in shapely.get_parts(cross)),error_m=err))
    bottom = local.triangles[np.all(np.abs(local.triangles[:,:,2]) < 1e-9,axis=1)]
    floor = unary_union([shapely.Polygon(t[:,:2]) for t in bottom])
    require(floor.intersection(box(5.4,0,6.6,.25)).area < 1e-9 and
            abs(floor.area-2.7)<1e-7,"s0_door_6")
    return measurements


def measure(mesh, angle):
    data = sections(mesh,angle)
    require(mesh.is_volume and mesh.body_count == 1 and abs(mesh.volume-8.01)<=.001,"topology or volume")
    return dict(sections=data,volume=float(mesh.volume),expected_volume=8.01,
                watertight=mesh.is_watertight,consistent=mesh.is_winding_consistent,
                bodies=int(mesh.body_count),status="NoError",precision=str(mesh.vertices.dtype))


def contacts():
    results = []
    for gap in [.0009,.0011]:
        a,b = M.cube(),M.cube().translate((1+gap,0,0))
        distance = a.min_gap(b,.01)
        require((distance<=.001)==(gap<=.001),"contact")
        results.append(dict(gap=gap,measured=distance,contact=distance<=.001))
    for overlap in [0,5e-7,2e-6,None]:
        if overlap is None:
            a,b = M.cube((12,8,8.8)),M.cube((12,8,.2)).translate((0,0,8.8))
        else:
            a,b = M.cube(),M.cube().translate((1-overlap,0,0))
        solid = checked(a ^ b)
        v = solid.volume()
        require(abs(v-(overlap or 0))<1e-10 and (v>1e-6)==((overlap or 0)>1e-6),"overlap")
        results.append(dict(case="roof" if overlap is None else "cube",expected=overlap or 0,
                            measured=v,empty=solid.is_empty(),reject=v>1e-6,status="NoError"))
    return results


def read_arrays(path,counts):
    keys = ["wall_vertices","wall_faces"]
    require(path.stat().st_size<=LIMIT,"archive size")
    with zipfile.ZipFile(path) as archive:
        require(sorted(archive.namelist())==sorted(k+".npy" for k in keys),"members")
        require(sum(i.file_size for i in archive.infolist())<=LIMIT,"archive size")
        for key,count,typ in zip(keys,counts,["<f8","<i8"],strict=True):
            info = archive.getinfo(key+".npy")
            require(info.compress_type==zipfile.ZIP_STORED,"compression")
            with archive.open(info) as f:
                require(np.lib.format.read_magic(f)==(1,0),"version")
                shape,fortran,dtype = np.lib.format.read_array_header_1_0(f)
                require(len(shape)==2 and shape[1]==3 and 0<shape[0]<=LIMIT//24,"array size")
                require(shape[0]==count and not fortran and dtype.str==typ and
                        info.file_size==f.tell()+count*24,"array descriptor")
    with np.load(path,allow_pickle=False) as data:
        v,f = (data[k] for k in keys)
    require(np.isfinite(v).all() and f.min()>=0 and f.max()<len(v),"array data")
    return trimesh.Trimesh(v,f,process=False)


def glb_json(path):
    raw = path.read_bytes()
    require(len(raw)<=LIMIT and raw[:4]==b"glTF" and len(raw)==struct.unpack_from("<I",raw,8)[0],"buffer")
    length = struct.unpack_from("<I",raw,12)[0]
    return json.loads(raw[20:20+length])


def mapping(path,manifest):
    require(digest(path)==manifest.glb_hash,"digest")
    doc = glb_json(path)
    require(0<=manifest.wall_node<len(doc["nodes"]),"node")
    node = doc["nodes"][manifest.wall_node]
    primitives = doc["meshes"][node["mesh"]]["primitives"]
    require(0<=manifest.primitive<len(primitives)==1,"primitive")


def compare(original,restored):
    # Corresponding triangles bound pointwise deviation in both directions.
    require(original.triangles.shape==restored.triangles.shape,"triangle count")
    err = float(np.linalg.norm(original.triangles-restored.triangles,axis=2).max())
    require(err<=.001,"surface")
    require(abs(restored.volume-8.01)<=.001,"volume")
    return err


def render(executable,root,timeout):
    with (root/"blender.log").open("w") as log:
        try:
            result = subprocess.run([executable,"--background","--factory-startup","--offline-mode",
                "--python-exit-code","1","--python",str(HERE/"render.py"),"--",str(root)],
                stdout=log,stderr=subprocess.STDOUT,timeout=timeout)
        except FileNotFoundError:
            raise ValueError("renderer_missing") from None
        except subprocess.TimeoutExpired:
            raise ValueError("timeout") from None
    require(result.returncode==0,"render")


def image_checks(path):
    rgb = np.array(Image.open(path).convert("RGB"))
    require(rgb.shape==(768,1024,3),"resolution")
    mask = rgb.mean(axis=2)>100
    edges = []
    for x,y,left,right,top,base in [(307,384,276.48,337.92,353.28,414.72),
                                    (512,407,481.28,542.72,353.28,460.8)]:
        require(not mask[y,x] and mask[y,x-40] and mask[y,x+40],"aperture")
        observed = [np.where(mask[y,:x])[0][-1]+1,x+np.where(mask[y,x:])[0][0],
                    np.where(mask[:y,x])[0][-1]+1,
                    y+np.where(mask[y:,x])[0][0] if x==307
                    else np.where(mask[:,x+40])[0][-1]+1]
        expected = [left,right,top,base]
        require(np.max(np.abs(np.subtract(observed,expected)))<=2,"pixels")
        edges.append(dict(expected=expected,observed=list(map(int,observed))))
    return edges


def run(root):
    started = time.monotonic()
    root.mkdir(parents=True)
    files = [HERE/n for n in ["wall.py","render.py","validate.cjs","package-lock.json"]]
    files += [Path("uv.lock"),Path("docs/architecture/07-validation-plan.md")]
    inputs = {p.name:digest(p) for p in files}
    report = dict(inputs=inputs,platform=platform.platform(),python=sys.version,
                  geos=shapely.geos_version_string,contacts=contacts(),cases=[],failures={},
                  fixture="trial_wall",policy="trial_only",publishable=False)

    def reject(label,expected,fn):
        try:
            fn()
        except ValueError as e:
            require(str(e)==expected,f"{label}: {e}")
            report["failures"][label]=dict(code=expected,mapped_exit=124 if expected=="timeout" else 1)
        else:
            raise AssertionError(label)

    for angle in (0,30):
        for margin in (.0001,0,.00001,.001):
            report["cases"].append(dict(angle=angle,margin=margin,**measure(build(margin,angle),angle)))
    reject("filled","s0_window_2",lambda: measure(build(.00001,0,True),0))
    mesh = build(.00001,0)
    archive = root/"meshes.npz"
    np.savez(archive,wall_vertices=mesh.vertices,wall_faces=mesh.faces)
    counts = (len(mesh.vertices),len(mesh.faces))
    reject("counts","array descriptor",lambda: read_arrays(archive,(0,counts[1])))
    bad = root/"oversized.npz"
    header = io.BytesIO()
    np.lib.format.write_array_header_1_0(header,dict(shape=(10**10,3),descr="<f8",fortran_order=False))
    with zipfile.ZipFile(bad,"w") as z:
        z.writestr("wall_vertices.npy",header.getvalue())
        z.writestr("wall_faces.npy",b"")
    reject("oversized","array size",lambda: read_arrays(bad,counts))
    mesh = read_arrays(archive,counts)
    measure(mesh,0)
    path = root/"wall.glb"
    scene = trimesh.Scene()
    scene.add_geometry(trimesh.Trimesh(mesh.vertices@AXIS.T,mesh.faces,process=False),
                       node_name="wall",geom_name="wall")
    scene.export(path)
    require(path.stat().st_size<=LIMIT,"asset size")
    check = subprocess.run(["node",str(HERE/"validate.cjs"),str(path)],capture_output=True)
    (root/"validator.json").write_bytes(check.stdout)
    require(check.returncode==0,check.stderr.decode() or "validator")
    doc = glb_json(path)
    node, = [i for i,n in enumerate(doc["nodes"]) if n.get("name")=="wall"]
    manifest = Manifest(glb_hash=digest(path),wall_node=node,primitive=0)
    save(root/"manifest.json",manifest.model_dump())
    save(root/"schema.json",Manifest.model_json_schema())
    manifest = Manifest.model_validate_json((root/"manifest.json").read_bytes())
    mapping(path,manifest)
    reject("digest","digest",lambda: mapping(path,manifest.model_copy(update={"glb_hash":"0"*64})))
    reject("mapping","primitive",lambda: mapping(path,manifest.model_copy(update={"primitive":2})))
    broken = root/"missing.glb"
    broken.write_bytes(path.read_bytes()[:20+struct.unpack_from("<I",path.read_bytes(),12)[0]])
    reject("buffer","buffer",lambda: glb_json(broken))
    restored = trimesh.load_scene(path,process=False).to_mesh()
    restored.vertices = restored.vertices@AXIS
    report["reload"] = dict(max_m=compare(mesh,restored),volume=float(restored.volume))
    split = restored.copy()
    split.unmerge_vertices()
    report["seam_m"] = compare(mesh,split)
    for label in ("mirror","interior"):
        changed = restored.copy()
        if label=="mirror":
            changed.vertices[:,0] = 12-changed.vertices[:,0]
        else:
            idx = np.where(np.isclose(changed.vertices[:,0],1.4))[0][0]
            changed.vertices[idx,0]+=.1
        require(np.allclose(changed.bounds,restored.bounds),"bounds")
        reject(label,"surface",lambda: compare(mesh,changed))
    reject("missing Blender","renderer_missing",lambda: render(str(root/"absent"),root,1))
    reject("timeout","timeout",lambda: render("blender",root,.001))
    render("blender",root,120)
    require(json.loads((root/"settings.json").read_text())["glb"]==digest(path),"render binding")
    report["edges"] = image_checks(root/"south.png")
    report["artifacts"] = {p.name:dict(bytes=p.stat().st_size,sha256=digest(p)) for p in root.iterdir()}
    report["elapsed_s"] = time.monotonic()-started
    report["peak_bytes_macos"] = dict(host=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        largest_child=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    report["exit"]=0
    save(root/"report.json",report)


if __name__=="__main__":
    try:
        run(Path(sys.argv[1]).resolve())
    except ValueError as exc:
        print(json.dumps(dict(error=str(exc),publishable=False)),file=sys.stderr)
        sys.exit(124 if str(exc)=="timeout" else 1)
