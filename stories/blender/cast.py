"""The cast of İnsanlık Deneyi #1, built in Blender as blocky plastic figures.

Every character has a fixed look (colours, clothes, hair, face), so they stay the same
in every shot. Run inside Blender's Python (`import bpy`). Blender is Z-up; a figure faces -Y.
"""
import math
import os

import bpy
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TEX_DIR = os.path.join(HERE, "..", "..", "cache", "blender_tex")
os.makedirs(TEX_DIR, exist_ok=True)

# ----------------------------------------------------------------- the cast
# colours are sRGB 0-255; every character has its own palette so nobody can be mixed up
CAST = {
    "MAN": dict(label="The honest man", skin=(232, 186, 148), top=(112, 116, 124), top_kind="sweater",
                legs=(38, 50, 92), shoes=(70, 48, 34), hair=(34, 27, 24), hair_style="short"),
    "WIFE": dict(label="His wife", skin=(238, 198, 162), top=(120, 162, 124), top_kind="dress",
                 legs=(120, 162, 124), shoes=(150, 104, 74), hair=(118, 64, 38), hair_style="long",
                 lashes=True, skirt=True),
    "BOSS": dict(label="The boss", skin=(228, 184, 146), top=(32, 32, 38), top_kind="suit",
                 legs=(30, 30, 36), shoes=(18, 18, 20), hair=(156, 156, 158), hair_style="slick"),
    "FRIEND": dict(label="Best friend", skin=(242, 202, 168), top=(232, 176, 36), top_kind="hoodie",
                   legs=(44, 42, 46), shoes=(236, 236, 236), hair=(206, 100, 36), hair_style="curly"),
    "BOY": dict(label="The boy", skin=(236, 192, 154), top=(122, 78, 46), top_kind="jacket",
                legs=(94, 124, 176), shoes=(92, 60, 38), hair=(96, 60, 38), hair_style="cap",
                cap=(46, 70, 156), blush=True, scale=0.64, head_scale=1.22),
    "COWORKER_1": dict(label="Coworker", skin=(222, 176, 136), top=(196, 214, 236), top_kind="shirt",
                       legs=(64, 64, 74), shoes=(30, 30, 30), hair=(84, 52, 34), hair_style="short",
                       glasses=True),
    "COWORKER_2": dict(label="Coworker", skin=(190, 140, 104), top=(156, 124, 178), top_kind="blouse",
                       legs=(64, 64, 74), shoes=(30, 30, 30), hair=(36, 28, 26), hair_style="long", lashes=True),
    # passers-by: muted colours that never match the main cast
    "PASSER_1": dict(label="Passer-by", skin=(214, 168, 128), top=(150, 46, 44), top_kind="blouse",
                     legs=(40, 40, 46), shoes=(30, 24, 22), hair=(70, 44, 30), hair_style="long", lashes=True),
    "PASSER_2": dict(label="Passer-by", skin=(176, 126, 92), top=(62, 84, 62), top_kind="jacket",
                     legs=(96, 88, 74), shoes=(50, 40, 32), hair=(28, 24, 22), hair_style="short"),
    "PASSER_3": dict(label="Passer-by", skin=(236, 196, 164), top=(156, 120, 82), top_kind="sweater",
                     legs=(80, 72, 62), shoes=(40, 32, 28), hair=(208, 206, 200), hair_style="slick"),
    # ------------------------------------------------ episode 2: the man who never got angry
    "DAD": dict(label="The calm man", skin=(226, 182, 144), top=(196, 172, 130), top_kind="coat",
                legs=(70, 62, 54), shoes=(56, 40, 30), hair=(92, 76, 64), hair_style="receding"),
    "DAD_KID": dict(label="Him as a boy", skin=(232, 188, 150), top=(84, 140, 112), top_kind="stripes",
                    legs=(70, 90, 140), shoes=(200, 200, 204), hair=(92, 70, 52), hair_style="short",
                    blush=True, scale=0.62, head_scale=1.22),
    "DAD_YOUNG": dict(label="Him at 18", skin=(230, 186, 148), top=(58, 72, 104), top_kind="sweater",
                      legs=(52, 56, 64), shoes=(220, 220, 222), hair=(92, 70, 52), hair_style="short"),
    "GIRL": dict(label="His daughter", skin=(238, 196, 160), top=(244, 196, 40), top_kind="raincoat",
                 legs=(60, 82, 130), shoes=(196, 52, 60), hair=(112, 74, 44), hair_style="braids",
                 lashes=True, blush=True, scale=0.66, head_scale=1.22, ties=(196, 52, 60)),
    "VENDOR": dict(label="The fruit seller", skin=(214, 168, 130), top=(120, 92, 66), top_kind="vest",
                   legs=(72, 70, 66), shoes=(40, 32, 26), hair=(226, 224, 218), hair_style="flatcap",
                   cap=(92, 88, 80), mustache=(236, 234, 228), brow_col=(226, 224, 218)),
    "BULLY": dict(label="The bully", skin=(220, 172, 134), top=(28, 26, 26), top_kind="leather",
                  legs=(56, 66, 86), shoes=(24, 22, 22), hair=(40, 32, 28), hair_style="buzz", broad=1.16),
    "MANAGER": dict(label="His old boss", skin=(224, 180, 140), top=(40, 50, 78), top_kind="suit",
                    legs=(40, 50, 78), shoes=(18, 18, 20), hair=(30, 26, 24), hair_style="slick", glasses=True,
                    tie=(70, 110, 170)),
    "KID_A": dict(label="Schoolyard kid", skin=(240, 200, 166), top=(206, 64, 52), top_kind="shirt",
                  legs=(60, 60, 70), shoes=(30, 30, 30), hair=(214, 168, 72), hair_style="short",
                  scale=0.64, head_scale=1.22),
    "KID_B": dict(label="Schoolyard kid", skin=(186, 136, 100), top=(64, 108, 196), top_kind="hoodie",
                  legs=(44, 42, 46), shoes=(236, 236, 236), hair=(30, 24, 22), hair_style="curly",
                  scale=0.66, head_scale=1.22),
    "EXFRIEND_A": dict(label="Old friend", skin=(236, 194, 158), top=(160, 60, 70), top_kind="jacket",
                       legs=(40, 46, 70), shoes=(30, 30, 30), hair=(180, 120, 60), hair_style="slick"),
    "EXFRIEND_B": dict(label="Old friend", skin=(200, 150, 112), top=(220, 220, 214), top_kind="hoodie",
                       legs=(46, 50, 46), shoes=(190, 60, 50), hair=(36, 28, 24), hair_style="curly"),
    # episode 3 - The Man from 1026
    "SMITH": dict(label="The blacksmith", skin=(222, 174, 132), top=(112, 82, 56), top_kind="tunic",
                  legs=(84, 74, 60), shoes=(70, 50, 34), hair=(52, 36, 26), hair_style="shaggy"),
    "SMITH_NOW": dict(label="Him, in 2026", skin=(222, 174, 132), top=(66, 70, 80), top_kind="hoodie",
                      legs=(48, 54, 70), shoes=(70, 50, 34), hair=(52, 36, 26), hair_style="shaggy"),
    "PROF": dict(label="The professor", skin=(236, 198, 166), top=(44, 112, 118), top_kind="coat",
                 legs=(52, 52, 58), shoes=(60, 34, 30), hair=(176, 176, 178), hair_style="bob", glasses=True,
                 lashes=True),
    "SON": dict(label="His son (1026)", skin=(226, 180, 140), top=(206, 192, 160), top_kind="linen",
                legs=(120, 98, 72), shoes=(96, 70, 46), hair=(70, 48, 32), hair_style="shaggy",
                blush=True, scale=0.6, head_scale=1.22),
    # episode 4 - The Man Who Went 1000 Light-Years Away
    "ASTRONAUT": dict(label="The astronaut", skin=(214, 166, 126), top=(232, 234, 236), top_kind="spacesuit",
                      legs=(222, 224, 226), shoes=(110, 114, 120), hair=(46, 36, 30), hair_style="buzz"),
    "DAUGHTER": dict(label="His daughter (6)", skin=(228, 184, 146), top=(196, 46, 52), top_kind="cardigan",
                     legs=(64, 70, 96), shoes=(236, 220, 120), hair=(88, 54, 34), hair_style="curly",
                     lashes=True, blush=True, scale=0.6, head_scale=1.22),
    "DAUGHTER_TEEN": dict(label="At 16", skin=(228, 184, 146), top=(196, 46, 52), top_kind="cardigan",
                          legs=(64, 70, 96), shoes=(236, 220, 120), hair=(88, 54, 34), hair_style="curly",
                          lashes=True, scale=0.9, head_scale=1.06),
    "DAUGHTER_ADULT": dict(label="At 40", skin=(226, 180, 142), top=(170, 44, 50), top_kind="cardigan",
                           legs=(60, 62, 76), shoes=(90, 60, 46), hair=(80, 50, 32), hair_style="curly", lashes=True),
    "DAUGHTER_OLD": dict(label="At 85", skin=(222, 178, 144), top=(150, 52, 56), top_kind="cardigan",
                         legs=(70, 70, 80), shoes=(90, 60, 46), hair=(214, 212, 208), hair_style="curly", lashes=True,
                         glasses=True),
    "GUIDE": dict(label="The guide (4026)", skin=(206, 160, 124), top=(226, 222, 212), top_kind="robe",
                  legs=(226, 222, 212), shoes=(200, 196, 186), hair=(196, 196, 204), hair_style="bob", skirt=True,
                  lashes=True),
    "FUTURE_1": dict(label="Future citizen", skin=(184, 136, 100), top=(196, 216, 204), top_kind="robe",
                     legs=(196, 216, 204), shoes=(210, 210, 204), hair=(30, 26, 24), hair_style="buzz", skirt=True),
    "FUTURE_2": dict(label="Future citizen", skin=(240, 204, 176), top=(204, 210, 230), top_kind="robe",
                     legs=(204, 210, 230), shoes=(210, 210, 204), hair=(220, 196, 150), hair_style="long",
                     skirt=True, lashes=True),
    # episode 5 - The World Where No One Dies
    "ELDER": dict(label="The man (700)", skin=(230, 188, 152), top=(238, 238, 234), top_kind="minimal",
                  legs=(226, 226, 222), shoes=(214, 214, 210), hair=(60, 44, 34), hair_style="slick"),
    "SCIENTIST": dict(label="The scientist", skin=(198, 150, 112), top=(246, 246, 246), top_kind="labcoat",
                      legs=(54, 62, 84), shoes=(40, 40, 44), hair=(32, 26, 24), hair_style="bob", lashes=True,
                      glasses=True),
    "LEADER_1": dict(label="Same leader", skin=(226, 182, 144), top=(48, 40, 44), top_kind="suit",
                     legs=(48, 40, 44), shoes=(18, 18, 20), hair=(120, 84, 52), hair_style="slick",
                     tie=(150, 40, 44)),
    "LEADER_2": dict(label="Same leader", skin=(204, 156, 118), top=(84, 86, 92), top_kind="suit",
                     legs=(84, 86, 92), shoes=(18, 18, 20), hair=(28, 24, 22), hair_style="bob", lashes=True),
    "YOUNG_1": dict(label="Park visitor", skin=(236, 194, 160), top=(110, 150, 196), top_kind="hoodie",
                    legs=(70, 70, 78), shoes=(236, 236, 236), hair=(160, 104, 56), hair_style="long", lashes=True),
    "YOUNG_2": dict(label="Park visitor", skin=(190, 140, 104), top=(204, 150, 92), top_kind="jacket",
                    legs=(52, 58, 70), shoes=(40, 34, 30), hair=(30, 24, 22), hair_style="short"),
    # episode 6 - The World Where Everyone Is Equally Rich
    "GARDENER": dict(label="The gardener", skin=(212, 162, 122), top=(176, 194, 212), top_kind="apron",
                     apron=(62, 110, 66), legs=(112, 98, 74), shoes=(72, 52, 36), hair=(206, 204, 198),
                     hair_style="strawhat", hat=(218, 190, 124), band=(96, 64, 40), brow_col=(206, 204, 198)),
    "JOURNALIST": dict(label="The journalist", skin=(240, 204, 176), top=(28, 30, 36), top_kind="sleek",
                       legs=(232, 232, 236), shoes=(22, 22, 24), hair=(176, 72, 46), hair_style="long", lashes=True),
    "CITIZEN_A": dict(label="Citizen", skin=(226, 182, 146), top=(200, 196, 188), top_kind="minimal",
                      legs=(120, 118, 114), shoes=(236, 236, 236), hair=(60, 44, 32), hair_style="short"),
    "CITIZEN_B": dict(label="Citizen", skin=(196, 146, 108), top=(200, 196, 188), top_kind="minimal",
                      legs=(120, 118, 114), shoes=(236, 236, 236), hair=(28, 24, 22), hair_style="bob", lashes=True),
    "INFLUENCER": dict(label="Wants to be known", skin=(234, 190, 156), top=(236, 84, 140), top_kind="jacket",
                       legs=(250, 250, 250), shoes=(250, 220, 60), hair=(240, 220, 120), hair_style="slick"),
    # episode 7 - The People Who Knew the Day They Would Die
    "HUSBAND": dict(label="The man (one day left)", skin=(218, 170, 130), top=(150, 104, 70), top_kind="cardigan",
                    legs=(66, 70, 84), shoes=(70, 50, 36), hair=(86, 58, 40), hair_style="short"),
    "HIS_WIFE": dict(label="His wife", skin=(232, 190, 154), top=(112, 140, 170), top_kind="blouse",
                     legs=(54, 54, 62), shoes=(120, 70, 60), hair=(40, 30, 26), hair_style="long", lashes=True),
    "LITTLE_SON": dict(label="Their son (5)", skin=(228, 184, 146), top=(150, 190, 230), top_kind="pajamas",
                       legs=(150, 190, 230), shoes=(236, 236, 236), hair=(86, 58, 40), hair_style="short",
                       blush=True, scale=0.6, head_scale=1.22),
    "MOTHER": dict(label="His mother", skin=(226, 184, 152), top=(170, 120, 130), top_kind="shawl",
                   legs=(90, 80, 84), shoes=(60, 44, 40), hair=(232, 232, 230), hair_style="bob", lashes=True,
                   glasses=True, brow_col=(220, 220, 218)),
    "OLD_FRIEND": dict(label="His childhood friend", skin=(196, 144, 106), top=(84, 110, 80), top_kind="jacket",
                       legs=(100, 92, 80), shoes=(40, 34, 30), hair=(40, 32, 28), hair_style="receding"),
    "CLERK": dict(label="Bank clerk", skin=(236, 196, 164), top=(60, 64, 72), top_kind="suit",
                  legs=(60, 64, 72), shoes=(18, 18, 20), hair=(170, 120, 70), hair_style="bob", lashes=True,
                  tie=(60, 120, 150)),
    "DATE_M": dict(label="On a date", skin=(226, 180, 140), top=(200, 80, 60), top_kind="shirt",
                   legs=(50, 56, 70), shoes=(30, 30, 30), hair=(30, 26, 24), hair_style="slick"),
    "DATE_W": dict(label="On a date", skin=(204, 156, 118), top=(236, 220, 160), top_kind="dress",
                   legs=(236, 220, 160), shoes=(150, 60, 70), hair=(60, 40, 30), hair_style="long", lashes=True,
                   skirt=True),
    # episode 8 - The World Where No One Could Be Alone
    "YOUNG_MAN": dict(label="The young man", skin=(232, 190, 156), top=(96, 120, 110), top_kind="hoodie",
                      legs=(58, 60, 66), shoes=(236, 236, 236), hair=(150, 116, 70), hair_style="shaggy"),
    "PAINTER": dict(label="The woman", skin=(214, 164, 124), top=(110, 140, 180), top_kind="painter",
                    legs=(220, 210, 190), shoes=(170, 60, 50), hair=(130, 60, 40), hair_style="curly", lashes=True),
    "BABY": dict(label="A newborn", skin=(240, 200, 170), top=(240, 236, 220), top_kind="minimal",
                 legs=(240, 236, 220), shoes=(240, 236, 220), hair=(120, 90, 60), hair_style="buzz", blush=True,
                 scale=0.36, head_scale=1.4),
    "FAM_DAD": dict(label="Family", skin=(224, 178, 140), top=(70, 80, 96), top_kind="sweater",
                    legs=(60, 60, 64), shoes=(40, 34, 30), hair=(60, 44, 32), hair_style="short"),
    "FAM_MUM": dict(label="Family", skin=(230, 188, 152), top=(180, 90, 80), top_kind="cardigan",
                    legs=(70, 66, 72), shoes=(60, 40, 36), hair=(170, 110, 60), hair_style="bob", lashes=True),
    "FAM_TEEN": dict(label="Family", skin=(228, 184, 146), top=(230, 200, 80), top_kind="hoodie",
                     legs=(50, 60, 80), shoes=(236, 236, 236), hair=(60, 44, 32), hair_style="long", lashes=True,
                     scale=0.86, head_scale=1.08),
    # episode 9 - The Man Who Sold His Memories
    "SELLER": dict(label="The man", skin=(222, 176, 138), top=(40, 52, 78), top_kind="coat",
                   legs=(64, 62, 60), shoes=(52, 40, 32), hair=(58, 48, 42), hair_style="short"),
    "MEM_CLERK": dict(label="Memory clerk", skin=(238, 204, 178), top=(244, 244, 240), top_kind="suit",
                      legs=(244, 244, 240), shoes=(230, 230, 226), hair=(226, 214, 190), hair_style="slick",
                      lashes=True, tie=(150, 190, 220)),
    "OLD_MUM": dict(label="His mother", skin=(232, 192, 160), top=(198, 150, 84), top_kind="cardigan",
                    legs=(110, 96, 90), shoes=(80, 56, 44), hair=(204, 204, 204), hair_style="bun", lashes=True,
                    brow_col=(200, 200, 198)),
    "BUYER": dict(label="A buyer", skin=(200, 150, 112), top=(120, 70, 110), top_kind="blouse",
                  legs=(50, 50, 58), shoes=(30, 30, 30), hair=(36, 28, 24), hair_style="long", lashes=True),
    # episode 10 - The Last Human in the Universe
    "LAST_MAN": dict(label="The last human", skin=(220, 174, 136), top=(128, 134, 140), top_kind="jumpsuit",
                     legs=(128, 134, 140), shoes=(60, 62, 66), hair=(196, 196, 192), hair_style="short",
                     brow_col=(180, 180, 176)),
}

