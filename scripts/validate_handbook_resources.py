"""Check handbook and reactor-item resources at the UV scale used by Minecraft."""
import json
from pathlib import Path
from PIL import Image

from generate_handbook_art import ATLAS, ITEM, ROOT, design, paint, selector


def validate(forge=False):
    resources = (ROOT / "forge-1.20.1" if forge else ROOT) / "src/main/resources"
    assets = resources / "assets/create_spellbook"
    models = assets / "models/item"
    textures = assets / "textures/item"
    model = json.loads((models / f"{ITEM}_model.json").read_text(encoding="utf8"))
    root = json.loads((models / f"{ITEM}.json").read_text(encoding="utf8"))
    tiles, atlas, icon = paint()
    assert root == selector("forge" if forge else "neoforge")
    assert design(tiles) == model, "Regenerate the binding model"
    for name, wanted in ((ATLAS, atlas), (ITEM, icon)):
        with Image.open(textures / f"{name}.png") as image:
            assert image.size == wanted.size and image.convert("RGBA").tobytes() == wanted.tobytes()
    for name in (ITEM, "collapsed_matter", "black_hole_stabilizer"):
        if name != ITEM:
            flat = json.loads((models / f"{name}.json").read_text(encoding="utf8"))
            assert flat["textures"]["layer0"] == "create_spellbook:item/" + name
        with Image.open(textures / f"{name}.png") as image:
            assert image.size == (16,16)
            alpha = image.convert("RGBA").getchannel("A")
            assert {a for _,a in alpha.getcolors()} == {0,255}
            assert alpha.getbbox()[3] - alpha.getbbox()[1] >= 13
    poses = {"firstperson_righthand", "firstperson_lefthand", "thirdperson_righthand",
             "thirdperson_lefthand", "fixed", "ground", "head"}
    for name in poses:
        scale = model["display"][name]["scale"]
        assert len(set(scale)) == 1 and scale[0] > 0
    parts = model["elements"]
    assert len(parts) == len({e["name"] for e in parts})
    # Independent density and atlas coverage check, including half-texel edges.
    for el in parts:
        dx,dy,dz = (b-a for a,b in zip(el["from"],el["to"]))
        assert min(dx,dy,dz)>0
        sides = dict(north=(dx,dy), south=(dx,dy), east=(dz,dy), west=(dz,dy),
                     up=(dx,dz), down=(dx,dz))
        for side, face in el["faces"].items():
            assert face["texture"] == "#binding"
            u,v,r,b = [i * atlas.width/16 for i in face["uv"]]
            assert (r-u,b-v) == sides[side], (el["name"],side)
            assert 0 <= u < r <= 32 and 0 <= v < b <= 32
            for x in range(int(u*2),int(r*2)):
                for y in range(int(v*2),int(b*2)):
                    assert atlas.getpixel((x//2,y//2))[3] == 255
    tag = resources / ("data/curios/tags/items/spellbook.json" if forge else "data/curios/tags/item/spellbook.json")
    values = json.loads(tag.read_text(encoding="utf8"))
    assert "create_spellbook:"+ITEM in values["values"] and not values["replace"]
    for lang in ("en_us", "zh_cn"):
        names = json.loads((assets / "lang" / (lang+".json")).read_text(encoding="utf8"))
        assert names["item.create_spellbook."+ITEM]
    print("PASS", resources, len(parts), "parts", sum(len(e["faces"]) for e in parts), "faces")


if __name__ == "__main__":
    validate()
    if (ROOT/"forge-1.20.1/src/main/resources").is_dir():
        validate(True)
