"""Rebuild only the two reactor inventory sprites, without touching blocks or recipes."""
from pathlib import Path
import argparse

from PIL import Image


def reactor_item_art(resources):
    """The stabilizer and waste are drawn at HUD resolution, one symbol per pixel."""
    colors = {
        '0': '1a192e', '1': '25243e', '2': '373455', '3': '514777',
        '4': '6754a1', '5': '8d72d3', '6': 'bfa0fe', '7': 'eed5ff',
        '_': '120f21', 'v': '1c1730', 'g': '332455', 'a': '4b3681',
        'b': '6647ae', 'c': '8565d5', 'd': 'ac89ef', 'e': 'd3b1ff',
        'f': 'f8dfff', 'p': 'd156cb', 'q': '8a399d',
    }
    pixels = {k: bytes.fromhex(v+'ff') for k,v in colors.items()}
    pixels['.'] = bytes(4)
    sprites = {
        'black_hole_stabilizer': """
................
......aaaa......
....aadeedaa....
...adeefeddca...
..adeffedcccba..
..aeffedbbbcba..
.acefebavvabcca.
.adddcavvvvabca.
.acddcavvvvabda.
.abcdcbavvabcda.
..abcdcbbbcdda..
..aabcdddeedbg..
...aabcccdcbg...
....gaabbbgg....
......gggg......
................
""",
        'collapsed_matter': """
................
.......__.......
....._3541_.....
..._34532221_...
.._4522211253_..
..132110004631..
._21000__56q11_.
.0210__17p1002_.
.132013p10__13_.
.12565q00__012_.
..04611000122_..
.._1210012231_..
..._21233421_...
....__2111__....
......____......
................
""",
    }
    target = resources/'assets/create_spellbook/textures/item'
    target.mkdir(parents=True, exist_ok=True)
    for name, art in sprites.items():
        rows = art.split()
        assert len(rows)==16 and all(len(row)==16 for row in rows), name
        rgba = b''.join(pixels[c] for c in ''.join(rows))
        Image.frombytes('RGBA', (16,16), rgba).save(target/(name+'.png'))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forge", action="store_true", help="Generate for the Forge 1.20.1 port")
    root = Path(__file__).resolve().parents[1]
    if parser.parse_args().forge:
        root = root / "forge-1.20.1"
    reactor_item_art(root / "src/main/resources")
