"""Compile the hand-pixelled swatches and cuboids into Java item resources.

Coordinates in the drawing and the model are in texels. Java UVs have a
fixed 16-unit span, even when several surfaces share a 32px atlas.
"""
import argparse
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DRAWING = ROOT / "scripts/handbook_dividers.pixels"
ITEM = "engineers_handbook"
ATLAS = ITEM + "_binding"


def paint():
    tiles = {}
    palette = {".": bytes(4)}
    pixels = {}
    for section in DRAWING.read_text(encoding="utf8").strip().split("\n\n"):
        lines = [s for s in section.splitlines() if s and not s.startswith("#")]
        header, *rows = lines
        name, *coords = header.strip("[]").split()
        if name == "palette":
            for row in rows:
                key, color = row.split()
                palette[key] = bytes.fromhex(color + "ff")
            continue
        w, h = len(rows[0]), len(rows)
        assert all(len(row) == w for row in rows), name
        image = Image.frombytes("RGBA", (w, h), b"".join(palette[c] for c in "".join(rows)))
        if name == "icon":
            assert image.size == (16, 16)
            icon = image
            continue
        x, y = map(int, coords)
        assert x >= 0 and y >= 0 and x + w <= 32 and y + h <= 32
        assert name not in tiles
        tiles[name] = (x, y, w, h)
        for i in range(w):
            for j in range(h):
                assert (x+i, y+j) not in pixels, name
                pixels[x+i, y+j] = image.getpixel((i, j))
    atlas = Image.new("RGBA", (32, 32))
    for pos, pixel in pixels.items():
        atlas.putpixel(pos, pixel)
    return tiles, atlas, icon


