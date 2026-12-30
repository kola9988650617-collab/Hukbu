"""
Style B: Chibi-Toon Outlined Character Builder (~1.8 heads tall).
Oversized smooth egg-heads, bold expressive 2D-style eyes, stubby articulated limbs,
and automatic inverted-hull Solidify black ink outlines on every body part.
"""
import math
import bpy
from materials import make_pbr_metal, make_pbr_cloth_or_skin, make_emissive, make_ink_outline_material


def _link_only(obj, col):
    col.objects.link(obj)
    if obj.name in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.unlink(obj)


def _add_ink(obj, thickness=0.028):
    ink = make_ink_outline_material()
    obj.data.materials.append(ink)
    sol = obj.modifiers.new("InkOutline", "SOLIDIFY")
    sol.thickness = thickness
    sol.offset = 1.0
    sol.use_flip_normals = True
    sol.material_offset = len(obj.data.materials) - 1


def _part(name, prim, loc, scale, mat, parent, col, rot=(0, 0, 0), outline=True, thick=0.028):
    if prim == "cube":
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    elif prim == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=0.5, location=loc, rotation=rot)
    elif prim == "cyl":
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.5, depth=1.0, location=loc, rotation=rot)
    elif prim == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.5, depth=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    if outline:
        _add_ink(obj, thick)
    obj.parent = parent
    _link_only(obj, col)
    return obj


def _build_chibi(name, palette, col, cape=False, hood=False, mask=False, shield=False, wings=False, horns=False, hologram=False):
    root = bpy.data.objects.new(f"Char_{name}", None)
    col.objects.link(root)

    if hologram:
        m_main = make_emissive(f"Mat_{name}_Holo", (0.15, 0.72, 1.0), strength=4.2)
        m_sec = m_main
        m_metal = m_main
        m_skin = m_main
        m_eye = make_emissive(f"Mat_{name}_Eye", (0.8, 0.98, 1.0), strength=8.0)
        use_ink = False
    else:
        m_main = make_pbr_cloth_or_skin(f"Mat_{name}_Main", palette["main"], roughness=0.55, sss=0.10)
        m_sec = make_pbr_metal(f"Mat_{name}_Sec", palette["sec"], roughness=0.28, metallic=0.82, clearcoat=0.25)
        m_metal = make_pbr_metal(f"Mat_{name}_Metal", palette["metal"], roughness=0.22, metallic=0.92, clearcoat=0.30)
        m_skin = make_pbr_cloth_or_skin(f"Mat_{name}_Skin", palette.get("skin", (0.92, 0.74, 0.60)), roughness=0.58, sss=0.25)
        m_eye = make_emissive(f"Mat_{name}_Eye", palette.get("eye", (0.96, 0.98, 1.0)), strength=5.0)
        use_ink = True

    m_pupil = make_ink_outline_material("Mat_ChibiPupil")

    # Stubby chibi legs + round boots
    for side, sx in (("L", -0.18), ("R", 0.18)):
        _part(f"{name}_Leg_{side}", "cyl", (sx, 0, 0.28), (0.14, 0.14, 0.42), m_main, root, col, outline=use_ink, thick=0.02)
        _part(f"{name}_Boot_{side}", "sphere", (sx, -0.04, 0.10), (0.24, 0.30, 0.20), m_metal, root, col, outline=use_ink, thick=0.022)

    # Compact round chibi body + belt
    _part(f"{name}_Torso", "sphere", (0, 0, 0.78), (0.72, 0.56, 0.74), m_main, root, col, outline=use_ink, thick=0.03)
    _part(f"{name}_Belt", "cyl", (0, 0, 0.56), (0.68, 0.56, 0.14), m_sec, root, col, outline=use_ink, thick=0.02)

    # Articulated thin/stubby chibi arms + big gloves
    arms = {}
    for side, sx in (("L", -0.44), ("R", 0.44)):
        arm_pivot = bpy.data.objects.new(f"{name}_ArmPivot_{side}", None)
        arm_pivot.location = (sx, 0, 0.92)
        arm_pivot.parent = root
        col.objects.link(arm_pivot)
        _part(f"{name}_Arm_{side}", "cyl", (0, 0, -0.22), (0.13, 0.13, 0.42), m_main, arm_pivot, col, outline=use_ink, thick=0.02)
        _part(f"{name}_Hand_{side}", "sphere", (0, 0, -0.44), (0.24, 0.24, 0.24), m_metal, arm_pivot, col, outline=use_ink, thick=0.022)
        arms[side] = arm_pivot

    # Oversized Chibi Egg-Head (~1.8 heads tall proportion)
    head_pivot = bpy.data.objects.new(f"{name}_HeadPivot", None)
    head_pivot.location = (0, 0, 1.56)
    head_pivot.parent = root
    col.objects.link(head_pivot)

    _part(f"{name}_Head", "sphere", (0, 0, 0), (1.02, 0.96, 1.08), m_metal if mask else m_skin, head_pivot, col, outline=use_ink, thick=0.038)
    for side, ex in (("L", -0.20), ("R", 0.20)):
        _part(f"{name}_Eye_{side}", "sphere", (ex, -0.45, 0.06), (0.24, 0.10, 0.26), m_eye, head_pivot, col, outline=False)
        if not mask and not hologram:
            _part(f"{name}_Pupil_{side}", "sphere", (ex, -0.50, 0.06), (0.10, 0.06, 0.10), m_pupil, head_pivot, col, outline=False)

    if hood:
        _part(f"{name}_Hood", "sphere", (0, 0.08, 0.06), (1.20, 1.14, 1.24), m_main, head_pivot, col, outline=use_ink, thick=0.04)
    if horns:
        for sx, rz in ((-0.42, 0.40), (0.42, -0.40)):
            _part(f"{name}_Horn_{sx}", "cone", (sx, -0.10, 0.65), (0.18, 0.18, 0.85), m_metal, head_pivot, col, rot=(-0.2, rz, 0), outline=use_ink, thick=0.025)
    if cape:
        _part(f"{name}_Cape", "cube", (0, 0.42, 0.72), (1.05, 0.08, 1.05), m_main, root, col, rot=(0.22, 0, 0), outline=use_ink, thick=0.028)
    if shield:
        m_red = make_pbr_metal("Mat_ShieldRedB", (0.82, 0.08, 0.10), roughness=0.22, metallic=0.88)
        m_sil = make_pbr_metal("Mat_ShieldSilverB", (0.90, 0.92, 0.95), roughness=0.20, metallic=0.92)
        m_blu = make_pbr_metal("Mat_ShieldBlueB", (0.06, 0.22, 0.68), roughness=0.22, metallic=0.85)
        sh_root = bpy.data.objects.new(f"{name}_Shield", None)
        sh_root.location = (-0.18, -0.22, -0.38)
        sh_root.parent = arms["L"]
        col.objects.link(sh_root)
        _part(f"{name}_ShOuter", "cyl", (0, 0, 0), (0.88, 0.88, 0.07), m_red, sh_root, col, rot=(math.radians(90), 0, 0), outline=use_ink, thick=0.022)
        _part(f"{name}_ShMid", "cyl", (0, -0.025, 0), (0.64, 0.64, 0.07), m_sil, sh_root, col, rot=(math.radians(90), 0, 0), outline=False)
        _part(f"{name}_ShCore", "cyl", (0, -0.045, 0), (0.38, 0.38, 0.07), m_blu, sh_root, col, rot=(math.radians(90), 0, 0), outline=False)
    if wings:
        for side, sx, rz in (("L", -0.88, -0.25), ("R", 0.88, 0.25)):
            _part(f"{name}_Wing_{side}", "cube", (sx, 0.34, 0.98), (1.28, 0.07, 0.52), m_sec, root, col, rot=(0.15, rz, 0), outline=use_ink, thick=0.025)

    return {"root": root, "head": head_pivot, "arm_L": arms["L"], "arm_R": arms["R"]}


