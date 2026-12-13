"""Hand-drawn 16x16 dark-iron & brass Focusing Basin textures and voxel model.

All pixels and cuboid coordinates are authored directly below at vanilla 16x16
pixel density (1 texel = 1/16 block) with four-way symmetrical 4x4 protruding
square brass side clasps and an unobstructed [2..14] interior fluid cavity.
"""
from pathlib import Path
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'src/main/resources/assets/create_spellbook'

PALETTE = {
    '.': (0, 0, 0, 0),
    # Dark Graphite-Violet Cauldron Iron
    'd0': '#1b1921',
    'd1': '#24222c',
    'd2': '#2e2b38',
    'd3': '#393445',
    'd4': '#453f53',
    'd5': '#534c63',
    'd6': '#655d78',
    # Forged Brass
    'b0': '#362211',
    'b1': '#52351b',
    'b2': '#764d28',
    'b3': '#9d6937',
    'b4': '#c38a49',
    'b5': '#dfac60',
    'b6': '#f5d184',
    # Arcane Violet Inlays
    'p0': '#342147',
    'p1': '#513170',
    'p2': '#7a47aa',
    'p3': '#a564de',
    'p4': '#cf93fa',
}


def rgba(value):
    if isinstance(value, tuple):
        return value
    h = value.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def grid_image(rows):
    if len(rows) != 16:
        raise ValueError(f'Expected 16 rows, got {len(rows)}')
    image = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    pixels = []
    for row in rows:
        tokens = row.split()
        if len(tokens) != 16:
            raise ValueError(f'Expected 16 columns, got {len(tokens)}: {row}')
        pixels.extend(rgba(PALETTE[token]) for token in tokens)
    image.putdata(pixels)
    return image


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def top_texture():
    return grid_image([
        'b5  b6  b5  d2  d5  d5  d4  d5  d5  d4  d5  d5  d2  b5  b5  b3',
        'b6  b4  b3  d3  d6  d5  d5  d6  d6  d5  d5  d6  d3  b5  b4  b2',
        'b5  b3  b2  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  b2  b3  b2',
        'd2  d3  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d4  d2',
        'd5  d6  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d4  d2',
        'd5  d5  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d4  d2',
        'd4  d5  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d4  d2',
        'd5  d6  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d5  d2',
        'd5  d6  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d5  d2',
        'd4  d5  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d4  d2',
        'd5  d5  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d4  d2',
        'd5  d6  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d4  d2',
        'd2  d3  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d3  d2',
        'b5  b4  b2  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  b2  b4  b3',
        'b5  b4  b3  d2  d4  d4  d4  d5  d5  d4  d4  d4  d2  b4  b4  b2',
        'b3  b2  b1  d0  d1  d2  d2  d2  d2  d2  d2  d1  d0  b3  b2  b1',
    ])


def side_texture(with_clasp=True):
    rows = [
        'b5  b6  b5  d5  d6  d5  d5  d6  d6  d5  d5  d6  d5  b5  b6  b5',
        'b4  b4  b3  d2  d3  d3  d2  d3  d3  d2  d3  d3  d2  b3  b4  b4',
        'b2  b3  b1  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  b1  b3  b2',
        'b2  b3  d1  d3  d4  d4  d3  d3  d4  d4  d3  d4  d3  d1  b3  b2',
        'b3  b5  d2  d4  d5  d4  d3  d4  d5  d4  d3  d4  d4  d2  b5  b3',
        'b3  b4  d1  d2  d2  d2  d1  d2  d2  d2  d2  d2  d2  d1  b4  b3',
        'b3  b4  d2  d3  d4  d4  d4  d3  d3  d4  d4  d4  d3  d2  b4  b3',
        'b3  b4  d2  d4  d4  d3  d3  d4  d4  d3  d3  d4  d4  d2  b4  b3',
        'b2  b3  d1  d2  d2  d2  d1  d1  d1  d1  d2  d2  d2  d1  b3  b2',
        'b2  p2  d2  d3  d3  d2  b4  b5  b5  b4  d2  d3  d3  d2  p2  b2',
        'b2  p1  d1  p3  d3  d1  b4  d2  d1  b3  d1  d3  p3  d1  p1  b2',
        'b1  b3  d1  p2  d2  d1  b3  d1  d0  b2  d1  d2  p2  d1  b3  b1',
        'b2  b3  d1  b4  b5  b3  b2  b3  b3  b2  b3  b5  b4  d1  b3  b2',
        'b4  b5  b4  b1  b2  b1  b0  b1  b1  b0  b1  b2  b1  b4  b5  b4',
        'b3  b2  b3  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  b3  b2  b3',
        'b1  b1  b0  .   .   .   .   .   .   .   .   .   .   b0  b1  b1',
    ]
    if not with_clasp:
        # Clean particle icon without transparency at bottom
        rows[-1] = 'b1  b1  b0  d0  d1  d1  d1  d1  d1  d1  d1  d1  d0  b0  b1  b1'
    return grid_image(rows)