def design(tiles):
    parts = []

    def cuboid(name, low, high, **faces):
        dx, dy, dz = (b-a for a, b in zip(low, high))
        spans = {"north": (dx, dy), "south": (dx, dy), "east": (dz, dy),
                 "west": (dz, dy), "up": (dx, dz), "down": (dx, dz)}
        mapped = {}
        for direction, patch in faces.items():
            tile, u, v = (patch, 0, 0) if isinstance(patch, str) else patch
            x, y, tw, th = tiles[tile]
            w, h = spans[direction]
            assert 0 <= u <= tw-w and 0 <= v <= th-h, (name, direction, tile, u, v, w, h)
            uv = [x+u, y+v, x+u+w, y+v+h]
            mapped[direction] = {"uv": [i/2 for i in uv], "texture": "#binding"}
        parts.append({"name": name, "from": low, "to": high, "faces": mapped})

    # The south face reads left-to-right from the spine to the fore edge.
    cuboid("front_board", [2,1,9], [14,16,10], south="front", north="back",
           up="cover_edges", down=("cover_edges",0,2), east="cover_ends", west=("spine",3,0))
    cuboid("back_board", [2,1,6], [14,16,7], north="back", south="front",
           up=("cover_edges",0,1), down=("cover_edges",0,3), east=("cover_ends",1,0), west="spine")
    cuboid("leather_spine", [2,1,7], [4,16,9], west=("spine",1,0),
           up="lining", down=("lining",0,2), east=("spine",1,0))
    cuboid("signatures", [4,1.5,7], [13.5,15.5,9], up="page_edges",
           down=("page_edges",0,2), east="fore_edge")
    cuboid("silk_marker", [5,-1,7.5], [7,1.5,8.5], south="ribbon", north="tab_back",
           east="edge_tab", west=("edge_tab",1,0), down=("edge_tab",0,3))

    # Folded metal around the head and tail of the binding; the two loops
    # share the same five-pixel wrap but use their own cover UVs.
    for name, y in [("head",11), ("tail",4)]:
        cuboid(name+"_hinge", [1.5,y,5.5], [4,y+2,10.5],
               south=("hinge_end",0,0), north=("hinge_end",.5,0),
               west="band", east=("band",0,0), up="hinge_cap", down=("hinge_cap",.5,0))
        for side, z, face, offset in [("front",10,"south",9), ("back",5.5,"north",0)]:
            bottom = 14 if name == "head" else 1
            cuboid(name+"_"+side+"_shoe", [11,bottom,z], [14,bottom+2,z+.5],
                   **{face:(side,offset,14-bottom)}, up="metal_edge",
                   down=("metal_edge",0,1), west=("shoe",0,1), east=("shoe",2,0))

    # The dividers pivot in a brass collar. The four facets catch light
    # through colour alone. The tips and the engraved rule stay on the board.
    cuboid("pivot_collar", [6,10,10], [10,13,10.5], south=("front",4,3),
           up="ferrule", down=("ferrule",0,2), west="ferrule", east=("ferrule",3,0))
    cuboid("amethyst_pivot", [7,10,10.5], [9,12,11], south=("front",5,4),
           up=("front",5,4), down=("front",5,5), west=("front",5,4), east=("front",6,4))
    cuboid("dividers_rule", [4,6,10], [12,7,10.5], south=("front",2,9),
           up="scale", down=("scale",0,2), west="metal_edge", east=("metal_edge",2,1))

    # The clasp returns around the page block to a matching backplate.
    cuboid("buckle", [12,7,10], [15,10,10.5], south="strap", up="metal_edge",
           down=("metal_edge",0,3), east="shoe", west=("shoe",2,0))
    cuboid("return", [12,7,5.5], [15,10,6], north="paper_stop", up="metal_edge",
           down=("metal_edge",0,1), east="shoe", west=("shoe",1,0))
    cuboid("clasp", [14,7,6], [15,10,10], east="catch", west="catch",
           up="clasp_top", down=("clasp_top",1,0))

    def pose(rotation, translation, scale):
        return {"rotation": rotation, "translation": translation, "scale": [scale]*3}

    display = {
        "firstperson_righthand": pose([20,-57,9], [-2.5,3.75,-4.9], .52),
        "firstperson_lefthand": pose([20,-57,9], [-2.5,3.75,-4.9], .52),
        "thirdperson_righthand": pose([-90,26,167], [.8,2.2,.5], .46),
        "thirdperson_lefthand": pose([-90,26,167], [.8,2.2,.5], .46),
        "ground": pose([-90,0,15], [0,0,0], .5),
        "fixed": pose([0,180,0], [0,0,-4.5], .74),
        "head": pose([0,180,0], [0,12,0], .6),
        "gui": pose([18,-24,0], [0,0,0], .86),
    }
    texture = "create_spellbook:item/" + ATLAS
    return {"texture_size": [32,32], "textures": {"binding":texture, "particle":texture},
            "elements":parts, "display":display}


def selector(loader):
    return {"parent": "minecraft:item/handheld", "loader":loader+":separate_transforms",
            "base":{"parent":"create_spellbook:item/"+ITEM+"_model"},
            "perspectives":{"gui":{"parent":"minecraft:item/generated",
                                   "textures":{"layer0":"create_spellbook:item/"+ITEM}}}}


def generate(forge=False):
    tiles, atlas, icon = paint()
    model = design(tiles)
    assets = (ROOT/"forge-1.20.1" if forge else ROOT)/"src/main/resources/assets/create_spellbook"
    models = assets/"models/item"
    for filename, data in [(ITEM,selector("forge" if forge else "neoforge")), (ITEM+"_model",model)]:
        (models/(filename+".json")).write_text(json.dumps(data,indent=2)+"\n", encoding="utf8")
    atlas.save(assets/"textures/item"/(ATLAS+".png"))
    icon.save(assets/"textures/item"/(ITEM+".png"))
    print(assets, len(model["elements"]), "parts", sum(len(c["faces"]) for c in model["elements"]), "faces")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forge", action="store_true", help="Generate for the Forge 1.20.1 port")
    generate(parser.parse_args().forge)
