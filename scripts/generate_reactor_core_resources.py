"""Pixel masters for the two black hole cores. Each character is one texel.
No imported material, resampling or procedural noise. Only the inserts move.
"""
from pathlib import Path
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'src/main/resources/assets/create_spellbook'
ART = ROOT / 'build/reports/core-workshop'
TARGET = ASSETS / 'textures/block/reactor_core'
CORES = ('black_hole_reaction_core', 'black_hole_energy_core')
FACES = ('front', 'side', 'top', 'bottom')

# Train casing steel, cold bevels, insulation, purple vitreous enamel, crystal.
INK = dict(zip('0123456789abcdeuvwxyzt!*', (
    '08080f', '11131b', '17191c', '1e2126', '272b30', '303639', '353b3e', '444b4c',
    '52595a', '686c68', '828784', '9aa49d', '15172a', '202640', '2a3157',
    '384575', '4c5496', '6456b6', '8368d8', 'ac84ef', 'd8b4ff', '9774df', 'efe0ff', 'bca2ff',
)))

# Violet flashings at the edges. The steel bearings and the two collector
# saddles occupy the middle, leaving the surrounding iron plates unornamented.
# The zeros in the recesses are replaced by the corresponding insert master.
PLATES = {
    'reaction_front': """
778uvvvvvvvvu877
797xyyzzzyyyx795
6533458888543353
6540000000000453
6550000000000553
6580000000000853
6580000000000853
7380000000000836
6380000000000835
6570000000000753
6570000000000753
6550000000000553
6540000000000453
6544456666544453
687wxxxyyxxxw785
444euuuuuuuue443
""",
    'reaction_side': """
778uvvvvvvvvu877
797xyyzzzyyyx795
6533578778753353
6540000000000453
6550000000000553
6560000000000653
6570000000000753
8uw0000000000wu7
7uv0000000000vu6
6570000000000753
6560000000000653
6550000000000553
6540000000000453
6544567667654453
687wxxxyyxxxw785
444euuuuuuuue443
""",
    'reaction_top': """
778uvvvvvvvvu877
797xyyzzzyyyx795
6753333443333574
vx355577775553wu
vx355833338553wu
vx3583vxxv3853wu
vy373vzyyxv373xv
vy473xx44wx374xv
vx473ww33vw374wu
vx373vxxwwv373wu
vx3583vvvv3853wu
vx355533335553wu
uw355576675553vu
6754444444444574
687wxxxyyxxxw785
444euuuuuuuue443
""",
    'reaction_bottom': """
778uvvvvvvvvu877
797xyyzzzyyyx795
6753589ww9853574
vx400000000004wu
vx500000000005wu
vx800000000008wu
vy900000000009xv
vyw0000000000wxv
vxw0000000000wwu
vx800000000008wu
vx700000000007wu
vx500000000005wu
uw400000000004vu
6754578vv8754574
687wxxxyyxxxw785
444euuuuuuuue443
""",
    'energy_front': """
778uvvvvvvvvu877
797xyyzzzyyyx795
6533335555333353
6556633333366553
65568uvvvvu86553
6543800000083453
7389800000089836
7597800000087956
7476800000086745
6356700000076535
6543600000063453
65566euuuue66553
6556533333356653
6544446666444453
687wxxxyyxxxw785
444euuuuuuuue443
""",
    'energy_side': """
778uvvvvvvvvu877
797xyyzzzyyyx795
6533455775543353
6555538998355553
6553888888883553
6563u000000u3653
6563v000000v3653
7ux3v000000v3xu6
7uw3u000000u3wu6
6563u000000u3653
6563e000000e3653
6563777777773653
6555536776355553
6544455665544453
687wxxxyyxxxw785
444euuuuuuuue443
""",
    'energy_top': """
778uvvvvvvvvu877
797xyyzzzyyyx795
6753333773333574
vx355587785553wu
vx3558wxxw8553wu
vx358000000853wu
vy38w000000w83xv
vy77x000000x77xv
vx77w000000w77wu
vx38w000000w83wu
vx357000000753wu
vx3557vwwv7553wu
uw355576675553vu
6754444664444574
687wxxxyyxxxw785
444euuuuuuuue443
""",
    'energy_bottom': """
778uvvvvvvvvu877
797xyyzzzyyyx795
6753333333333574
vx355544445553wu
vx355899998553wu
vx358777777753wu
vy349711117743xv
vy349711117743xv
vx349711117743wu
vx349711117743wu
vx357766666753wu
vx355766667553wu
uw355544445553vu
6754444444444574
687wxxxyyxxxw785
444euuuuuuuue443
""",
}