DOG = dict(fur=(212, 160, 86), belly=(234, 200, 140), grey=(226, 220, 206), nose=(30, 24, 22),
           collar=(150, 40, 44))


def lin(c):
    """sRGB 0-255 -> linear 0-1 (Blender colour inputs are linear)."""
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


# ------------------------------------------------------------- textures (PIL)
S = 1024  # drawn large, downscaled for smooth edges


def _save(im, name):
    p = os.path.join(TEX_DIR, name)
    im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(p)
    return p


def face_png(who, mouth="neutral", brows="neutral", eyes="open"):
    sp = CAST[who]
    name = f"face_{who}_{mouth}_{brows}_{eyes}.png"
    p = os.path.join(TEX_DIR, name)
    if os.path.exists(p):
        return p
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S / 256
    dark = (38, 26, 22, 255)
    if sp.get("beard"):
        # short, neatly trimmed beard: thin jawline + small chin + light moustache,
        # drawn on its own layer, softened and semi-transparent (stubble look)
        bl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bl)
        bc = sp["beard"] + (255,)
        # jawline band: thin sideburns widening gently into a short, rounded chin
        bd.polygon([(4 * k, 150 * k), (16 * k, 150 * k), (24 * k, 204 * k), (62 * k, 236 * k),
                    (194 * k, 236 * k), (232 * k, 204 * k), (240 * k, 150 * k), (252 * k, 150 * k),
                    (252 * k, 220 * k), (210 * k, 256 * k), (46 * k, 256 * k), (4 * k, 220 * k)], fill=bc)
        # small chin patch under the lower lip
        bd.rounded_rectangle([112 * k, 226 * k, 144 * k, 246 * k], int(10 * k), fill=bc)
        # thin moustache, slightly curved ends
        bd.rounded_rectangle([102 * k, 166 * k, 154 * k, 175 * k], int(5 * k), fill=bc)
        bl = bl.filter(ImageFilter.GaussianBlur(0.7 * k))
        a = bl.getchannel("A").point(lambda v: int(v * 0.92))
        bl.putalpha(a)
        im.alpha_composite(bl)
    if sp.get("mustache"):
        ml = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        md = ImageDraw.Draw(ml)
        mcol = sp["mustache"] + (255,)
        md.rounded_rectangle([90 * k, 160 * k, 166 * k, 180 * k], int(10 * k), fill=mcol)
        md.ellipse([82 * k, 166 * k, 104 * k, 186 * k], fill=mcol)
        md.ellipse([152 * k, 166 * k, 174 * k, 186 * k], fill=mcol)
        ml = ml.filter(ImageFilter.GaussianBlur(0.8 * k))
        im.alpha_composite(ml)
    ey = 104
    for cx in (78, 178):
        if eyes in ("closed", "happy"):
            if eyes == "happy":
                d.arc([(cx - 24) * k, (ey - 8) * k, (cx + 24) * k, (ey + 30) * k], 200, 340, fill=dark, width=int(9 * k))
            else:
                d.line([(cx - 22) * k, (ey + 8) * k, (cx + 22) * k, (ey + 8) * k], fill=dark, width=int(8 * k))
        elif eyes == "wide":
            d.ellipse([(cx - 25) * k, (ey - 26) * k, (cx + 25) * k, (ey + 32) * k], fill=(250, 250, 247, 255))
            d.ellipse([(cx - 11) * k, (ey - 8) * k, (cx + 11) * k, (ey + 16) * k], fill=(96, 62, 36, 255))
            d.ellipse([(cx - 6) * k, (ey - 3) * k, (cx + 6) * k, (ey + 11) * k], fill=(20, 14, 12, 255))
            d.ellipse([(cx - 9) * k, (ey - 6) * k, (cx - 2) * k, (ey + 1) * k], fill=(255, 255, 255, 255))
        elif eyes in ("lookl", "lookr", "down"):
            ox, oy = {"lookl": (7, 0), "lookr": (-7, 0), "down": (0, 7)}[eyes]
            d.rounded_rectangle([(cx - 22) * k, (ey - 20) * k, (cx + 22) * k, (ey + 26) * k], int(14 * k),
                                fill=(250, 250, 247, 255))
            d.ellipse([(cx - 14 + ox) * k, (ey - 11 + oy) * k, (cx + 14 + ox) * k, (ey + 19 + oy) * k], fill=(96, 62, 36, 255))
            d.ellipse([(cx - 7 + ox) * k, (ey - 2 + oy) * k, (cx + 7 + ox) * k, (ey + 13 + oy) * k], fill=(20, 14, 12, 255))
            if eyes == "down":
                d.rectangle([(cx - 23) * k, (ey - 22) * k, (cx + 23) * k, (ey - 6) * k], fill=tuple(sp["skin"]) + (255,))
                d.line([(cx - 22) * k, (ey - 6) * k, (cx + 22) * k, (ey - 6) * k], fill=dark, width=int(4 * k))
        else:
            d.rounded_rectangle([(cx - 22) * k, (ey - 20) * k, (cx + 22) * k, (ey + 26) * k], int(14 * k),
                                fill=(250, 250, 247, 255))
            d.ellipse([(cx - 15) * k, (ey - 12) * k, (cx + 15) * k, (ey + 24) * k], fill=(96, 62, 36, 255))
            d.ellipse([(cx - 8) * k, (ey - 2) * k, (cx + 8) * k, (ey + 16) * k], fill=(20, 14, 12, 255))
            d.ellipse([(cx - 12) * k, (ey - 9) * k, (cx - 3) * k, (ey + 0) * k], fill=(255, 255, 255, 255))
            if sp.get("lashes"):
                d.line([(cx - 24) * k, (ey - 18) * k, (cx + 24) * k, (ey - 22) * k], fill=dark, width=int(5 * k))
    # brows: (outer dy, inner dy)
    br = {"neutral": (0, 0), "sad": (6, -10), "angry": (-8, 10), "raised": (-10, -10), "soft": (2, -4)}[brows]
    bcol = (sp.get("brow_col") or sp.get("beard") or sp["hair"]) + (255,)
    for cx, sgn in ((78, 1), (178, -1)):
        d.line([((cx - 24 * sgn) * k, (62 + br[0]) * k), ((cx + 24 * sgn) * k, (62 + br[1]) * k)],
               fill=bcol, width=int(11 * k))
    if sp.get("glasses"):
        for cx in (78, 178):
            d.rounded_rectangle([(cx - 30) * k, (ey - 26) * k, (cx + 30) * k, (ey + 32) * k], int(12 * k),
                                outline=(30, 30, 34, 255), width=int(6 * k))
        d.line([(108 * k, ey * k), (148 * k, ey * k)], fill=(30, 30, 34, 255), width=int(6 * k))
    # small nose shadow
    d.rounded_rectangle([120 * k, 136 * k, 136 * k, 150 * k], int(6 * k), fill=(0, 0, 0, 34))
    my = 196 if not sp.get("mustache") else 204
    mc = (92, 36, 34, 255)
    if mouth == "smile":
        d.arc([96 * k, (my - 34) * k, 160 * k, (my + 10) * k], 20, 160, fill=mc, width=int(8 * k))
    elif mouth == "big_smile":
        d.chord([86 * k, (my - 30) * k, 170 * k, (my + 28) * k], 0, 180, fill=(120, 34, 38, 255))
        d.rectangle([100 * k, (my - 1) * k, 156 * k, (my + 7) * k], fill=(250, 250, 250, 255))
    elif mouth == "frown":
        d.arc([102 * k, (my - 2) * k, 154 * k, (my + 30) * k], 200, 340, fill=mc, width=int(8 * k))
    elif mouth == "open":
        d.ellipse([108 * k, (my - 14) * k, 148 * k, (my + 22) * k], fill=(120, 34, 38, 255))
    elif mouth == "flat":
        d.line([104 * k, (my + 2) * k, 152 * k, (my + 2) * k], fill=mc, width=int(8 * k))
    elif mouth == "talk1":
        d.ellipse([106 * k, (my - 6) * k, 150 * k, (my + 12) * k], fill=(120, 34, 38, 255))
    elif mouth == "talk2":
        d.rounded_rectangle([100 * k, (my - 14) * k, 156 * k, (my + 22) * k], int(17 * k), fill=(120, 34, 38, 255))
        d.rounded_rectangle([108 * k, (my - 11) * k, 148 * k, (my - 3) * k], int(3 * k), fill=(250, 250, 250, 255))
        d.ellipse([112 * k, (my + 8) * k, 144 * k, (my + 21) * k], fill=(214, 96, 96, 255))
    elif mouth == "shout":
        d.rounded_rectangle([92 * k, (my - 20) * k, 164 * k, (my + 28) * k], int(16 * k), fill=(110, 28, 32, 255))
        d.rounded_rectangle([100 * k, (my - 17) * k, 156 * k, (my - 6) * k], int(3 * k), fill=(250, 250, 250, 255))
        d.rounded_rectangle([104 * k, (my + 17) * k, 152 * k, (my + 25) * k], int(3 * k), fill=(244, 244, 244, 255))
    elif mouth == "smile1":
        d.chord([94 * k, (my - 22) * k, 162 * k, (my + 14) * k], 0, 180, fill=(120, 34, 38, 255))
    elif mouth == "grin":
        d.rounded_rectangle([92 * k, (my - 10) * k, 164 * k, (my + 12) * k], int(8 * k), fill=(250, 250, 250, 255),
                            outline=mc, width=int(4 * k))
        for gx in (110, 128, 146):
            d.line([gx * k, (my - 8) * k, gx * k, (my + 10) * k], fill=(190, 180, 176, 255), width=int(2 * k))
    else:
        d.arc([106 * k, (my - 18) * k, 150 * k, (my + 8) * k], 30, 150, fill=mc, width=int(7 * k))
    if sp.get("blush"):
        for cx in (58, 198):
            d.ellipse([(cx - 18) * k, 146 * k, (cx + 18) * k, 166 * k], fill=(236, 140, 130, 140))
    return _save(im, name)