def inner_texture():
    return grid_image([
        'd2  d2  d4  d5  d4  d4  d5  d5  d5  d5  d4  d4  d5  d4  d2  d2',
        'd1  d1  d2  d2  d2  d2  d2  d2  d2  d2  d2  d2  d2  d2  d1  d1',
        'd0  d0  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d0  d0',
        'd1  d1  d2  d3  d3  d2  d2  d3  d3  d2  d2  d3  d3  d2  d1  d1',
        'd2  d2  d3  d4  d3  d3  d3  d4  d4  d3  d3  d3  d4  d3  d2  d2',
        'd1  d1  d1  d2  d2  d1  d2  d2  d2  d2  d1  d2  d2  d1  d1  d1',
        'd1  d1  d2  d3  d3  d3  d2  d2  d2  d2  d3  d3  d3  d2  d1  d1',
        'd1  d1  d2  d3  d3  d2  d2  d3  d3  d2  d2  d3  d3  d2  d1  d1',
        'd0  d0  d1  d1  d2  d1  d1  d1  d1  d1  d1  d2  d1  d1  d0  d0',
        'd1  d1  d2  d2  d3  d2  d2  d2  d2  d2  d2  d3  d2  d2  d1  d1',
        'd1  d1  d1  p1  d2  d2  d2  d2  d2  d2  d2  d2  p1  d1  d1  d1',
        'd0  d0  d1  p0  d1  d1  d2  p1  p1  d2  d1  d1  p0  d1  d0  d0',
        'd0  d0  d1  d1  d1  d1  d1  p0  p0  d1  d1  d1  d1  d1  d0  d0',
        'd0  d0  d0  d0  d1  d0  d0  d0  d0  d0  d0  d1  d0  d0  d0  d0',
        'd0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0',
        'd0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0',
    ])


def sump_texture():
    return grid_image([
        'd0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0',
        'd0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0',
        'd0  d0  d0  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d0  d0  d0',
        'd0  d0  d1  p0  p1  p1  p1  p1  p1  p1  p1  p1  p0  d1  d0  d0',
        'd0  d0  d1  p1  b3  d2  d2  p2  p2  d2  d2  b3  p1  d1  d0  d0',
        'd0  d0  d1  p1  d2  d2  p2  d1  d1  p2  d2  d2  p1  d1  d0  d0',
        'd0  d0  d1  p1  d2  p2  d1  p1  p1  d1  p2  d2  p1  d1  d0  d0',
        'd0  d0  d1  p1  p2  d1  p1  p3  p4  p1  d1  p2  p1  d1  d0  d0',
        'd0  d0  d1  p1  p2  d1  p1  p4  p3  p1  d1  p2  p1  d1  d0  d0',
        'd0  d0  d1  p1  d2  p2  d1  p1  p1  d1  p2  d2  p1  d1  d0  d0',
        'd0  d0  d1  p1  d2  d2  p2  d1  d1  p2  d2  d2  p1  d1  d0  d0',
        'd0  d0  d1  p1  b3  d2  d2  p2  p2  d2  d2  b3  p1  d1  d0  d0',
        'd0  d0  d1  p0  p1  p1  p1  p1  p1  p1  p1  p1  p0  d1  d0  d0',
        'd0  d0  d0  d1  d1  d1  d1  d1  d1  d1  d1  d1  d1  d0  d0  d0',
        'd0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0',
        'd0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0',
    ])


