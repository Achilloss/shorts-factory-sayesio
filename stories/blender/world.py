"""Realistic environments for the blocky cast: physical sky, sun, procedural PBR materials
(asphalt, concrete paving, brick, plaster, wood, grass, bark, leaves, glass) and set pieces
(buildings, street lamps, trees, benches, cars, furniture).

Scale: 1 unit ~ 0.33 m (a figure is ~5.3 units tall). Ground is z = 0, figures face -Y.
"""
import math
import random

import bpy

from cast import block, lin, mat_plastic

_M = {}


# ------------------------------------------------------------------ helpers
def _new_mat(name):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]


def _coord(nt, scale=1.0):
    tc = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Position"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def _noise(nt, vec, scale, detail=6.0, rough=0.6):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    nt.links.new(vec, n.inputs["Vector"])
    return n.outputs["Fac"]


def _ramp(nt, fac, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    el = r.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], lin(stops[0][1])
    el[1].position, el[1].color = stops[-1][0], lin(stops[-1][1])
    for pos, col in stops[1:-1]:
        e = el.new(pos)
        e.color = lin(col)
    nt.links.new(fac, r.inputs["Fac"])
    return r.outputs["Color"]


def _bump(nt, b, height, strength=0.3, dist=0.05):
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = dist
    nt.links.new(height, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])


def _mix(nt, fac, a, b_):
    m = nt.nodes.new("ShaderNodeMix")
    m.data_type = "RGBA"
    nt.links.new(fac, m.inputs["Factor"])
    nt.links.new(a, m.inputs[6])
    nt.links.new(b_, m.inputs[7])
    return m.outputs[2]


def _cached(key, fn):
    if key not in _M:
        _M[key] = fn()
    return _M[key]


# ---------------------------------------------------------------- materials
def mat_asphalt():
    def mk():
        m, nt, b = _new_mat("asphalt")
        v = _coord(nt, 1.0)
        fine = _noise(nt, v, 9.0, 8, 0.7)
        big = _noise(nt, v, 0.25, 3, 0.5)
        col = _ramp(nt, fine, [(0.3, (34, 34, 36)), (0.55, (52, 52, 54)), (0.75, (70, 69, 68))])
        patch = _ramp(nt, big, [(0.4, (255, 255, 255)), (0.7, (200, 200, 205))])
        mm = nt.nodes.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"
        mm.inputs["Factor"].default_value = 1.0
        nt.links.new(col, mm.inputs[6]); nt.links.new(patch, mm.inputs[7])
        nt.links.new(mm.outputs[2], b.inputs["Base Color"])
        rr = nt.nodes.new("ShaderNodeMapRange")
        nt.links.new(big, rr.inputs["Value"])
        rr.inputs["To Min"].default_value = 0.78
        rr.inputs["To Max"].default_value = 0.95
        nt.links.new(rr.outputs[0], b.inputs["Roughness"])
        _bump(nt, b, fine, 0.35, 0.02)
        return m
    return _cached("asphalt", mk)