def top_png(who):
    sp = CAST[who]
    name = f"top_{who}.png"
    p = os.path.join(TEX_DIR, name)
    if os.path.exists(p):
        return p
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S / 128
    base = sp["top"]
    dk = tuple(int(c * 0.78) for c in base) + (255,)
    kind = sp["top_kind"]
    if kind == "sweater":
        for y in range(0, 128, 6):
            d.line([0, y * k, S, y * k], fill=tuple(int(c * 0.93) for c in base) + (255,), width=int(1.2 * k))
        d.rectangle([0, 0, S, 10 * k], fill=dk); d.rectangle([0, 118 * k, S, S], fill=dk)
        d.polygon([(42 * k, 0), (86 * k, 0), (64 * k, 20 * k)], fill=dk)
    elif kind == "suit":
        d.polygon([(38 * k, 0), (90 * k, 0), (64 * k, 66 * k)], fill=(244, 244, 244, 255))
        d.polygon([(58 * k, 4 * k), (70 * k, 4 * k), (68 * k, 60 * k), (64 * k, 72 * k), (60 * k, 60 * k)], fill=sp.get("tie", (190, 28, 34)) + (255,))
        d.line([(38 * k, 0), (64 * k, 70 * k), (90 * k, 0)], fill=dk, width=int(3 * k))
        for y in (82, 100):
            d.ellipse([62 * k, y * k, 67 * k, (y + 5) * k], fill=(20, 20, 20, 255))
    elif kind == "hoodie":
        d.polygon([(36 * k, 0), (92 * k, 0), (64 * k, 18 * k)], fill=dk)
        for x in (52, 76):
            d.line([(x * k, 6 * k), (x * k, 44 * k)], fill=(245, 245, 245, 255), width=int(4 * k))
        d.rounded_rectangle([28 * k, 78 * k, 100 * k, 120 * k], int(6 * k), outline=dk, width=int(4 * k))
    elif kind == "jacket":
        d.line([(64 * k, 0), (64 * k, S)], fill=dk, width=int(4 * k))
        d.polygon([(40 * k, 0), (64 * k, 34 * k), (88 * k, 0)], fill=(226, 216, 196, 255))
        d.rectangle([14 * k, 70 * k, 40 * k, 92 * k], fill=(168, 134, 100, 255))
        d.rectangle([88 * k, 30 * k, 108 * k, 46 * k], fill=(168, 134, 100, 255))
    elif kind == "dress":
        d.polygon([(46 * k, 0), (82 * k, 0), (64 * k, 22 * k)], fill=CAST[who]["skin"] + (255,))
        d.rectangle([0, 60 * k, S, 68 * k], fill=dk)
    elif kind == "shirt":
        d.polygon([(46 * k, 0), (64 * k, 16 * k), (82 * k, 0)], fill=dk)
        d.line([(64 * k, 16 * k), (64 * k, S)], fill=dk, width=int(2 * k))
        for y in (40, 70, 100):
            d.ellipse([61 * k, y * k, 67 * k, (y + 6) * k], fill=(250, 250, 250, 255))
    elif kind == "coat":
        # long overcoat: lapels, a dark scarf line, two button rows and pockets
        lap = tuple(int(c * 0.86) for c in base) + (255,)
        d.polygon([(30 * k, 0), (64 * k, 58 * k), (52 * k, 0)], fill=lap)
        d.polygon([(98 * k, 0), (64 * k, 58 * k), (76 * k, 0)], fill=lap)
        d.polygon([(52 * k, 0), (76 * k, 0), (64 * k, 40 * k)], fill=(232, 226, 214, 255))
        for y in (66, 86, 106):
            for x in (54, 74):
                d.ellipse([(x - 3) * k, y * k, (x + 3) * k, (y + 6) * k], fill=(70, 54, 40, 255))
        for x in (14, 90):
            d.line([(x * k, 92 * k), ((x + 24) * k, 92 * k)], fill=dk, width=int(3 * k))
    elif kind == "raincoat":
        d.line([(64 * k, 0), (64 * k, S)], fill=dk, width=int(3 * k))
        for y in (30, 58, 86, 112):
            d.ellipse([58 * k, y * k, 70 * k, (y + 10) * k], fill=(250, 250, 246, 255))
        for x in (10, 86):
            d.rectangle([x * k, 72 * k, (x + 30) * k, 80 * k], fill=dk)
        d.polygon([(40 * k, 0), (64 * k, 18 * k), (88 * k, 0)], fill=dk)
    elif kind == "leather":
        hi = tuple(min(255, int(c * 1.9 + 20)) for c in base) + (255,)
        d.line([(66 * k, 0), (60 * k, S)], fill=(150, 150, 154, 255), width=int(3 * k))
        d.polygon([(30 * k, 0), (60 * k, 40 * k), (50 * k, 0)], fill=hi)
        d.polygon([(98 * k, 0), (70 * k, 40 * k), (80 * k, 0)], fill=hi)
        d.polygon([(50 * k, 0), (80 * k, 0), (66 * k, 22 * k)], fill=(120, 120, 124, 255))
        d.line([(18 * k, 70 * k), (40 * k, 58 * k)], fill=(150, 150, 154, 255), width=int(2 * k))
        d.line([(110 * k, 70 * k), (88 * k, 58 * k)], fill=(150, 150, 154, 255), width=int(2 * k))
        d.rectangle([0, 118 * k, S, S], fill=hi)
    elif kind == "vest":
        # cream shirt with a brown knitted vest and a canvas apron
        d.polygon([(30 * k, 0), (98 * k, 0), (64 * k, 40 * k)], fill=(232, 222, 200, 255))
        d.rectangle([24 * k, 48 * k, 104 * k, S], fill=(206, 196, 170, 255))
        d.line([(24 * k, 48 * k), (10 * k, 0)], fill=(180, 170, 146, 255), width=int(3 * k))
        d.line([(104 * k, 48 * k), (118 * k, 0)], fill=(180, 170, 146, 255), width=int(3 * k))
        d.rectangle([44 * k, 78 * k, 84 * k, 100 * k], outline=(170, 160, 136, 255), width=int(3 * k))
    elif kind == "stripes":
        for y in range(0, 128, 16):
            d.rectangle([0, y * k, S, (y + 7) * k], fill=(236, 232, 214, 255))
        d.ellipse([46 * k, -12 * k, 82 * k, 14 * k], fill=CAST[who]["skin"] + (255,))
    elif kind == "tunic":
        # coarse wool tunic, rope belt, leather smith's apron with a scorch mark
        for y in range(0, 128, 5):
            d.line([0, y * k, S, y * k], fill=tuple(int(c * 0.92) for c in base) + (255,), width=int(1 * k))
        d.polygon([(46 * k, 0), (64 * k, 22 * k), (82 * k, 0)], fill=CAST[who]["skin"] + (255,))
        d.line([(50 * k, 6 * k), (78 * k, 6 * k)], fill=dk, width=int(2 * k))
        d.rectangle([26 * k, 34 * k, 102 * k, S], fill=(78, 54, 36, 255))
        d.line([(26 * k, 34 * k), (14 * k, 0)], fill=(60, 42, 28, 255), width=int(3 * k))
        d.line([(102 * k, 34 * k), (114 * k, 0)], fill=(60, 42, 28, 255), width=int(3 * k))
        d.ellipse([70 * k, 88 * k, 90 * k, 102 * k], fill=(50, 36, 26, 255))
        d.rectangle([0, 104 * k, 26 * k, 110 * k], fill=(150, 126, 86, 255))
        d.rectangle([102 * k, 104 * k, S, 110 * k], fill=(150, 126, 86, 255))
    elif kind == "linen":
        for y in range(0, 128, 5):
            d.line([0, y * k, S, y * k], fill=tuple(int(c * 0.94) for c in base) + (255,), width=int(1 * k))
        d.polygon([(48 * k, 0), (64 * k, 20 * k), (80 * k, 0)], fill=CAST[who]["skin"] + (255,))
        d.rectangle([0, 96 * k, S, 103 * k], fill=(120, 90, 60, 255))
    elif kind == "spacesuit":
        g = (150, 156, 164, 255)
        d.rectangle([34 * k, 30 * k, 94 * k, 80 * k], fill=(196, 200, 206, 255))
        d.rounded_rectangle([42 * k, 38 * k, 86 * k, 62 * k], int(4 * k), fill=(70, 76, 88, 255))
        for i, c in enumerate(((220, 60, 50), (240, 200, 60), (60, 200, 120))):
            d.ellipse([(48 + i * 12) * k, 66 * k, (56 + i * 12) * k, 74 * k], fill=c + (255,))
        d.rectangle([0, 0, S, 12 * k], fill=g)
        d.rectangle([98 * k, 20 * k, 118 * k, 34 * k], fill=(40, 70, 150, 255))
        d.rectangle([0, 112 * k, S, S], fill=g)
        d.line([(64 * k, 80 * k), (64 * k, 112 * k)], fill=g, width=int(3 * k))
    elif kind == "cardigan":
        d.polygon([(44 * k, 0), (64 * k, 40 * k), (84 * k, 0)], fill=(240, 236, 226, 255))
        d.line([(64 * k, 40 * k), (64 * k, S)], fill=dk, width=int(3 * k))
        for y in (52, 74, 96):
            d.ellipse([67 * k, y * k, 74 * k, (y + 7) * k], fill=(240, 230, 200, 255))
        for x in (16, 84):
            d.rectangle([x * k, 84 * k, (x + 26) * k, 104 * k], outline=dk, width=int(2 * k))
        d.rectangle([0, 120 * k, S, S], fill=dk)
    elif kind == "robe":
        d.polygon([(40 * k, 0), (64 * k, 30 * k), (88 * k, 0)], fill=tuple(int(c * 0.88) for c in base) + (255,))
        d.line([(40 * k, 0), (64 * k, 30 * k), (88 * k, 0)], fill=dk, width=int(2 * k))
        d.rectangle([0, 92 * k, S, 98 * k], fill=dk)
    elif kind == "minimal":
        # plain, seamless off-white: a mandarin collar and one hidden seam
        d.rectangle([44 * k, 0, 84 * k, 8 * k], fill=tuple(int(c * 0.93) for c in base) + (255,))
        d.line([(64 * k, 8 * k), (64 * k, 60 * k)], fill=tuple(int(c * 0.9) for c in base) + (255,), width=int(1 * k))
    elif kind == "jumpsuit":
        # worn station jumpsuit: a collar, a long zip, a chest patch and a darker belt line
        d.rectangle([42 * k, 0, 86 * k, 9 * k], fill=tuple(int(c * 0.82) for c in base) + (255,))
        d.line([(64 * k, 0), (64 * k, S)], fill=dk, width=int(2 * k))
        d.rectangle([76 * k, 22 * k, 100 * k, 38 * k], fill=(196, 120, 60, 255))
        d.ellipse([82 * k, 25 * k, 94 * k, 35 * k], fill=(236, 226, 200, 255))
        d.rectangle([0, 98 * k, S, 108 * k], fill=tuple(int(c * 0.7) for c in base) + (255,))
        for x in (22, 104):
            d.rectangle([(x - 10) * k, 60 * k, (x + 10) * k, 80 * k], outline=dk, width=int(2 * k))
    elif kind == "labcoat":
        d.polygon([(40 * k, 0), (64 * k, 46 * k), (88 * k, 0)], fill=(70, 110, 140, 255))
        d.line([(40 * k, 0), (64 * k, 46 * k), (64 * k, S)], fill=dk, width=int(2 * k))
        d.line([(88 * k, 0), (64 * k, 46 * k)], fill=dk, width=int(2 * k))
        d.rectangle([80 * k, 58 * k, 104 * k, 76 * k], outline=dk, width=int(2 * k))
        d.line([(86 * k, 52 * k), (86 * k, 66 * k)], fill=(40, 70, 150, 255), width=int(2 * k))
        d.rectangle([20 * k, 56 * k, 40 * k, 66 * k], fill=(220, 220, 226, 255))
    elif kind == "apron":
        # light work shirt, a green canvas gardening apron with straps and a front pocket
        ap = sp.get("apron", (62, 110, 66))
        apd = tuple(int(c * 0.8) for c in ap) + (255,)
        d.polygon([(48 * k, 0), (64 * k, 18 * k), (80 * k, 0)], fill=CAST[who]["skin"] + (255,))
        d.rectangle([30 * k, 30 * k, 98 * k, S], fill=ap + (255,))
        d.line([(30 * k, 30 * k), (18 * k, 0)], fill=apd, width=int(4 * k))
        d.line([(98 * k, 30 * k), (110 * k, 0)], fill=apd, width=int(4 * k))
        d.rectangle([42 * k, 72 * k, 86 * k, 100 * k], outline=apd, width=int(3 * k))
        d.line([(64 * k, 72 * k), (64 * k, 100 * k)], fill=apd, width=int(2 * k))
    elif kind == "sleek":
        # a fitted black jacket: high collar, a thin silver zip, a small press badge
        d.rectangle([40 * k, 0, 88 * k, 10 * k], fill=tuple(min(255, int(c * 1.5) + 10) for c in base) + (255,))
        d.line([(64 * k, 10 * k), (64 * k, S)], fill=(190, 194, 200, 255), width=int(2 * k))
        d.rounded_rectangle([80 * k, 28 * k, 104 * k, 40 * k], int(2 * k), fill=(236, 236, 240, 255))
        d.rectangle([84 * k, 32 * k, 100 * k, 36 * k], fill=(200, 40, 44, 255))
        d.rectangle([0, 116 * k, S, S], fill=tuple(int(c * 0.7) for c in base) + (255,))
    elif kind == "pajamas":
        # soft pyjama top: white stars and round buttons
        for (x, y) in ((24, 30), (90, 22), (40, 80), (100, 90), (20, 104), (70, 60)):
            d.regular_polygon((x * k, y * k, 5 * k), 5, fill=(250, 250, 240, 255))
        for y in (40, 64, 88):
            d.ellipse([61 * k, y * k, 67 * k, (y + 6) * k], fill=(250, 250, 240, 255))
        d.ellipse([46 * k, -12 * k, 82 * k, 14 * k], fill=CAST[who]["skin"] + (255,))
    elif kind == "shawl":
        # a knitted shawl over the shoulders, fringed, crossed at the chest
        sh = tuple(int(c * 0.7) for c in base) + (255,)
        d.polygon([(0, 0), (S, 0), (S, 40 * k), (64 * k, 76 * k), (0, 40 * k)], fill=sh)
        for x in range(4, 128, 8):
            d.line([(x * k, 40 * k + abs(64 - x) * 0.56 * k), (x * k, 48 * k + abs(64 - x) * 0.56 * k)], fill=sh, width=int(2 * k))
        d.ellipse([48 * k, -10 * k, 80 * k, 12 * k], fill=CAST[who]["skin"] + (255,))
    elif kind == "painter":
        # a rolled-sleeve denim shirt with paint splashes
        d.polygon([(46 * k, 0), (64 * k, 16 * k), (82 * k, 0)], fill=CAST[who]["skin"] + (255,))
        d.line([(64 * k, 16 * k), (64 * k, S)], fill=dk, width=int(2 * k))
        for (x, y, c) in ((24, 40, (240, 200, 60)), (92, 70, (220, 70, 70)), (40, 96, (90, 170, 110)),
                          (100, 30, (240, 240, 240)), (76, 108, (240, 140, 60))):
            d.ellipse([(x - 5) * k, (y - 4) * k, (x + 6) * k, (y + 5) * k], fill=c + (255,))
    elif kind == "blouse":
        d.ellipse([44 * k, -16 * k, 84 * k, 18 * k], fill=CAST[who]["skin"] + (255,))
    elif kind == "armor":
        # a Warden's chest plate: dark seams, one round emblem (an ear-shaped ring)
        seam = (52, 58, 68, 255)
        d.polygon([(30 * k, 0), (98 * k, 0), (84 * k, 22 * k), (44 * k, 22 * k)], fill=seam)
        d.line([(0, 62 * k), (40 * k, 74 * k), (88 * k, 74 * k), (S, 62 * k)], fill=seam, width=int(4 * k))
        d.line([(64 * k, 74 * k), (64 * k, S)], fill=seam, width=int(4 * k))
        d.rectangle([0, 112 * k, S, S], fill=seam)
        d.ellipse([52 * k, 36 * k, 76 * k, 60 * k], outline=(110, 190, 255, 255), width=int(4 * k))
        d.ellipse([61 * k, 45 * k, 67 * k, 51 * k], fill=(110, 190, 255, 255))
    return _save(im, name)