def bottom_texture():
    return grid_image([
        'b0  b2  b1  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  b1  b2  b0',
        'b2  b3  b2  d0  d2  d2  d2  d2  d2  d2  d2  d2  d0  b2  b3  b2',
        'b1  b2  b0  d1  d3  d2  d2  d2  d2  d2  d2  d3  d1  b0  b2  b1',
        'd0  d0  d1  d3  d1  d2  d2  d2  d2  d2  d2  d1  d3  d1  d0  d0',
        'd0  d2  d3  d1  d3  d1  d2  d2  d2  d2  d1  d3  d1  d3  d2  d0',
        'd0  d2  d2  d2  d1  d3  d1  d2  d2  d1  d3  d1  d2  d2  d2  d0',
        'd0  d2  d2  d2  d2  d1  d3  d4  d4  d3  d1  d2  d2  d2  d2  d0',
        'd0  d2  d2  d2  d2  d2  d4  d2  d2  d4  d2  d2  d2  d2  d2  d0',
        'd0  d2  d2  d2  d2  d2  d4  d2  d2  d4  d2  d2  d2  d2  d2  d0',
        'd0  d2  d2  d2  d2  d1  d3  d4  d4  d3  d1  d2  d2  d2  d2  d0',
        'd0  d2  d2  d2  d1  d3  d1  d2  d2  d1  d3  d1  d2  d2  d2  d0',
        'd0  d2  d3  d1  d3  d1  d2  d2  d2  d2  d1  d3  d1  d3  d2  d0',
        'd0  d0  d1  d3  d1  d2  d2  d2  d2  d2  d2  d1  d3  d1  d0  d0',
        'b1  b2  b0  d1  d3  d2  d2  d2  d2  d2  d2  d3  d1  b0  b2  b1',
        'b2  b3  b2  d0  d2  d2  d2  d2  d2  d2  d2  d2  d0  b2  b3  b2',
        'b0  b2  b1  d0  d0  d0  d0  d0  d0  d0  d0  d0  d0  b1  b2  b0',
    ])


def uv_for_face(face, lo, hi):
    x1, y1, z1 = lo
    x2, y2, z2 = hi
    if face == 'up':
        return [x1, z1, x2, z2]
    if face == 'down':
        return [x1, 16 - z2, x2, 16 - z1]
    if face == 'north':
        return [16 - x2, 16 - y2, 16 - x1, 16 - y1]
    if face == 'south':
        return [x1, 16 - y2, x2, 16 - y1]
    if face == 'west':
        return [z1, 16 - y2, z2, 16 - y1]
    if face == 'east':
        return [16 - z2, 16 - y2, 16 - z1, 16 - y1]
    raise ValueError(face)