def mat_paving(col=(168, 164, 156), tile=0.5):
    """Concrete sidewalk slabs with dark joints."""
    def mk():
        m, nt, b = _new_mat("paving")
        v = _coord(nt, 1.0)
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.inputs["Scale"].default_value = tile
        br.inputs["Mortar Size"].default_value = 0.012
        br.inputs["Brick Width"].default_value = 1.0
        br.inputs["Row Height"].default_value = 1.0
        br.offset = 0.0
        br.inputs["Color1"].default_value = lin(col)
        br.inputs["Color2"].default_value = lin(tuple(int(c * 0.9) for c in col))
        br.inputs["Mortar"].default_value = lin((70, 68, 66))
        nt.links.new(v, br.inputs["Vector"])
        dirt = _noise(nt, v, 1.4, 6, 0.65)
        d = _ramp(nt, dirt, [(0.35, (255, 255, 255)), (0.75, (190, 186, 178))])
        mm = nt.nodes.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"
        mm.inputs["Factor"].default_value = 1.0
        nt.links.new(br.outputs["Color"], mm.inputs[6]); nt.links.new(d, mm.inputs[7])
        nt.links.new(mm.outputs[2], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.82
        fine = _noise(nt, v, 14.0, 6, 0.7)
        h = nt.nodes.new("ShaderNodeMath"); h.operation = "ADD"
        nt.links.new(br.outputs["Fac"], h.inputs[0]); nt.links.new(fine, h.inputs[1])
        _bump(nt, b, h.outputs[0], 0.25, 0.03)
        return m
    return _cached(("paving", col, tile), mk)


def mat_brick(col=(150, 74, 56)):
    def mk():
        m, nt, b = _new_mat("brick")
        v = _coord(nt, 1.0)
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.inputs["Scale"].default_value = 1.2
        br.inputs["Mortar Size"].default_value = 0.018
        br.inputs["Brick Width"].default_value = 0.6
        br.inputs["Row Height"].default_value = 0.22
        br.inputs["Color1"].default_value = lin(col)
        br.inputs["Color2"].default_value = lin(tuple(int(c * 0.78) for c in col))
        br.inputs["Mortar"].default_value = lin((150, 144, 136))
        br.inputs["Bias"].default_value = 0.0
        # brick texture works in X/Z for walls: feed (x+y, z)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(v, sep.inputs[0])
        add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
        nt.links.new(sep.outputs[0], add.inputs[0]); nt.links.new(sep.outputs[1], add.inputs[1])
        cmb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(add.outputs[0], cmb.inputs[0]); nt.links.new(sep.outputs[2], cmb.inputs[1])
        nt.links.new(cmb.outputs[0], br.inputs["Vector"])
        grime = _noise(nt, v, 0.9, 5, 0.6)
        g = _ramp(nt, grime, [(0.35, (255, 255, 255)), (0.8, (170, 160, 150))])
        mm = nt.nodes.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"
        mm.inputs["Factor"].default_value = 1.0
        nt.links.new(br.outputs["Color"], mm.inputs[6]); nt.links.new(g, mm.inputs[7])
        nt.links.new(mm.outputs[2], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.88
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0; nt.links.new(br.outputs["Fac"], inv.inputs[1])
        _bump(nt, b, inv.outputs[0], 0.45, 0.06)
        return m
    return _cached(("brick", col), mk)


def mat_plaster(col):
    def mk():
        m, nt, b = _new_mat("plaster")
        v = _coord(nt, 1.0)
        n = _noise(nt, v, 0.6, 6, 0.6)
        c = _ramp(nt, n, [(0.3, tuple(int(x * 0.86) for x in col)), (0.7, col)])
        nt.links.new(c, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.9
        _bump(nt, b, _noise(nt, v, 20.0, 4, 0.6), 0.12, 0.02)
        return m
    return _cached(("plaster", col), mk)


def mat_wood(col=(132, 88, 54), planks=True):
    def mk():
        m, nt, b = _new_mat("wood")
        v = _coord(nt, 1.0)
        # grain: noise stretched along X
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.25, 5.0, 5.0)
        nt.links.new(v, mp.inputs["Vector"])
        g = _noise(nt, mp.outputs[0], 2.0, 5, 0.6)
        c = _ramp(nt, g, [(0.3, tuple(int(x * 0.78) for x in col)), (0.7, col)])
        if planks:
            br = nt.nodes.new("ShaderNodeTexBrick")
            br.inputs["Scale"].default_value = 0.34
            br.inputs["Mortar Size"].default_value = 0.004
            br.inputs["Brick Width"].default_value = 4.0
            br.inputs["Row Height"].default_value = 0.42
            br.inputs["Color1"].default_value = (1, 1, 1, 1)
            br.inputs["Color2"].default_value = (0.8, 0.8, 0.8, 1)
            br.inputs["Mortar"].default_value = (0.3, 0.3, 0.3, 1)
            nt.links.new(v, br.inputs["Vector"])
            mm = nt.nodes.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"
            mm.inputs["Factor"].default_value = 1.0
            nt.links.new(c, mm.inputs[6]); nt.links.new(br.outputs["Color"], mm.inputs[7])
            c = mm.outputs[2]
        nt.links.new(c, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.55
        _bump(nt, b, g, 0.08, 0.02)
        return m
    return _cached(("wood", col, planks), mk)


def mat_grass():
    def mk():
        m, nt, b = _new_mat("grass")
        v = _coord(nt, 1.0)
        n1 = _noise(nt, v, 0.35, 6, 0.6)
        n2 = _noise(nt, v, 18.0, 6, 0.8)
        c = _ramp(nt, n1, [(0.3, (54, 92, 34)), (0.55, (78, 120, 44)), (0.8, (104, 132, 56))])
        d = _ramp(nt, n2, [(0.3, (150, 150, 150)), (0.7, (255, 255, 255))])
        mm = nt.nodes.new("ShaderNodeMix"); mm.data_type = "RGBA"; mm.blend_type = "MULTIPLY"
        mm.inputs["Factor"].default_value = 1.0
        nt.links.new(c, mm.inputs[6]); nt.links.new(d, mm.inputs[7])
        nt.links.new(mm.outputs[2], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.85
        _bump(nt, b, n2, 0.6, 0.05)
        return m
    return _cached("grass", mk)


def mat_bark():
    def mk():
        m, nt, b = _new_mat("bark")
        v = _coord(nt, 1.0)
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6.0, 6.0, 0.8)
        nt.links.new(v, mp.inputs["Vector"])
        n = _noise(nt, mp.outputs[0], 3.0, 8, 0.7)
        c = _ramp(nt, n, [(0.3, (40, 30, 24)), (0.7, (92, 74, 58))])
        nt.links.new(c, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.92
        _bump(nt, b, n, 0.8, 0.08)
        return m
    return _cached("bark", mk)


def mat_leaves(col=(66, 104, 40)):
    def mk():
        m, nt, b = _new_mat("leaves")
        v = _coord(nt, 1.0)
        vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 4.5
        nt.links.new(v, vo.inputs["Vector"])
        c = _ramp(nt, vo.outputs["Distance"],
                  [(0.0, tuple(int(x * 1.25) for x in col)), (0.5, col), (1.0, tuple(int(x * 0.5) for x in col))])
        nt.links.new(c, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.6
        if "Subsurface Weight" in b.inputs:
            b.inputs["Subsurface Weight"].default_value = 0.15
        _bump(nt, b, vo.outputs["Distance"], 0.9, 0.12)
        return m
    return _cached(("leaves", col), mk)


def mat_glass(tint=(200, 220, 230), rough=0.03):
    def mk():
        m, nt, b = _new_mat("glass")
        b.inputs["Base Color"].default_value = lin(tint)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Transmission Weight"].default_value = 1.0
        b.inputs["IOR"].default_value = 1.45
        return m
    return _cached(("glass", tint, rough), mk)


def mat_window(lit=False, warm=(255, 196, 120), strength=3.0):
    """A dark reflective pane; when lit it glows like a room behind curtains."""
    def mk():
        m, nt, b = _new_mat("window")
        b.inputs["Base Color"].default_value = lin((28, 34, 42))
        b.inputs["Roughness"].default_value = 0.08
        b.inputs["Metallic"].default_value = 0.3
        if lit:
            b.inputs["Emission Color"].default_value = lin(warm)
            b.inputs["Emission Strength"].default_value = strength
        return m
    return _cached(("win", lit, warm, strength), mk)


def mat_emit(col, strength):
    def mk():
        m, nt, b = _new_mat("emit")
        b.inputs["Base Color"].default_value = lin(col)
        b.inputs["Emission Color"].default_value = lin(col)
        b.inputs["Emission Strength"].default_value = strength
        return m
    return _cached(("emit", col, strength), mk)


def mat_metal(col=(60, 62, 66), rough=0.35):
    def mk():
        m, nt, b = _new_mat("metal")
        b.inputs["Base Color"].default_value = lin(col)
        b.inputs["Metallic"].default_value = 1.0
        b.inputs["Roughness"].default_value = rough
        return m
    return _cached(("metal", col, rough), mk)


def mat_paint(col, rough=0.25):
    """Car paint / painted metal: glossy with clear coat."""
    def mk():
        m, nt, b = _new_mat("paint")
        b.inputs["Base Color"].default_value = lin(col)
        b.inputs["Metallic"].default_value = 0.5
        b.inputs["Roughness"].default_value = rough
        if "Coat Weight" in b.inputs:
            b.inputs["Coat Weight"].default_value = 1.0
            b.inputs["Coat Roughness"].default_value = 0.05
        return m
    return _cached(("paint", col, rough), mk)


def mat_fabric_soft(col):
    def mk():
        m, nt, b = _new_mat("cloth")
        v = _coord(nt, 1.0)
        n = _noise(nt, v, 40.0, 4, 0.6)
        c = _ramp(nt, n, [(0.3, tuple(int(x * 0.88) for x in col)), (0.7, col)])
        nt.links.new(c, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.95
        if "Sheen Weight" in b.inputs:
            b.inputs["Sheen Weight"].default_value = 0.4
        return m
    return _cached(("cloth", col), mk)


def mat_cardboard():
    def mk():
        m, nt, b = _new_mat("cardboard")
        v = _coord(nt, 1.0)
        n = _noise(nt, v, 6.0, 6, 0.6)
        c = _ramp(nt, n, [(0.3, (150, 112, 70)), (0.7, (184, 144, 96))])
        nt.links.new(c, b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.9
        return m
    return _cached("cardboard", mk)


# ------------------------------------------------------------- primitives
_UNIT = {}


def _unit_cube():
    if "m" not in _UNIT:
        import bmesh
        me = bpy.data.meshes.new("unitcube")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(None)
        _UNIT["m"] = me
    return _UNIT["m"]


def box(name, size, loc, mat, bevel=0.0, rot=(0, 0, 0), parent=None):
    if not bevel:
        # shared mesh + object scale + per-object material: thousands of these build in seconds
        o = bpy.data.objects.new(name, _unit_cube())
        bpy.context.scene.collection.objects.link(o)
        o.scale = size
        o.location = loc
        o.rotation_euler = rot
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = mat
        if parent is not None:
            o.parent = parent
        return o
    o = block(name, size, (0, 0, 0), mat, parent, bevel)
    o.location = loc            # keep the pivot in the middle of the box, so it can turn and be moved later
    o.rotation_euler = rot
    if not bevel:
        for p in o.data.polygons:
            p.use_smooth = False
    return o


def cyl(name, r, h, loc, mat, verts=24, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if parent is not None:
        o.parent = parent
    return o


def sphere(name, r, loc, mat, sub=3, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if parent is not None:
        o.parent = parent
    return o


def plane(name, w, h, loc, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    return o


# ---------------------------------------------------------------- lighting
def sky(elev_deg, rot_deg, strength=1.0, sun=True, sun_energy=4.0, sun_angle=1.5, sun_color=(1, 1, 1),
        air=1.0, dust=1.0, stars=False, night=False):
    """Physical sky + matching sun lamp. Returns the sun light object (or None)."""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("world")
    sc.world = w
    nt = w.node_tree
    bg = nt.nodes["Background"]
    out = nt.nodes["World Output"]
    if night:
        # deep blue night: gradient + optional stars visible to camera only
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        grad = nt.nodes.new("ShaderNodeTexGradient"); grad.gradient_type = "LINEAR"
        nt.links.new(tc.outputs["Generated"], grad.inputs[0])
        r = nt.nodes.new("ShaderNodeValToRGB")
        el = r.color_ramp.elements
        el[0].position, el[0].color = 0.0, lin((22, 30, 56))
        el[1].position, el[1].color = 1.0, lin((4, 6, 16))
        # use world Z of view direction
        mp = nt.nodes.new("ShaderNodeMapRange")
        nt.links.new(sep.outputs[2], mp.inputs["Value"])
        mp.inputs["From Min"].default_value = 0.45
        mp.inputs["From Max"].default_value = 0.85
        nt.links.new(mp.outputs[0], r.inputs["Fac"])
        col = r.outputs["Color"]
        if stars:
            vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 420.0
            vo.feature = "F1"
            nt.links.new(tc.outputs["Generated"], vo.inputs["Vector"])
            st = nt.nodes.new("ShaderNodeMapRange")
            nt.links.new(vo.outputs["Distance"], st.inputs["Value"])
            st.inputs["From Min"].default_value = 0.06
            st.inputs["From Max"].default_value = 0.0
            st.inputs["To Max"].default_value = 3.0
            hz = nt.nodes.new("ShaderNodeMath"); hz.operation = "MULTIPLY"
            nt.links.new(st.outputs[0], hz.inputs[0]); nt.links.new(mp.outputs[0], hz.inputs[1])
            add = nt.nodes.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "ADD"
            nt.links.new(hz.outputs[0], add.inputs["Factor"])
            nt.links.new(col, add.inputs[6]); add.inputs[7].default_value = (1, 1, 1, 1)
            col = add.outputs[2]
        nt.links.new(col, bg.inputs["Color"])
        bg.inputs["Strength"].default_value = strength
    else:
        sk = nt.nodes.new("ShaderNodeTexSky")
        sk.sky_type = "MULTIPLE_SCATTERING"
        sk.sun_elevation = math.radians(elev_deg)
        sk.sun_rotation = math.radians(rot_deg)
        sk.air_density = air
        sk.aerosol_density = dust
        sk.sun_disc = False
        nt.links.new(sk.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = strength
    if not sun:
        return None
    bpy.ops.object.light_add(type="SUN")
    s = bpy.context.object
    s.data.energy = sun_energy
    s.data.angle = math.radians(sun_angle)
    s.data.color = sun_color
    # sky rotation 0 = sun towards +Y ... aim the lamp from the sun's direction
    el, ro = math.radians(elev_deg), math.radians(rot_deg)
    s.rotation_euler = (math.pi / 2 - el, 0, ro + math.pi)
    return s


def point(loc, energy, color=(1.0, 0.8, 0.55), radius=0.3):
    bpy.ops.object.light_add(type="POINT", location=loc)
    l = bpy.context.object
    l.data.energy = energy
    l.data.color = color
    l.data.shadow_soft_size = radius
    return l


def spot(loc, rot, energy, color=(1.0, 0.8, 0.55), size_deg=80, blend=0.6, radius=0.3):
    bpy.ops.object.light_add(type="SPOT", location=loc, rotation=rot)
    l = bpy.context.object
    l.data.energy = energy
    l.data.color = color
    l.data.spot_size = math.radians(size_deg)
    l.data.spot_blend = blend
    l.data.shadow_soft_size = radius
    return l


def area(loc, rot, energy, size, color=(1, 1, 1), hidden=True, shape="SQUARE", size_y=None):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
    o = bpy.context.object
    o.data.energy = energy
    o.data.size = size
    o.data.color = color
    if size_y:
        o.data.shape = "RECTANGLE"
        o.data.size_y = size_y
    if hidden:
        o.visible_camera = False
    return o


# --------------------------------------------------------------- set pieces
def building(x0, x1, y_front, depth, floors, wall_mat, night=False, seed=0, floor_h=10.0, ground_shop=False,
             lit_ratio=0.45, win_w=3.0, win_h=4.4, gap=2.2, parent=None):
    """A building block whose front face is at y=y_front (facing -Y) with a grid of windows."""
    rnd = random.Random(seed)
    h = floors * floor_h
    w = x1 - x0
    box(f"bld{seed}", (w, depth, h), ((x0 + x1) / 2, y_front + depth / 2, h / 2), wall_mat, parent=parent)
    # cornice
    box(f"bld{seed}_cor", (w + 0.6, 1.0, 0.8), ((x0 + x1) / 2, y_front + 0.2, h + 0.1),
        mat_plaster((200, 196, 188)), parent=parent)
    n = max(1, int((w - gap) // (win_w + gap)))
    span = n * win_w + (n - 1) * gap
    sx = (x0 + x1) / 2 - span / 2 + win_w / 2
    frame = mat_plaster((222, 218, 210))
    for f in range(floors):
        if ground_shop and f == 0:
            continue
        z = f * floor_h + floor_h * 0.55
        for i in range(n):
            x = sx + i * (win_w + gap)
            lit = night and rnd.random() < lit_ratio
            warm = rnd.choice([(255, 190, 110), (255, 206, 140), (240, 220, 190)])
            box(f"w{seed}_{f}_{i}_fr", (win_w + 0.5, 0.3, win_h + 0.5), (x, y_front - 0.05, z), frame, parent=parent)
            box(f"w{seed}_{f}_{i}", (win_w, 0.3, win_h), (x, y_front - 0.12, z),
                mat_window(lit, warm, rnd.uniform(1.5, 4.0) if lit else 0), parent=parent)
            box(f"w{seed}_{f}_{i}_sill", (win_w + 0.9, 0.8, 0.3), (x, y_front - 0.35, z - win_h / 2 - 0.3), frame, parent=parent)
    if ground_shop:
        box(f"shop{seed}", (w - 2.0, 0.3, floor_h * 0.6), ((x0 + x1) / 2, y_front - 0.1, floor_h * 0.36),
            mat_window(night, (255, 214, 160), 2.2), parent=parent)
        box(f"shop{seed}_aw", (w - 1.0, 2.4, 0.4), ((x0 + x1) / 2, y_front - 1.1, floor_h * 0.72),
            mat_fabric_soft(rnd.choice([(40, 70, 60), (120, 40, 40), (40, 50, 90)])), rot=(0.25, 0, 0),
            parent=parent)


def street_lamp(x, y, h=15.0, lit=False, d=(-1, 0), energy=900, glow=40.0):
    """Iron lamp post. d is the (unit) direction the arm points to (towards the road)."""
    pole = mat_metal((34, 36, 38), 0.45)
    dx, dy = d
    cyl(f"lp{x}_{y}", 0.22, h, (x, y, h / 2), pole, 16)
    cyl(f"lpb{x}_{y}", 0.45, 1.2, (x, y, 0.6), pole, 16)
    arm_rot = (math.pi / 2, 0, math.atan2(dx, -dy))
    cyl(f"lpa{x}_{y}", 0.12, 2.6, (x + dx * 1.2, y + dy * 1.2, h - 0.2), pole, 12, rot=arm_rot)
    hx, hy, hz = x + dx * 2.4, y + dy * 2.4, h - 0.6
    box(f"lph{x}_{y}", (1.4, 1.4, 0.7), (hx, hy, hz), pole, 0.1)
    gm = mat_emit((255, 214, 150), glow) if lit else mat_glass((240, 240, 230), 0.3)
    box(f"lpg{x}_{y}", (1.1, 1.1, 0.12), (hx, hy, hz - 0.4), gm)
    if lit:
        spot((hx, hy, hz - 0.6), (0, 0, 0), energy, (1.0, 0.78, 0.5), 130, 0.9, 0.6)
    return (hx, hy, hz)


def tree(x, y, h=16.0, r=6.0, seed=0, col=(66, 104, 40)):
    rnd = random.Random(seed)
    cyl(f"trunk{seed}", 0.55, h * 0.62, (x, y, h * 0.31), mat_bark(), 12)
    leaves = mat_leaves(col)
    for i in range(7):
        a = rnd.uniform(0, math.tau)
        d = rnd.uniform(0, r * 0.45)
        o = sphere(f"crown{seed}_{i}", r * rnd.uniform(0.55, 0.8),
                   (x + math.cos(a) * d, y + math.sin(a) * d, h * 0.68 + rnd.uniform(-1, 2.2)), leaves, 3)
        disp = o.modifiers.new("d", "DISPLACE")
        t = bpy.data.textures.new(f"cl{seed}{i}", "CLOUDS")
        t.noise_scale = 1.6
        disp.texture = t
        disp.strength = 1.2
        sub = o.modifiers.new("s", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
        o.modifiers.move(1, 0)


def bench(x, y, yaw=0.0, name="bench"):
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = (x, y, 0)
    root.rotation_euler = (0, 0, yaw)
    wood = mat_wood((140, 96, 60), planks=False)
    iron = mat_metal((30, 32, 34), 0.5)
    for i in range(3):
        box(f"{name}_seat{i}", (9.0, 0.62, 0.22), (0, -0.75 + i * 0.75, 2.3), wood, 0.04, parent=root)
    for i in range(2):
        box(f"{name}_back{i}", (9.0, 0.22, 0.62), (0, 1.2, 3.2 + i * 0.85), wood, 0.04, rot=(0.15, 0, 0),
            parent=root)
    for sx in (-3.8, 3.8):
        box(f"{name}_leg{sx}", (0.3, 2.6, 0.3), (sx, 0, 1.15), iron, 0.03, rot=(0, 0, 0), parent=root)
        box(f"{name}_lf{sx}", (0.3, 0.3, 2.3), (sx, -0.9, 1.15), iron, 0.03, parent=root)
        box(f"{name}_lb{sx}", (0.3, 0.3, 4.3), (sx, 1.25, 2.1), iron, 0.03, parent=root)
    return root


def car(name, col, lights=False):
    """A simple sedan pointing +X. Returns its root empty (origin at ground centre)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    paint = mat_paint(col)
    glass = mat_window(False)
    tyre = mat_plastic((20, 20, 22), rough=0.8, coat=0)
    rim = mat_metal((170, 172, 176), 0.25)
    box(f"{name}_body", (14.0, 5.6, 2.6), (0, 0, 2.2), paint, 0.5, parent=root)
    box(f"{name}_cab", (7.4, 5.0, 2.3), (-0.6, 0, 4.4), paint, 0.6, parent=root)
    box(f"{name}_ws", (0.2, 4.6, 1.9), (3.1, 0, 4.4), glass, 0.05, rot=(0, -0.5, 0), parent=root)
    box(f"{name}_rw", (0.2, 4.6, 1.8), (-4.3, 0, 4.4), glass, 0.05, rot=(0, 0.5, 0), parent=root)
    for s in (-1, 1):
        box(f"{name}_sw{s}", (6.4, 0.2, 1.7), (-0.6, s * 2.52, 4.5), glass, 0.05, parent=root)
    for wx in (-4.6, 4.4):
        for s in (-1, 1):
            cyl(f"{name}_t{wx}{s}", 1.25, 0.9, (wx, s * 2.55, 1.25), tyre, 24, rot=(math.pi / 2, 0, 0), parent=root)
            cyl(f"{name}_r{wx}{s}", 0.75, 0.95, (wx, s * 2.56, 1.25), rim, 16, rot=(math.pi / 2, 0, 0), parent=root)
    hl = mat_emit((255, 244, 220), 30.0 if lights else 1.5)
    tl = mat_emit((220, 20, 20), 12.0 if lights else 1.0)
    for s in (-1, 1):
        box(f"{name}_hl{s}", (0.2, 1.1, 0.5), (7.0, s * 1.9, 2.7), hl, 0.05, parent=root)
        box(f"{name}_tl{s}", (0.2, 1.1, 0.5), (-7.0, s * 1.9, 2.7), tl, 0.05, parent=root)
    if lights:
        for s in (-1, 1):
            l = spot((7.4, s * 1.9, 2.7), (0, math.radians(90 + 8), 0), 600, (1, 0.95, 0.85), 45, 0.4, 0.2)
            l.parent = root
    return root


def bird(name, col=(60, 60, 64)):
    """Small bird built from a body and two flapping wings. Returns root, wing_l, wing_r."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    m = mat_plastic(col, rough=0.7, coat=0)
    box(f"{name}_b", (0.9, 0.4, 0.4), (0, 0, 0), m, 0.12, parent=root)
    box(f"{name}_h", (0.35, 0.32, 0.32), (0.5, 0, 0.18), m, 0.1, parent=root)
    wings = []
    for s in (-1, 1):
        piv = bpy.data.objects.new(f"{name}_wp{s}", None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = root
        piv.location = (0, s * 0.18, 0.12)
        box(f"{name}_w{s}", (0.55, 0.9, 0.06), (0, s * 0.45, 0), m, 0.02, parent=piv)
        wings.append(piv)
    return root, wings[0], wings[1]


# --------------------------------------------------------------- render setup
def setup_render(W=720, H=1280, samples=20, exposure=0.0, look="AgX - Medium High Contrast", bounces=4):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
        sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception:
        pass
    sc.cycles.max_bounces = bounces
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.use_persistent_data = True
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = look
    except Exception:
        pass
    sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"


def camera(loc, look_at, lens=28, fstop=None, focus=None):
    sc = bpy.context.scene
    if sc.camera is None:
        bpy.ops.object.camera_add()
        sc.camera = bpy.context.object
    cam = sc.camera
    cam.data.lens = lens
    cam.data.sensor_width = 36
    cam.data.clip_end = 2000
    aim(cam, loc, look_at)
    if fstop:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fstop
        if focus is not None:
            cam.data.dof.focus_distance = focus
    return cam


def aim(cam, loc, look_at):
    from mathutils import Vector
    cam.location = loc
    d = Vector(look_at) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if cam.data.dof.use_dof:
        cam.data.dof.focus_distance = d.length


# ------------------------------------------------------------ performance
def freeze_static(dynamic_roots):
    """Merge every mesh that never moves into one object per material. Thousands of small
    objects cost seconds of scene sync per frame; a handful of merged meshes cost almost nothing."""
    import bmesh
    sc = bpy.context.scene
    dyn = set()
    for r in dynamic_roots:
        dyn.add(r)
        dyn.update(r.children_recursive)
    dg = bpy.context.evaluated_depsgraph_get()
    groups = {}
    victims = []
    for o in list(sc.objects):
        if o.type != "MESH" or o in dyn:
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mats = [s.material for s in o.material_slots] or [None]
        for mi, m in enumerate(mats):
            bm = groups.setdefault(m, bmesh.new())
            tmp = me.copy()
            tmp.transform(o.matrix_world)
            if len(mats) > 1:
                # keep only faces of this material index
                tb = bmesh.new(); tb.from_mesh(tmp)
                bmesh.ops.delete(tb, geom=[f for f in tb.faces if f.material_index != mi], context="FACES")
                tb.to_mesh(tmp); tb.free()
            bm.from_mesh(tmp)
            bpy.data.meshes.remove(tmp)
        ev.to_mesh_clear()
        victims.append(o)
    for o in victims:
        bpy.data.objects.remove(o, do_unlink=True)
    for i, (m, bm) in enumerate(groups.items()):
        me = bpy.data.meshes.new(f"static{i}")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.material_index = 0
        me.materials.append(m)
        ob = bpy.data.objects.new(f"static{i}", me)
        sc.collection.objects.link(ob)