# --------------------------------------------------------------- materials
_MATS = {}


def mat_plastic(col, rough=0.38, name=None, coat=0.25):
    key = ("p", col, rough, coat)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(name or f"plastic_{col}")
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(col)
    b.inputs["Roughness"].default_value = rough
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.2
    _MATS[key] = m
    return m


def mat_fabric(col):
    return mat_plastic(col, rough=0.72, coat=0.0)


def mat_decal(path):
    key = ("d", path)
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(os.path.basename(path))
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.4
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    _MATS[key] = m
    return m


# ------------------------------------------------------------------- meshes
def _bevel(obj, w=0.06, seg=3):
    mod = obj.modifiers.new("bev", "BEVEL")
    mod.width = w
    mod.segments = seg
    mod.limit_method = "NONE"
    obj.modifiers.new("ws", "WEIGHTED_NORMAL")
    return obj


def block(name, size, loc, mat, parent=None, bevel=0.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        _bevel(o, min(bevel, min(size) * 0.3))
    o.data.materials.append(mat)
    for poly in o.data.polygons:
        poly.use_smooth = True
    if parent is not None:
        o.parent = parent
    return o


def decal(name, w, h, loc, path, parent, rot=(math.pi / 2, 0, 0)):
    """Flat textured plane (faces -Y by default) used for faces and clothes prints."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat_decal(path))
    o.parent = parent
    return o


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent is not None:
        o.parent = parent
    return o


def build(who, loc=(0, 0, 0), yaw=0.0, expr=None):
    """Create a figure. Returns a dict of its pivots (root, hip, torso, head, arm_l, arm_r, leg_l, leg_r)
    so a shot can pose and keyframe it."""
    sp = CAST[who]
    sc = sp.get("scale", 1.0)
    hs = sp.get("head_scale", 1.0)
    bw = sp.get("broad", 1.0)
    e = dict(mouth="neutral", brows="neutral", eyes="open")
    e.update(expr or {})
    root = empty(f"{who}_root", loc)
    root.rotation_euler = (0, 0, yaw)
    hip = empty(f"{who}_hip", (0, 0, 2.0 * sc), root)
    torso = empty(f"{who}_torso", (0, 0, 0), hip)
    block(f"{who}_body", (2.0 * sc * bw, 1.0 * sc * bw, 2.0 * sc), (0, 0, 1.0 * sc), mat_fabric(sp["top"]), torso, 0.08 * sc)
    decal(f"{who}_print", 1.92 * sc * bw, 1.92 * sc, (0, -0.505 * sc * bw, 1.0 * sc), top_png(who), torso)
    # legs
    legs = {}
    for side, key in ((1, "leg_l"), (-1, "leg_r")):
        piv = empty(f"{who}_{key}", (side * 0.5 * sc, 0, 0), hip)
        top = sp["top"] if sp.get("skirt") else sp["legs"]
        block(f"{who}_{key}_a", (0.98 * sc, 0.98 * sc, 1.62 * sc), (0, 0, -0.81 * sc), mat_fabric(top), piv, 0.06 * sc)
        block(f"{who}_{key}_b", (1.0 * sc, 1.06 * sc, 0.38 * sc), (0, -0.03 * sc, -1.81 * sc), mat_plastic(sp["shoes"]), piv, 0.06 * sc)
        legs[key] = piv
    if sp.get("skirt"):
        block(f"{who}_skirt", (2.14 * sc, 1.14 * sc, 0.95 * sc), (0, 0, -0.42 * sc), mat_fabric(sp["top"]), hip, 0.08 * sc)
    # arms
    arms = {}
    for side, key in ((1, "arm_l"), (-1, "arm_r")):
        piv = empty(f"{who}_{key}", (side * (1.0 * bw + 0.5) * sc, 0, 2.0 * sc), torso)
        block(f"{who}_{key}_a", (0.98 * sc, 0.98 * sc, 1.45 * sc), (0, 0, -0.72 * sc), mat_fabric(sp["top"]), piv, 0.06 * sc)
        block(f"{who}_{key}_b", (0.96 * sc, 0.96 * sc, 0.55 * sc), (0, 0, -1.72 * sc), mat_plastic(sp["skin"]), piv, 0.08 * sc)
        arms[key] = piv
    # head
    H = 1.32 * sc * hs
    head = empty(f"{who}_head", (0, 0, 2.0 * sc + 0.02), torso)
    block(f"{who}_skull", (H, H, H), (0, 0, H / 2), mat_plastic(sp["skin"]), head, 0.12 * H)
    face = decal(f"{who}_face", H * 0.94, H * 0.94, (0, -H / 2 - 0.004, H / 2), face_png(who, **e), head)
    hm = mat_plastic(sp["hair"], rough=0.55, coat=0.1)
    st = sp["hair_style"]

    def hb(n, c, s, m=hm):
        block(f"{who}_hair_{n}", tuple(v * H for v in s), (c[0] * H, c[1] * H, H / 2 + c[2] * H), m, head, 0.04 * H)

    if st == "short":
        hb("top", (0, 0.02, 0.56), (1.08, 1.1, 0.16)); hb("back", (0, 0.53, 0.12), (1.08, 0.1, 0.9))
        hb("l", (0.53, 0.1, 0.26), (0.08, 0.9, 0.5)); hb("r", (-0.53, 0.1, 0.26), (0.08, 0.9, 0.5))
        hb("fringe", (0, -0.52, 0.45), (1.08, 0.08, 0.14))
    elif st == "slick":
        hb("top", (0, 0.04, 0.56), (1.08, 1.1, 0.2)); hb("back", (0, 0.53, 0.14), (1.08, 0.1, 0.86))
        hb("l", (0.53, 0.12, 0.3), (0.08, 0.86, 0.42)); hb("r", (-0.53, 0.12, 0.3), (0.08, 0.86, 0.42))
    elif st == "long":
        hb("top", (0, 0.02, 0.56), (1.1, 1.12, 0.16)); hb("back", (0, 0.56, -0.2), (1.12, 0.16, 1.6))
        hb("l", (0.56, 0.05, -0.15), (0.12, 1.0, 1.5)); hb("r", (-0.56, 0.05, -0.15), (0.12, 1.0, 1.5))
        hb("fringe", (0.2, -0.53, 0.44), (0.66, 0.08, 0.16))
    elif st == "curly":
        for i, (x, y) in enumerate([(-0.33, 0.3), (0.33, 0.3), (0, -0.12), (-0.33, -0.3), (0.33, -0.3), (0, 0.35)]):
            hb(f"c{i}", (x, y, 0.6 + 0.05 * (i % 2)), (0.52, 0.52, 0.32))
        hb("back", (0, 0.54, 0.15), (1.12, 0.12, 0.9))
        hb("l", (0.54, 0, 0.3), (0.12, 0.9, 0.5)); hb("r", (-0.54, 0, 0.3), (0.12, 0.9, 0.5))
    elif st == "receding":
        # thinning on top: hair only at the back and sides, a thin patch toward the crown
        hb("crown", (0, 0.26, 0.55), (1.06, 0.56, 0.1)); hb("back", (0, 0.53, 0.1), (1.08, 0.1, 0.86))
        hb("l", (0.53, 0.16, 0.18), (0.08, 0.76, 0.56)); hb("r", (-0.53, 0.16, 0.18), (0.08, 0.76, 0.56))
    elif st == "buzz":
        hb("top", (0, 0.02, 0.535), (1.04, 1.06, 0.08)); hb("back", (0, 0.515, 0.18), (1.04, 0.05, 0.72))
        hb("l", (0.515, 0.08, 0.3), (0.04, 0.86, 0.44)); hb("r", (-0.515, 0.08, 0.3), (0.04, 0.86, 0.44))
    elif st == "braids":
        hb("top", (0, 0.02, 0.56), (1.1, 1.12, 0.16)); hb("back", (0, 0.55, 0.12), (1.1, 0.12, 0.9))
        hb("l", (0.55, 0.12, 0.25), (0.1, 0.86, 0.55)); hb("r", (-0.55, 0.12, 0.25), (0.1, 0.86, 0.55))
        hb("fringe", (0, -0.53, 0.46), (1.08, 0.08, 0.12))
        tm = mat_plastic(sp.get("ties", (200, 50, 60)), rough=0.5, coat=0.1)
        for sx in (1, -1):
            for j in range(4):
                hb(f"braid{sx}_{j}", (sx * 0.64, 0.06, -0.1 - j * 0.22), (0.2, 0.22, 0.22))
            hb(f"tie{sx}", (sx * 0.64, 0.06, -0.98), (0.17, 0.18, 0.08), tm)
            hb(f"tip{sx}", (sx * 0.64, 0.06, -1.1), (0.18, 0.2, 0.14))
    elif st == "shaggy":
        # thick, unkempt hair down to the neck, a ragged fringe
        hb("top", (0, 0.02, 0.57), (1.12, 1.14, 0.2)); hb("back", (0, 0.56, -0.02), (1.14, 0.16, 1.2))
        hb("l", (0.56, 0.12, 0.08), (0.14, 0.86, 0.95)); hb("r", (-0.56, 0.12, 0.08), (0.14, 0.86, 0.95))
        hb("fr1", (-0.3, -0.54, 0.45), (0.5, 0.1, 0.18)); hb("fr2", (0.28, -0.54, 0.47), (0.46, 0.1, 0.14))
    elif st == "bob":
        hb("top", (0, 0.02, 0.56), (1.1, 1.12, 0.16)); hb("back", (0, 0.55, 0.0), (1.12, 0.14, 1.12))
        hb("l", (0.56, 0.02, 0.02), (0.12, 1.04, 1.08)); hb("r", (-0.56, 0.02, 0.02), (0.12, 1.04, 1.08))
        hb("fringe", (0, -0.53, 0.43), (1.08, 0.08, 0.2))
    elif st == "bun":
        # pulled back flat, a round bun on the back of the crown
        hb("top", (0, 0.04, 0.55), (1.08, 1.1, 0.14)); hb("back", (0, 0.53, 0.2), (1.08, 0.1, 0.76))
        hb("l", (0.53, 0.14, 0.3), (0.08, 0.84, 0.44)); hb("r", (-0.53, 0.14, 0.3), (0.08, 0.84, 0.44))
        hb("bun", (0, 0.5, 0.62), (0.52, 0.46, 0.46))
    elif st == "flatcap":
        cm = mat_plastic(sp["cap"], rough=0.8, coat=0.0)
        hb("cap", (0, 0.06, 0.6), (1.12, 1.06, 0.2), cm); hb("brim", (0, -0.62, 0.55), (1.08, 0.36, 0.08), cm)
        hb("back", (0, 0.54, 0.16), (1.08, 0.1, 0.56)); hb("l", (0.53, 0.18, 0.28), (0.08, 0.6, 0.4))
        hb("r", (-0.53, 0.18, 0.28), (0.08, 0.6, 0.4))
    elif st == "strawhat":
        hm2 = mat_fabric(sp.get("hat", (218, 190, 124)))
        bm = mat_plastic(sp.get("band", (96, 64, 40)), rough=0.6, coat=0.0)
        hb("back", (0, 0.53, 0.12), (1.08, 0.1, 0.7)); hb("l", (0.53, 0.14, 0.24), (0.08, 0.7, 0.4))
        hb("r", (-0.53, 0.14, 0.24), (0.08, 0.7, 0.4))
        hb("crown", (0, 0.02, 0.74), (1.02, 1.02, 0.4), hm2); hb("band", (0, 0.02, 0.6), (1.04, 1.04, 0.1), bm)
        hb("brim", (0, 0.02, 0.56), (1.86, 1.86, 0.06), hm2)
    elif st == "cap":
        cm = mat_plastic(sp["cap"], rough=0.6, coat=0.0)
        hb("cap", (0, 0.02, 0.6), (1.1, 1.12, 0.26), cm); hb("brim", (0, -0.7, 0.5), (1.0, 0.44, 0.07), cm)
        hb("back", (0, 0.54, 0.18), (1.08, 0.1, 0.5)); hb("l", (0.53, -0.2, 0.3), (0.08, 0.4, 0.35))
        hb("r", (-0.53, -0.2, 0.3), (0.08, 0.4, 0.35))
    return dict(root=root, hip=hip, torso=torso, head=head, face=face, scale=sc, H=H, **arms, **legs)


def set_face(rig, who, **expr):
    """Swap the face texture (for expression changes between shots)."""
    rig["face"].data.materials[0] = mat_decal(face_png(who, **expr))


def build_dog(name="DOG", loc=(0, 0, 0), yaw=0.0, old=True, sc=1.0):
    """A blocky golden retriever. Faces -Y like the people. Returns its pivots:
    root, body, head, jaw, tail, leg_fl, leg_fr, leg_bl, leg_br (legs swing on x)."""
    fur = mat_plastic(DOG["fur"], rough=0.7, coat=0.05)
    light = mat_plastic(DOG["belly"], rough=0.7, coat=0.05)
    grey = mat_plastic(DOG["grey"], rough=0.75, coat=0.05) if old else light
    dark = mat_plastic(DOG["nose"], rough=0.3)
    root = empty(f"{name}_root", loc)
    root.rotation_euler = (0, 0, yaw)
    body = empty(f"{name}_body", (0, 0, 1.75 * sc), root)
    block(f"{name}_trunk", (1.3 * sc, 3.2 * sc, 1.25 * sc), (0, 0, 0), fur, body, 0.2 * sc)
    block(f"{name}_chest", (1.18 * sc, 0.5 * sc, 1.0 * sc), (0, -1.45 * sc, -0.28 * sc), light, body, 0.16 * sc)
    block(f"{name}_feather", (1.0 * sc, 2.4 * sc, 0.3 * sc), (0, 0.1 * sc, -0.66 * sc), light, body, 0.1 * sc)
    block(f"{name}_collar", (1.24 * sc, 0.26 * sc, 0.98 * sc), (0, -1.62 * sc, 0.32 * sc),
          mat_plastic(DOG["collar"], rough=0.5), body, 0.06 * sc)
    head = empty(f"{name}_head", (0, -1.7 * sc, 0.62 * sc), body)
    block(f"{name}_skull", (1.08 * sc, 1.05 * sc, 0.98 * sc), (0, -0.3 * sc, 0.42 * sc), fur, head, 0.18 * sc)
    block(f"{name}_snout", (0.62 * sc, 0.78 * sc, 0.46 * sc), (0, -1.12 * sc, 0.22 * sc), grey, head, 0.12 * sc)
    block(f"{name}_brow", (0.9 * sc, 0.2 * sc, 0.2 * sc), (0, -0.82 * sc, 0.74 * sc), grey if old else fur, head, 0.06 * sc)
    block(f"{name}_nose", (0.3 * sc, 0.12 * sc, 0.2 * sc), (0, -1.52 * sc, 0.38 * sc), dark, head, 0.06 * sc)
    for sx in (1, -1):
        block(f"{name}_eye{sx}", (0.16 * sc, 0.06 * sc, 0.16 * sc), (sx * 0.26 * sc, -0.83 * sc, 0.56 * sc), dark, head, 0.05 * sc)
        ear = empty(f"{name}_earp{sx}", (sx * 0.56 * sc, -0.2 * sc, 0.78 * sc), head)
        block(f"{name}_ear{sx}", (0.2 * sc, 0.6 * sc, 0.9 * sc), (sx * 0.04 * sc, 0, -0.42 * sc), fur, ear, 0.08 * sc)
    jaw = empty(f"{name}_jawp", (0, -0.85 * sc, 0.05 * sc), head)
    block(f"{name}_jaw", (0.56 * sc, 0.7 * sc, 0.16 * sc), (0, -0.32 * sc, -0.04 * sc), grey, jaw, 0.05 * sc)
    block(f"{name}_tongue", (0.26 * sc, 0.3 * sc, 0.06 * sc), (0, -0.5 * sc, 0.06 * sc),
          mat_plastic((214, 96, 104), rough=0.4), jaw, 0.03 * sc)
    tail = empty(f"{name}_tailp", (0, 1.55 * sc, 0.35 * sc), body)
    block(f"{name}_tail", (0.3 * sc, 0.34 * sc, 1.5 * sc), (0, 0.12 * sc, 0.6 * sc), fur, tail, 0.12 * sc)
    block(f"{name}_tailtip", (0.42 * sc, 0.4 * sc, 0.6 * sc), (0, 0.22 * sc, 1.25 * sc), light, tail, 0.14 * sc)
    tail.rotation_euler = (-0.7, 0, 0)
    legs = {}
    for key, x, y in (("leg_fl", 0.38, -1.15), ("leg_fr", -0.38, -1.15), ("leg_bl", 0.38, 1.15), ("leg_br", -0.38, 1.15)):
        piv = empty(f"{name}_{key}", (x * sc, y * sc, -0.3 * sc), body)
        block(f"{name}_{key}_a", (0.42 * sc, 0.46 * sc, 1.25 * sc), (0, 0, -0.6 * sc), fur, piv, 0.1 * sc)
        block(f"{name}_{key}_p", (0.46 * sc, 0.56 * sc, 0.22 * sc), (0, -0.06 * sc, -1.25 * sc), light, piv, 0.08 * sc)
        legs[key] = piv
    return dict(root=root, body=body, head=head, jaw=jaw, tail=tail, scale=sc, **legs)


def dog_trot(d, t, speed=1.0, amp=0.45):
    """Pose a dog's legs, body bob and tail for a trot/run at phase t (seconds)."""
    w = 2 * math.pi * 2.2 * speed
    a = amp * math.sin(w * t)
    d["leg_fl"].rotation_euler.x = a; d["leg_br"].rotation_euler.x = a
    d["leg_fr"].rotation_euler.x = -a; d["leg_bl"].rotation_euler.x = -a
    d["body"].location.z = 1.75 * d["scale"] + 0.08 * abs(math.sin(w * t))
    d["tail"].rotation_euler = (-0.7, 0.5 * math.sin(w * t * 1.6), 0)