IRIS = """
5537887355
537vxxwv35
37wxccuw73
7vx0000cu7
8wc00000uv
vu00000cw8
7uc0000xv7
37wuccxw73
53vwxxv735
5537887355
"""
ARC = ((3,1),(4,1),(5,1),(6,1),(7,2),(7,3),(8,3),(8,4),
       (6,8),(5,8),(4,8),(3,8),(2,7),(2,6),(1,6),(1,5))
CRYSTAL = """
uxyyyv
xyzzwv
xyz*wv
xx*wwv
wxwwwu
vvvvue
"""
FACETS = ((1,0),(2,0),(3,0),(4,0),(4,1),(3,2),(2,3),(1,4))
# Enamel return and exposed interior walls. Use a one-texel strip, never stretch
# a complete square texture around the lip of a single model unit.
LINING = """
2333333333333332
3456655666665543
3445556665555543
2334433333344332
2222222222222222
2cccccccccccccc2
2677777777777762
2euuuuuuuuuuuue2
2uuuuuuuuuuuuuu2
2xxxxxxxxxxxxxx2
2wwwwwwwwwwwwww2
2vvvvvvvvvvvvvv2
2uvvvvvvvvvvvvu2
2deeeeeeeeeeeed2
2cccccccccccccc2
2222222222222222
"""

AXES = {
    'north': (-1, -2, 3), 'south': (1, -2, -3), 'west': (3, -2, 1),
    'east': (-3, -2, -1), 'up': (1, 3, -2), 'down': (1, -3, 2),
}
FACE_KEY = dict(north='front', south='front', west='side', east='side', up='top', down='bottom')


def pixels(master):
    lines = master.split()
    assert all(len(row) == len(lines) for row in lines)
    raw = bytes.fromhex(''.join(INK[ch] for row in lines for ch in row))
    return Image.frombytes('RGB', (len(lines), len(lines)), raw).convert('RGBA')


