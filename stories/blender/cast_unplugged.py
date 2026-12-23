"""The cast of "Unplugged", the four-part long story that continues episode 8.

NOAH and MARA are the young man and the painter of episode 8, unchanged. Everyone else gets a fixed look here.
`make(who)` builds the figure plus what belongs to it (earpiece, Warden helmet, hood).
"""
import cast
import world as W
from cast import CAST, block, mat_fabric, mat_plastic
from shots_ep8 import earpiece

CAST.update({
    "NOAH": dict(CAST["YOUNG_MAN"], label="Noah"),
    "MARA": dict(CAST["PAINTER"], label="Mara"),
    "ELIAS": dict(label="Elias", skin=(226, 184, 150), top=(112, 52, 52), top_kind="cardigan", legs=(70, 64, 58),
                  shoes=(56, 40, 32), hair=(218, 216, 210), hair_style="slick", glasses=True, brow_col=(206, 204, 198)),
    "DAX": dict(label="Dax", skin=(166, 116, 84), top=(44, 40, 40), top_kind="leather", legs=(74, 80, 66),
                shoes=(40, 34, 30), hair=(26, 22, 20), hair_style="buzz", broad=1.2),
    "JUNO": dict(label="Juno", skin=(242, 206, 176), top=(134, 82, 190), top_kind="hoodie", legs=(44, 46, 58),
                 shoes=(240, 200, 60), hair=(30, 34, 52), hair_style="braids", ties=(60, 210, 190), lashes=True,
                 scale=0.88, head_scale=1.08),
    "LEO": dict(label="Leo", skin=(198, 148, 110), top=(222, 122, 58), top_kind="jacket", legs=(52, 60, 84),
                shoes=(236, 236, 236), hair=(34, 28, 24), hair_style="curly"),
    "KANE": dict(label="Victor Kane", skin=(234, 198, 172), top=(22, 23, 28), top_kind="suit", legs=(22, 23, 28),
                 shoes=(14, 14, 16), hair=(232, 232, 236), hair_style="slick", tie=(96, 176, 246),
                 brow_col=(150, 150, 156)),
    "HALE": dict(label="President Hale", skin=(230, 184, 148), top=(28, 44, 96), top_kind="suit", legs=(28, 44, 96),
                 shoes=(16, 16, 18), hair=(116, 82, 54), hair_style="slick", tie=(186, 34, 42)),
    "WARDEN": dict(label="Warden", skin=(60, 66, 76), top=(232, 236, 242), top_kind="armor", legs=(214, 220, 228),
                   shoes=(60, 66, 76), hair=(232, 236, 242), hair_style="none", broad=1.1),
    "BAKER": dict(label="The baker", skin=(224, 176, 138), top=(236, 226, 206), top_kind="apron", apron=(250, 250, 246),
                  legs=(96, 84, 74), shoes=(60, 46, 36), hair=(150, 92, 48), hair_style="flatcap", cap=(248, 248, 244)),
    "VIOLIN": dict(label="The musician", skin=(238, 198, 168), top=(40, 94, 88), top_kind="blouse", legs=(44, 44, 52),
                   shoes=(30, 28, 30), hair=(206, 150, 82), hair_style="long", lashes=True),
    "TEACHER": dict(label="The teacher", skin=(206, 158, 122), top=(86, 110, 140), top_kind="cardigan",
                    legs=(56, 58, 66), shoes=(40, 34, 32), hair=(48, 36, 30), hair_style="bun", lashes=True),
    "KID_C": dict(CAST["KID_B"], label="A boy", top=(70, 160, 150)),
    "KID_D": dict(CAST["GIRL"], label="A girl", top=(240, 120, 140), top_kind="dress", skirt=True, ties=(250, 220, 90)),
    "GRAN": dict(CAST["OLD_MUM"], label="An old lady", top=(196, 130, 160)),
    "OLDMAN": dict(CAST["VENDOR"], label="An old man", mustache=None, top=(96, 118, 150), top_kind="vest"),
    "ANNA": dict(CAST["YOUNG_1"], label="Anna", top=(246, 178, 190), top_kind="blouse"),
    "BEN": dict(CAST["YOUNG_2"], label="Ben", top=(120, 170, 200), top_kind="shirt"),
})
CAST["BROTHER"] = dict(CAST["DAX"], label="Dax's brother", top=(226, 178, 84), top_kind="shirt", legs=(70, 78, 98), broad=1.0, hair_style="curly")
CAST["NOAH_HOOD"] = dict(CAST["NOAH"], label="Noah")
CAST["LEO_HOOD"] = dict(CAST["LEO"], label="Leo", top=CAST["NOAH"]["top"], top_kind="hoodie", legs=CAST["NOAH"]["legs"])
CAST["NOAH_WARDEN"] = dict(CAST["NOAH"], label="Noah", top=CAST["WARDEN"]["top"], top_kind="armor",
                           legs=CAST["WARDEN"]["legs"], shoes=CAST["WARDEN"]["shoes"], broad=1.1)
