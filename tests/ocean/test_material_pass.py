"""Contract between the offline viewer and Cycles material selectors."""

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import pytest
from PIL import Image

DEMO = Path("demo/ocean-village")


def test_nominal_masonry_sizes():
    rules = json.loads((DEMO / "surfaces.json").read_text())
    units = rules["modules"]
    assert units["brick"] == {"width": 0.225, "height": 0.075, "joint": 0.010}
    assert units["buff"]["height"] == 0.092
    for role, module in units.items():
        assert role in rules["solid"] or any(role in group for group in rules["mixed"])
        assert 0 < module["joint"] < module["height"] < module["width"]


def test_viewer_material_attributes():
    if not shutil.which("node") or not (DEMO.parent / "node_modules/esbuild").exists():
        pytest.skip("Optional viewer dependencies missing")
    # Use the actual Three geometry API and the same JSON loader as the viewer.
    subprocess.run(
        [
            "node",
            "-e",
            """
const {buildSync}=require('esbuild');
const source=buildSync({entryPoints:['surfaces.js'],bundle:true,write:false,
  platform:'node',external:['three']}).outputFiles[0].text;
const mod={exports:{}};
new Function('module','require',source)(mod,require);
const T=require('three'), assert=require('node:assert/strict');
for(const name of ['District_Masonry','Town_Walls','District_Roads','Glass','Walls']){
  const g=new T.BoxGeometry(),mesh=new T.Mesh(g);mesh.name=name;
  const color=new Uint8Array(3*g.attributes.position.count);
  color.set([171,88,53].map(c=>Math.round(255*(c/255)**2.2)));
  g.setAttribute('color',new T.BufferAttribute(color,3,true));
  const originalColor=color.slice(), indices=g.index.array.slice();
  const sky=new T.CubeTexture();
  const mat=mod.exports.finish(mesh,sky);
  assert.ok(mat.isMeshStandardMaterial);
  const shader={uniforms:{},...T.ShaderLib.standard};
  mat.onBeforeCompile(shader);
  const map=shader.uniforms.cityTiles.value;
  assert.ok(map.isDataArrayTexture && map.generateMipmaps);
  assert.equal(map.wrapS,T.RepeatWrapping);
  assert.equal(map.wrapT,T.RepeatWrapping);
  const attr=g.getAttribute('siteFinish');
  assert.equal(attr.array.BYTES_PER_ELEMENT,1);
  assert.ok(attr.getX(0)>0);
  if(name==='Walls')assert.equal(attr.getX(1),0);
  assert.equal(mat.envMap,name==='Glass'?sky:null);
  assert.deepEqual(g.index.array,indices);
  assert.deepEqual(color,originalColor);
}
""",
        ],
        cwd=DEMO,
        check=True,
    )


def test_three_texture_pack(tmp_path):
    if not shutil.which("node") or not (DEMO.parent / "node_modules/three").exists():
        pytest.skip("Optional viewer dependencies missing")
    cmd = ["node", str(DEMO / "export-textures.mjs"), str(tmp_path)]
    subprocess.run(cmd, check=True)
    index = tmp_path / "textures.json"
    first = index.read_bytes()
    materials = json.loads(first)
    assert {"brick", "buff", "tile", "ashlar", "stone", "asphalt", "ground"} <= set(
        materials
    )
    assert materials["brick"]["repeat_m"] == [1.8, 1.2]
    for maps in materials.values():
        for key in ("modulation", "normal", "roughness"):
            record = maps[key]
            path = tmp_path / record["file"]
            assert hashlib.sha256(path.read_bytes()).hexdigest() == record["sha256"]
            with Image.open(path) as image:
                assert image.size == (512, 512)
                assert image.mode == ("RGB" if key == "normal" else "L")
                assert (
                    image.getchannel(0).getextrema()[0]
                    < image.getchannel(0).getextrema()[1]
                )
                if key == "normal":
                    assert image.getchannel("B").getextrema()[0] >= 127
    subprocess.run(cmd, check=True)
    assert first == index.read_bytes()