def build_model():
    elements = []

    def add_box(name, lo, hi, face_tex, uv_overrides=None, rot_overrides=None):
        faces = {}
        for f, tex in face_tex.items():
            if tex is None:
                continue
            uv = uv_overrides[f] if (uv_overrides and f in uv_overrides) else uv_for_face(f, lo, hi)
            entry = {'uv': uv, 'texture': '#' + tex}
            if rot_overrides and f in rot_overrides:
                entry['rotation'] = rot_overrides[f]
            faces[f] = entry
        elements.append({'name': name, 'from': lo, 'to': hi, 'faces': faces})

    # 1. Floor (Y=1..2, X/Z=2..14)
    add_box('floor', [2, 1, 2], [14, 2, 14], {
        'north': 'side', 'south': 'side', 'west': 'side', 'east': 'side',
        'up': 'sump', 'down': 'bottom'
    })

    # 2. Recessed Dark Slate-Violet Walls (Y=2..13 across 1..15 + Y=13..14 across 3..13 -> zero overlap with 3x3 caps)
    add_box('wall_north',     [1, 2, 1],   [15, 13, 2],  {'north': 'side', 'south': 'inner', 'down': 'bottom'})
    add_box('wall_north_top', [3, 13, 1],  [13, 14, 2],  {'north': 'side', 'south': 'inner'})
    add_box('wall_south',     [1, 2, 14],  [15, 13, 15], {'north': 'inner', 'south': 'side', 'down': 'bottom'})
    add_box('wall_south_top', [3, 13, 14], [13, 14, 15], {'north': 'inner', 'south': 'side'})
    add_box('wall_west',      [1, 2, 2],   [2, 13, 14],  {'west': 'side', 'east': 'inner', 'down': 'bottom'})
    add_box('wall_west_top',  [1, 13, 3],  [2, 14, 13],  {'west': 'side', 'east': 'inner'})
    add_box('wall_east',      [14, 2, 2],  [15, 13, 14], {'west': 'inner', 'east': 'side', 'down': 'bottom'})
    add_box('wall_east_top',  [14, 13, 3], [15, 14, 13], {'west': 'inner', 'east': 'side'})

    # 3. Top Rim Bars (Y=14..16, spanning 3..13 between the 3x3 corner caps)
    add_box('rim_north', [3, 14, 0],  [13, 16, 2],  {'north': 'side', 'south': 'inner', 'up': 'top', 'down': 'bottom'})
    add_box('rim_south', [3, 14, 14], [13, 16, 16], {'north': 'inner', 'south': 'side', 'up': 'top', 'down': 'bottom'})
    add_box('rim_west',  [0, 14, 3],  [2, 16, 13],  {'west': 'side', 'east': 'inner', 'up': 'top', 'down': 'bottom'})
    add_box('rim_east',  [14, 14, 3], [16, 16, 13], {'west': 'inner', 'east': 'side', 'up': 'top', 'down': 'bottom'})

    # 4. Four 3x3x3 Brass Corner Caps (Y=13..16)
    for nm, x1, z1 in [('cap_nw', 0, 0), ('cap_ne', 13, 0), ('cap_sw', 0, 13), ('cap_se', 13, 13)]:
        add_box(nm, [x1, 13, z1], [x1 + 3, 16, z1 + 3], {
            'north': 'side', 'south': 'side', 'west': 'side', 'east': 'side',
            'up': 'top', 'down': 'bottom'
        })

    # 5. Four Stepped Brass Corner Posts (Y=3..13, inset 0.5 from outer 0/16, strictly outside [2..14] fluid cavity)
    post_uv_l = [0, 3, 2, 13]
    post_uv_r = [14, 3, 16, 13]
    for nm, lo, hi in [
        ('post_nw', [0.5, 3, 0.5],   [2.0, 13, 2.0]),
        ('post_ne', [14.0, 3, 0.5],  [15.5, 13, 2.0]),
        ('post_sw', [0.5, 3, 14.0],  [2.0, 13, 15.5]),
        ('post_se', [14.0, 3, 14.0], [15.5, 13, 15.5]),
    ]:
        add_box(nm, lo, hi, {
            'north': 'side', 'south': 'side', 'west': 'side', 'east': 'side'
        }, uv_overrides={
            'north': post_uv_r if lo[0] < 8 else post_uv_l,
            'south': post_uv_l if lo[0] < 8 else post_uv_r,
            'west': post_uv_l if lo[2] < 8 else post_uv_r,
            'east': post_uv_r if lo[2] < 8 else post_uv_l,
        })

    # 6. Four 3x3x3 Brass Corner Feet (Y=0..2 base + Y=2..3 outer L-collar outside 1..15 walls -> zero coplanar faces)
    for nm, x1, z1, is_west, is_north in [
        ('foot_nw', 0, 0, True, True),
        ('foot_ne', 13, 0, False, True),
        ('foot_sw', 0, 13, True, False),
        ('foot_se', 13, 13, False, False),
    ]:
        add_box(nm + '_base', [x1, 0, z1], [x1 + 3, 2, z1 + 3], {
            'north': 'side', 'south': 'side', 'west': 'side', 'east': 'side',
            'down': 'bottom'
        })
        z_bar_z = 0 if is_north else 15
        add_box(nm + '_top_z', [x1, 2, z_bar_z], [x1 + 3, 3, z_bar_z + 1], {
            'north': 'side', 'south': 'side', 'west': 'side', 'east': 'side', 'up': 'top'
        })
        x_bar_x = 0 if is_west else 15
        x_bar_z = 1 if is_north else 13
        add_box(nm + '_top_x', [x_bar_x, 2, x_bar_z], [x_bar_x + 1, 3, x_bar_z + 2], {
            'north': 'side', 'south': 'side', 'west': 'side', 'east': 'side', 'up': 'top'
        })

    # 7. Unified Four-Way 4x4x1 Protruding Square Brass Side Clasps (centered at 6..10, Y=3..7, 1px relief flush at 0/16)
    clasp_edge_l = [6, 9, 7, 13]
    clasp_edge_r = [9, 9, 10, 13]
    clasp_top_uv = [6, 9, 10, 10]
    clasp_bot_uv = [0, 15, 3, 16]

    add_box('clasp_north', [6, 3, 0], [10, 7, 1], {
        'north': 'side', 'west': 'side', 'east': 'side', 'up': 'side', 'down': 'side'
    }, uv_overrides={'west': clasp_edge_l, 'east': clasp_edge_r, 'up': clasp_top_uv, 'down': clasp_bot_uv})

    add_box('clasp_south', [6, 3, 15], [10, 7, 16], {
        'south': 'side', 'west': 'side', 'east': 'side', 'up': 'side', 'down': 'side'
    }, uv_overrides={'west': clasp_edge_l, 'east': clasp_edge_r, 'up': clasp_top_uv, 'down': clasp_bot_uv})

    add_box('clasp_west', [0, 3, 6], [1, 7, 10], {
        'west': 'side', 'north': 'side', 'south': 'side', 'up': 'side', 'down': 'side'
    }, uv_overrides={'north': clasp_edge_r, 'south': clasp_edge_l, 'up': clasp_top_uv, 'down': clasp_bot_uv},
       rot_overrides={'up': 90})

    add_box('clasp_east', [15, 3, 6], [16, 7, 10], {
        'east': 'side', 'north': 'side', 'south': 'side', 'up': 'side', 'down': 'side'
    }, uv_overrides={'north': clasp_edge_l, 'south': clasp_edge_r, 'up': clasp_top_uv, 'down': clasp_bot_uv},
       rot_overrides={'up': 90})

    return {
        'credit': 'Arcane Kinetics: independently hand-drawn 16x16 pixels and authored cuboids',
        'parent': 'minecraft:block/block',
        'ambientocclusion': True,
        'render_type': 'minecraft:cutout',
        'textures': {
            'side': 'create_spellbook:block/focusing_basin',
            'top': 'create_spellbook:block/focusing_basin_top',
            'inner': 'create_spellbook:block/focusing_basin_inner',
            'sump': 'create_spellbook:block/focusing_basin_sump',
            'bottom': 'create_spellbook:block/focusing_basin_bottom',
            'particle': 'create_spellbook:block/focusing_basin_particle',
        },
        'elements': elements,
    }


def main():
    tex_dir = ASSETS / 'textures/block'
    tex_dir.mkdir(parents=True, exist_ok=True)

    side_texture(with_clasp=True).save(tex_dir / 'focusing_basin.png')
    top_texture().save(tex_dir / 'focusing_basin_top.png')
    inner_texture().save(tex_dir / 'focusing_basin_inner.png')
    sump_texture().save(tex_dir / 'focusing_basin_sump.png')
    bottom_texture().save(tex_dir / 'focusing_basin_bottom.png')
    side_texture(with_clasp=False).save(tex_dir / 'focusing_basin_particle.png')

    model = build_model()
    write_json(ASSETS / 'models/block/focusing_basin.json', model)

    states = {
        'variants': {
            f'facing={facing},powered={str(powered).lower()}': {
                'model': 'create_spellbook:block/focusing_basin',
                'y': rotation,
            }
            for facing, rotation in [('north', 0), ('east', 90), ('south', 180), ('west', 270)]
            for powered in [False, True]
        }
    }
    write_json(ASSETS / 'blockstates/focusing_basin.json', states)
    print(f'Generated 16x16 Focusing Basin ({len(model["elements"])} cuboids, 6 16x16 PNGs).')


if __name__ == '__main__':
    main()