CAST["DAX_WARDEN"] = dict(CAST["DAX"], label="Dax", top=CAST["WARDEN"]["top"], top_kind="armor",
                          legs=CAST["WARDEN"]["legs"], shoes=CAST["WARDEN"]["shoes"])

EARS = {"KANE", "HALE", "BAKER", "VIOLIN", "TEACHER", "KID_A", "KID_C", "KID_D", "GRAN", "OLDMAN", "ANNA", "BEN", "LEO",
        "PASSER_1", "PASSER_2", "PASSER_3", "COWORKER_1", "COWORKER_2", "NOAH", "CITIZEN_A", "CITIZEN_B", "FAM_DAD",
        "FAM_MUM", "FAM_TEEN", "MOTHER"}
VISOR = {"blue": (90, 180, 255), "red": (255, 46, 40), "off": (8, 10, 14)}


def emit_of(obj):
    return obj.material_slots[0].material.node_tree.nodes["Principled BSDF"]


def set_emit(obj, col=None, strength=None):
    b = emit_of(obj)
    if col is not None:
        b.inputs["Emission Color"].default_value = cast.lin(col)
        b.inputs["Base Color"].default_value = cast.lin(col)
    if strength is not None:
        b.inputs["Emission Strength"].default_value = strength


def helmet(who, rig, visor="blue"):
    """A smooth white helmet with one glowing strip where the eyes should be. Returns (parts, visor object)."""
    H, h = rig["H"], rig["head"]
    white, dark = mat_plastic((236, 240, 246), rough=0.22), mat_plastic((26, 30, 38), rough=0.12)
    parts = [block(f"{who}_helm", (1.22 * H, 1.24 * H, 1.16 * H), (0, 0, 0.55 * H), white, h, 0.2 * H),
             block(f"{who}_plate", (1.0 * H, 0.12 * H, 0.62 * H), (0, -0.6 * H, 0.56 * H), dark, h, 0.05 * H)]
    m = W.mat_emit(VISOR[visor], 9.0).copy()
    v = W.box(f"{who}_visor", (0.86 * H, 0.06 * H, 0.13 * H), (0, -0.67 * H, 0.62 * H), m, 0.02 * H, parent=h)
    v.material_slots[0].material = m
    for sx in (-1, 1):
        parts.append(block(f"{who}_cup{sx}", (0.12 * H, 0.42 * H, 0.42 * H), (sx * 0.65 * H, 0.04 * H, 0.5 * H), dark, h, 0.05 * H))
    return parts + [v], v


def hood(who, rig):
    """The hoodie's hood pulled up: a shell around the head, open at the face, its edge in front of the hair."""
    H, h = rig["H"], rig["head"]
    m = mat_fabric(tuple(int(c * 0.92) for c in CAST[who]["top"]))
    out = []
    for n, s, l in (("top", (1.42, 1.5, 0.16), (0, -0.02, 1.2)), ("back", (1.42, 0.16, 1.3), (0, 0.72, 0.56)),
                    ("l", (0.16, 1.5, 1.3), (0.7, -0.02, 0.56)), ("r", (0.16, 1.5, 1.3), (-0.7, -0.02, 0.56)),
                    ("brim", (1.4, 0.2, 0.2), (0, -0.74, 1.1))):
        out.append(block(f"{who}_hood_{n}", tuple(v * H for v in s), tuple(v * H for v in l), m, h, 0.06 * H))
    if who == "LEO_HOOD":       # deep shadow inside the hood: nobody can tell who it is until it comes off
        out.append(block(f"{who}_hood_dark", (1.27 * H, 0.05 * H, 1.12 * H), (0, -0.66 * H, 0.52 * H), mat_fabric((7, 8, 12)), h, 0.02 * H))
    return out


def make(who, base=None, ear=None, visor="blue", helm=None, hooded=None):
    """Build a figure. `base` is the CAST look when several figures share one (WARDEN_1, WARDEN_2...)."""
    look = base or (who if who in CAST else who.rsplit("_", 1)[0])
    rig = cast.build(look)
    rig["look"] = look
    rig["ear"] = rig["visor"] = None
    rig["helm"], rig["hood"] = [], []
    if look == "WARDEN" or helm:
        rig["helm"], rig["visor"] = helmet(who, rig, visor)
        for o in rig["head"].children:          # thick hair does not fit under a helmet
            if "_hair_" in o.name:
                o.hide_render = True
    if look.endswith("_HOOD") or hooded:
        rig["hood"] = hood(look, rig)
    if (ear is None and look in EARS) or ear:
        n0 = set(rig["head"].children)
        rig["ear"] = earpiece(f"{who}_ear", rig)
        rig["ear_parts"] = [c for c in rig["head"].children if c not in n0]
    return rig