def build_all_characters():
    col = bpy.data.collections.new("Characters_StyleB")
    bpy.context.scene.collection.children.link(col)
    chars = {}

    chars["steve"] = _build_chibi(
        "Steve", {"main": (0.08, 0.22, 0.58), "sec": (0.80, 0.14, 0.16), "metal": (0.82, 0.84, 0.88), "eye": (0.98, 0.99, 1.0)},
        col, shield=True,
    )
    chars["sam"] = _build_chibi(
        "Sam", {"main": (0.20, 0.22, 0.28), "sec": (0.82, 0.14, 0.16), "metal": (0.84, 0.86, 0.90), "skin": (0.34, 0.21, 0.14), "eye": (1.0, 0.38, 0.22)},
        col, wings=True,
    )
    chars["walker"] = _build_chibi(
        "Walker", {"main": (0.10, 0.12, 0.26), "sec": (0.62, 0.12, 0.14), "metal": (0.58, 0.62, 0.66), "eye": (1.0, 0.96, 0.88)},
        col,
    )
    chars["loki"] = _build_chibi(
        "Loki", {"main": (0.05, 0.34, 0.16), "sec": (0.90, 0.72, 0.18), "metal": (0.95, 0.78, 0.22), "eye": (0.25, 1.0, 0.48)},
        col, cape=True, horns=True,
    )
    chars["victor"] = _build_chibi(
        "Victor", {"main": (0.10, 0.30, 0.16), "sec": (0.72, 0.75, 0.80), "metal": (0.80, 0.82, 0.86), "eye": (0.98, 0.98, 1.0)},
        col, cape=True,
    )
    chars["doom"] = _build_chibi(
        "Doom", {"main": (0.04, 0.36, 0.14), "sec": (0.78, 0.82, 0.86), "metal": (0.86, 0.88, 0.92), "eye": (0.25, 1.0, 0.48)},
        col, cape=True, hood=True, mask=True,
    )
    chars["reed_holo"] = _build_chibi(
        "ReedHolo", {"main": (0.15, 0.6, 1.0), "sec": (0.15, 0.6, 1.0), "metal": (0.15, 0.6, 1.0)},
        col, hologram=True,
    )
    chars["kang_1"] = _build_chibi(
        "Kang1", {"main": (0.22, 0.10, 0.48), "sec": (0.10, 0.55, 0.30), "metal": (0.18, 0.60, 0.98), "eye": (0.38, 0.95, 1.0)},
        col, mask=True,
    )
    chars["kang_2"] = _build_chibi(
        "Kang2", {"main": (0.22, 0.10, 0.48), "sec": (0.10, 0.55, 0.30), "metal": (0.18, 0.60, 0.98), "eye": (0.38, 0.95, 1.0)},
        col, mask=True,
    )
    return chars
