"""Mechanical school. Each character is one hand-painted texel, with no transparency.
Run without arguments for a proof or use --write to export the game sprites.
"""
import argparse
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/reports/spell-av'
PATH = 'assets/create_spellbook/textures/gui/spell_icons/'
# Cast shadows, cool and warm reflected light, cut iron, wood/brass and burner flame.
PALETTE = {
    '.': '151219', 'a': '201d24', 'b': '2d2931', 'c': '423c43', 'd': '584d4c', 'e': '766052',
    'r': '26191a', 's': '432823', 'h': '363139', 'i': '514e56', 'j': '72717a',
    'k': '939399', 'l': 'bababe', 'm': 'dad9d4', 'n': 'fff5db',
    'w': '593524', 'x': '86512d', 'y': 'b5783b', 'z': 'd99f52', 'A': 'f4cb79', 'B': 'fff2b2',
    'R': 'a3421c', 'O': 'e77525', 'F': 'ffb43b', 'Y': 'ffeb83',
}
GLYPHS = {
    'gear_missile': '''
aabbaa..BAA..aaa
abaaa...zyy...aa
baa.Az..zyy..Ay.
ac.BAAzzzzzyzAzy
ba..zzAyyyyyzyy.
aa..yAyw..wyyy..
..zAAzw.klh.xyzz
.AAyyzw.jli.xyzy
.wxxzzz.hh.wyyxx
bab.zyyxxxxzyx..
bdd.Ayzzyzzyxy.a
dd.Azyxxyyyxyyy.
xwyyx...yyy..xw.
Azx.besa.yx.aaba
ys.cdecs..bacbaa
wdedccaacbbaaaaa
''',

    'arcane_press': '''
a..hkjihijkjh..a
b.ijllkkllkjih.b
b.hzhhhhhhhhxh.c
c.iywxyyyyxwxh.b
c.ixs.ihhi.swhae
d.hh..lmki..hhad
cabca.lnki.acbad
dabc..lmki..ccad
d.cc..klji..cd.d
dc..jkkkkkkjh.cd
ec.hnmmllllljh.e
bd.klkkkkjjjihdc
a..hhhhhhhhhh..b
bwzyxxABBAzyyxxb
AzyzBBBBBBBBzyyA
srwxxzyxxxyyxwrr
''',

    'power_saw': '''
aabbbcddccbaaaaa
bbccddcbaaaa..aa
cdddcbaa..lh.lm.
ccaaa.l..nmlmmi.
a..k..nmlkkkljjn
b.lmlmlkiiikmmmj
..mmkjijzyyjjkki
lmlkjji.Ayx.ikl.
.lkjkiihwwhjlmml
.jmmliijjjklk.hh
ljkklllmmlmnj..b
hnnljkllj.hhldde
.lh.kljml.bbdddc
.hh.hl.hhaadccba
accabbbbcddcbaaa
abccdddeebbaaaaa
''',

    'arcane_drill': '''
mlhi.abcddcbaaaa
knli..bbaaabcbaa
hjl.Bzw.cccbbaaa
i..BAzyw..aaacba
..zAyx.hklih.aac
a.zxx.klmnjih.ba
c.w..klml.iklh.b
dc.ijlmk.ilnlk.a
ba.kjli.jlmh.h.a
ca.hk.hklmi.jnh.
bba.hiknki.jmki.
acba.hlk.hlmihh.
aadba.h.jmlhjmh.
bcaacba.hkihilk.
abbaacba..h.hikj
aabbaaaca....ahm
''',

    'crushing_wheel': '''
aaabb..lllk..aaa
bb..kmmkjjklk..b
a.klmkjiiikklll.
.lmkkiihhhiijjkh
.mjkih.klllh.ijj
ljji.jllmkjji.hk
mjji.kk.zzxlli.h
lkihik.yAyxhjkhh
.kihij.xywwhjkh.
.ijhhjh.ww.ijiha
ahlhhijhhhhijjha
b.hijhijjjijhh.b
ca.hijhhhhhhh.cc
ic..iihjjiih..bi
jedhh.....hljdde
hijjdeeejjjhhihh
''',

    'piston_launch': '''
aaaabbbca.cdeein
bbccdec.bdeehnli
bcbaaa.edi.jlzh.
ca..bdda.hlyzz.h
a.bdeb..jyAzy.jn
.cdbahkl.xAzh.in
cda.hklmk.xAzh.h
b.hylhklmk.xAzih
.xyAzxiiklh.xyja
AzyxyAy.iii..ihc
yxxyxwzy.h..cadc
hwxxxwwzy.abcdcc
jhwxwwxw.hbcdcea
ijhwxxw..cdeiaab
hijhww.ccde.aade
ihijh.bde.aabcdd
''',

    'ejection_overload': '''
aabaaacllcaaabaa
abcaaclmmlcaacba
acbaclmnnmlcabca
acaclnnnnnnlcaca
bcclnnlmmlnnlccb
c.hhhhhllhhhhh.c
c.bc.i.kl.i.cb.c
d.ki.j.kl.j.ik.d
d.ic.l.ij.l.ci.d
ea...i.ii.i...ae
..kllmmmmmmllk..
ihjjkkkkkkkkjjhi
hihhyyxxxxyyhhih
.hiixwshhswxiih.
a.jhiiijjiiihj.a
a.hhhhiiiihhhh.a
''',

    'blaze_infusion': '''
rrsrr...rrsrrsrr
rsrr.hklkih.rrsr
s..wxlmllkjxw..r
.hwAzyyyxxyzywh.
.ilkkjjjjjjjkki.
.hxw..RRR...wxh.
.iw.RROROORR.wh.
.h.RRFFYFFORR.h.
.hROFYYYYYFRO.h.
.iyFiihYYhiiFyh.
.ixOFFYYYYFFOxi.
.hxwROFFFFROwxh.
.hijyyzyyzyyjih.
s.hihwwxxwwhih.s
rss.hijjjjjh.ssr
srssrrsRRsrrssrr
''',

    'brass_exoskeleton': '''
rssrr.aaaa.rrssr
sr..ihh..hhi..rs
.AAzy.j..j.yzAA.
BAyzyk.ii.kyzyAB
zxxwzAx..xAzwxxz
xw.hAzzAAzzAh.wx
hj.hyyyyyyyyh.jh
ki.jhxxzzxxhj.ik
ih.yABz..zBAy.hi
yh.xzyyllyyzx.hy
zh.hx.hkkh.xh.hz
xh.hzyyAyyyzh.hx
hh.hxyyxxyyxh.hh
ji.ixhyyyyhxi.ij
hh.hhyzAAzyhh.hh
rs.hwxhhhhxwh.sr
''',

    'fan_smelting': '''
yijhikkkkjihjjiy
ihhjjhhhhhjjjhhi
hhi.mllkh.RR.ihj
hi.jnmllh.OOR.ih
i.R.jmlkh..Rlj.h
j.OR.jlhi.ikmlhi
j.OR.hihhjllnlhi
h.hijkhAAhkkjj.h
h.jjkkhAAhkjih.h
ihlmlljhhih.RO.j
ihlmki.ihlj.RO.j
h.jlR..hklmj.R.i
hi.ROO.hklmmj.ih
jhi.RR.hklml.ihh
ihhjjjhhhhhjjhhi
yijjhijkkkkihjiy
''',

    'press_barrage': '''
jyzzxh.bba.iyxyh
jihhih.bba.hkkih
h.lkh.yAzxh.ij.h
a.lkh.ihhih.lk.a
b.lkh..jkh..lk.b
c.jkh..jkh..ki.c
c.jih..jkh.klkjh
d.jih..jkh.lliih
hilkkh.jkh.hhhhh
hnmlkh.jkh.zyyxw
hiiiih.jih..ccb.
.wwyx.hjkkh.adae
zyxw.hmlmljh.ba.
cs.adhlkkkjhcbyx
b.ayx.hhhhh.zyxs
rxzABBzzzyAAAzyr
''',

    'stress_drive': '''
aabbc..aaacbaaaa
bbca.hjklih.abba
acd.ikmmlk.hilhb
cd.klh.ah.hlmkhc
d.kmh.bba.nmmjh.
c.lh.acba.hhhha.
b.il.bxyzx.bacca
a.ih.yABAzy.abc.
a.hh.xzAzyyx..ci
aac.bwxyxAzyx.hj
abc.a.ww.xAzyhjh
bcdccbaaa.xAzxyx
adih..accb.hzBAy
abijlih...hlyAzx
aab.hkljjklh.xy.
aaab.ahhih.a..aa
''',

    'mechanic': '''
rsrrsrrss.ww..sr
rsrsrrs..yAzz.rr
rrs..a.jjzBAyx.s
s.hljjk.jAzyyw.s
.hklki.hxyxxh.sa
.ijh..jlyyyih.a.
.hha.hlk.xxjh.bc
aa.b.hki..hih.dc
ab.hjyzyh.ahh.cb
ba.jyBzyjh....cd
a.hjzAywjh.ijhca
.hhwwxyh.hyyxyh.
.hAzyyxyyAzzzzh.
.ixyzzAzyyxyyxh.
.hihhhhhhhhhjih.
rr.wwwwwwwwww.rr
''',

    'mechanical_master': '''
rsy.rrs..srr.ysr
rzAysr.zz.rsyAzr
s.Azy.zBBz.yzA.s
r.yAzx.AA.xzAy.r
rs.yzzzyyzzzy.sr
rr..yhAAAAhy..rr
r.hlijhhhhjilh.r
.hlmnj.zz.jnmlh.
.hjlj.xAAx.jljh.
s.hh.xzBBzx.hh.s
s.xhxyAhhAyxhx.s
.xyzyihllhiyzyx.
.yAzhilAAlihzAy.
.xzyAhjzzjhAyzx.
.hhxyyyyyyyyxhh.
r..hhhhhhhhhh..r
''',
}


def sprite(name):
    rows = GLYPHS[name].split()
    if len(rows) != 16 or any(len(row) != 16 for row in rows):
        raise ValueError(name)
    return Image.frombytes('RGB', (16, 16), b''.join(bytes.fromhex(PALETTE[p]) for p in ''.join(rows)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    proof = Image.new('RGB', (7 * 128, 2 * 164), '#343136')
    for index, name in enumerate(GLYPHS):
        tile = sprite(name)
        if args.write:
            tile.save(ROOT / 'src/main/resources' / PATH / (name + '.png'))
            if name == 'brass_exoskeleton':
                tile.save(ROOT / 'src/main/resources/assets/create_spellbook/textures/mob_effect/brass_exoskeleton.png')
        x, y = index % 7 * 128, index // 7 * 164
        proof.paste(tile.resize((112, 112), Image.Resampling.NEAREST), (x + 8, y + 8))
        proof.paste(tile.resize((32, 32), Image.Resampling.NEAREST), (x + 48, y + 126))
        proof.paste(tile, (x + 20, y + 134))
    proof.save(OUT / 'icons.png')


if __name__ == '__main__':
    main()