def insert(key, phase):
    if key == 'aperture':
        image = pixels(IRIS)
        for offset in (0, len(ARC)//2):
            for lag, ch in enumerate('zyx'):
                image.putpixel(ARC[(phase + offset - lag) % len(ARC)], (*bytes.fromhex(INK[ch]), 255))
    else:
        image = pixels(CRYSTAL)
        for lag, ch in enumerate('!z'):
            image.putpixel(FACETS[(phase - lag) % len(FACETS)], (*bytes.fromhex(INK[ch]), 255))
    return image


def lens(machine, face):
    if machine == 'reaction' and face != 'top':
        return 'aperture', 3, 2
    if machine == 'energy' and face != 'bottom':
        return 'collector', 5, 0
    return None, 0, 1


def xyz(normal, u, v, depth):
    point = [0, 0, 0]
    for axis, n in zip(AXES[normal], (u, v, depth)):
        point[abs(axis) - 1] = n if axis > 0 else 16 - n
    return point


def model(name):
    machine = name.split('_')[2]
    prefix = 'create_spellbook:block/reactor_core/'
    textures = {f: prefix + name + '_' + f for f in FACES}
    textures.update(particle=textures['front'], lining=prefix+'energy_crystal_edge')
    window = lens(machine, 'front')[0]
    textures[window] = prefix + window
    elements = []

    def slab(label, rect, depth, material, walls=()):
        # The outward polygon is the precise area visible on this layer. Only
        # attach exposed return faces, with a one-texel depth on every chamfer.
        left, top, right, bottom = rect
        a = xyz(normal, left, top, depth)
        b = xyz(normal, right, bottom, depth+1)
        lower = list(map(min, a, b))
        upper = list(map(max, a, b))
        faces = {normal: {'uv': list(rect), 'texture': '#'+material}}
        if depth == 0:
            faces[normal]['cullface'] = normal
        for local_axis, toward, color_row in walls:
            axis = AXES[normal][local_axis] * toward
            direction = ('east', 'up', 'south')[axis-1] if axis > 0 else ('west', 'down', 'north')[-axis-1]
            span = [hi-lo for lo, hi in zip(lower, upper)]
            dx, dy, _ = AXES[direction]
            width, height = span[abs(dx)-1], span[abs(dy)-1]
            # Horizontal and vertical runs use matching tone ramps on the trim atlas.
            if height == 1:
                uv = [2, color_row, 2+width, color_row+1]
            else:
                faces[direction] = {'uv': [2, color_row, 2+height, color_row+1],
                                    'texture': '#lining', 'rotation': 90}
                continue
            faces[direction] = {'uv': uv, 'texture': '#lining'}
        elements.append({'name': normal+'_'+label, 'from': lower, 'to': upper, 'faces': faces})

    def frame(label, start, cut, depth, material, lip):
        # Four coplanar strips terminate exactly at the aperture.
        lo, hi = start, 16-start
        inner = 16-cut
        def wall(axis, sign):
            return [(axis, sign, lip)] if lip is not None else []
        slab(label+'_upper', (lo, lo, hi, cut), depth, material)
        slab(label+'_lower', (lo, inner, hi, hi), depth, material)
        slab(label+'_left', (lo, cut, cut, inner), depth, material, wall(0,1))
        slab(label+'_right', (inner, cut, hi, inner), depth, material, wall(0,-1))
        if lip is not None:
            # The upper and lower returns span the opening only, omitting the corners.
            for sign, v in [(1,cut),(-1,inner)]:
                axis = AXES[normal][1]*sign
                d = ('east','up','south')[axis-1] if axis>0 else ('west','down','north')[-axis-1]
                a, b = xyz(normal,cut,v,depth), xyz(normal,inner,v,depth+1)
                # Give the return a solid backing in the trim without drawing an extra cap.
                axis_i=abs(axis)-1
                b[axis_i] += -1 if axis>0 else 1
                face = {'uv':[cut,lip,inner,lip+1],'texture':'#lining'}
                if abs(AXES[d][0])!=abs(AXES[normal][0]):
                    face['rotation']=90
                elements.append({'name': normal+'_'+label+'_return_'+d,
                                 'from':list(map(min,a,b)), 'to':list(map(max,a,b)), 'faces':{d:face}})

    for normal, face in FACE_KEY.items():
        key, cut, depth = lens(machine, face)
        frame('shoe', 0, 2, 0, face, 2)
        if not key:
            slab('socket', (2,2,14,14), 1, face)
            continue
        frame('seat', 2, cut, 1, face, 6 if depth==2 else None)
        walls = [(0,-1,10),(0,1,12),(1,-1,9),(1,1,11)] if depth == 0 else []
        slab(key, (cut,cut,16-cut,16-cut), depth, key, walls)
    return {'parent':'minecraft:block/block', 'ambientocclusion':True,
            'textures':textures, 'elements':elements}


def generate():
    TARGET.mkdir(parents=True, exist_ok=True)
    ART.mkdir(parents=True, exist_ok=True)
    proof = Image.new('RGB', (4*160, 2*160), '#16181e')
    for row, name in enumerate(CORES):
        machine = name.split('_')[2]
        for col, face in enumerate(FACES):
            plate = pixels(PLATES[machine+'_'+face])
            key, cut, depth = lens(machine, face)
            if key:
                plate.paste(insert(key, 0), (cut, cut))
            plate.save(TARGET / f'{name}_{face}.png')
            proof.paste(plate.resize((144,144), Image.Resampling.NEAREST), (8+col*160,8+row*160))
        path = ASSETS / 'models/block' / (name+'.json')
        path.write_text(json.dumps(model(name), indent=2)+'\n', encoding='utf8')
    pixels(LINING).save(TARGET/'energy_crystal_edge.png')
    for key, duration in [('aperture', 3), ('collector', 5)]:
        frames = len(ARC)//2 if key == 'aperture' else len(FACETS)
        sheet = Image.new('RGBA', (16, 16*frames))
        for phase in range(frames):
            module = insert(key, phase)
            # Continue the edge into the unused margins to prevent mip colour bleed.
            pad = (16-module.width)//2
            tile = Image.new('RGBA',(16,16))
            for v in range(16):
                for u in range(16):
                    i,j = (max(0,min(module.width-1,n-pad)) for n in (u,v))
                    tile.putpixel((u,v), module.getpixel((i,j)))
            sheet.paste(tile,(0,phase*16))
        sheet.save(TARGET/(key+'.png'))
        metadata = {'animation': {'width':16, 'height':16, 'frametime':duration, 'interpolate':False}}
        (TARGET/(key+'.png.mcmeta')).write_text(json.dumps(metadata,indent=2)+'\n',encoding='utf8')
    proof.save(ART/'faces.png')


if __name__ == '__main__':
    generate()
