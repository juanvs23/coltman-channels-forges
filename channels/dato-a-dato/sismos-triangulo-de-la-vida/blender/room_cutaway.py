"""Seismic cutaway room diorama for Dato vs Dato Pilot #1.

Proves the real visual language defined in branding/visual-motion-spec.md:
clean matte laboratory diorama on #15171A, EEVEE + View Transform 'Standard',
one protagonist room reused for myth vs P/S waves vs falling objects vs adobe.
Renders two views (hero 3/4 cutaway + technical front section) for approval.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE_DIR = HERE.parents[1] / "templates" / "blender"
sys.path.insert(0, str(TEMPLATE_DIR))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import lab_scene as lab  # noqa: E402


def make_beveled_cylinder(name, location, radius, depth, mat, rot=(0.0, 0.0, 0.0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=location, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def make_sphere(name, location, radius, mat, segs=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=16, radius=radius, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return obj


def make_arrow(name, start, end, radius, mat):
    s, e = Vector(start), Vector(end)
    vec = e - s
    length = vec.length
    head_len = min(0.32, length * 0.35)
    shaft_len = max(0.05, length - head_len)
    mid = s + vec.normalized() * (shaft_len * 0.5)
    quat = vec.normalized().to_track_quat("Z", "Y")

    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=shaft_len, location=mid)
    shaft = bpy.context.active_object
    shaft.name = f"{name}_shaft"
    shaft.rotation_euler = quat.to_euler()
    shaft.data.materials.append(mat)

    head_pos = s + vec.normalized() * (shaft_len + head_len * 0.5)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=radius * 2.35, radius2=0.0, depth=head_len, location=head_pos)
    head = bpy.context.active_object
    head.name = f"{name}_head"
    head.rotation_euler = quat.to_euler()
    head.data.materials.append(mat)


def add_floor_grid(z, size, step, mat):
    half = size / 2.0
    n = int(round(size / step))
    for i in range(n + 1):
        pos = -half + i * step
        lab.add_beveled_box(f"GridX_{i}", (pos, 0.0, z), (0.012, size, 0.008), mat, bevel_width=0.002)
        lab.add_beveled_box(f"GridY_{i}", (0.0, pos, z), (size, 0.012, 0.008), mat, bevel_width=0.002)


def add_simple_person_crouched(prefix, x, y, z_floor, mat_body, mat_accent):
    # Clean grounded crouched lab figure: legs on floor, tilted torso, arm reaching desk leg.
    # Knees/shins resting cleanly on z_floor
    for side, dy in (("L", -0.10), ("R", 0.10)):
        shin = lab.add_beveled_box(f"{prefix}_shin_{side}", (x - 0.16, y + dy, z_floor + 0.08), (0.34, 0.11, 0.12), mat_body, bevel_width=0.04)
        thigh = lab.add_beveled_box(f"{prefix}_thigh_{side}", (x - 0.04, y + dy, z_floor + 0.22), (0.28, 0.12, 0.14), mat_body, bevel_width=0.05)
        thigh.rotation_euler = (0.0, math.radians(-22), 0.0)
    # Tilted forward torso
    torso = lab.add_beveled_box(f"{prefix}_torso", (x + 0.06, y, z0_off(z_floor, 0.44)), (0.32, 0.28, 0.34), mat_body, bevel_width=0.09)
    torso.rotation_euler = (0.0, math.radians(38), 0.0)
    # Head tucked low
    make_sphere(f"{prefix}_head", (x + 0.24, y, z_floor + 0.63), 0.145, mat_body)
    # Back arm covering neck
    arm_cov = lab.add_beveled_box(f"{prefix}_arm_cov", (x + 0.16, y - 0.16, z_floor + 0.56), (0.28, 0.075, 0.075), mat_body, bevel_width=0.03)
    arm_cov.rotation_euler = (0.0, math.radians(-28), 0.0)
    # Front arm holding on forward toward desk leg
    arm_hold = lab.add_beveled_box(f"{prefix}_arm_hold", (x + 0.38, y + 0.14, z_floor + 0.40), (0.42, 0.075, 0.075), mat_body, bevel_width=0.03)
    arm_hold.rotation_euler = (0.0, math.radians(10), 0.0)
    # Safe cover ring flush on floor
    bpy.ops.mesh.primitive_torus_add(major_radius=0.58, minor_radius=0.018, location=(x + 0.05, y, z_floor + 0.012))
    ring = bpy.context.active_object
    ring.name = f"{prefix}_ring"
    ring.data.materials.append(mat_accent)


def z0_off(z_floor, d):
    return z_floor + d


def add_triangle_mito_marker(x_edge_right, y, z_floor, top_z, width, mat_mito_line, mat_mito_fill):
    # Right triangle placed cleanly beside (never intersecting) the left face of the sofa.
    # Vertical leg sits flush against sofa's left edge; hypotenuse slopes down to the left.
    x_l = x_edge_right - width
    y_f, y_b = y - 0.42, y + 0.42
    verts = [
        (x_l, y_f, z_floor + 0.02),
        (x_edge_right, y_f, z_floor + 0.02),
        (x_edge_right, y_f, top_z),
        (x_l, y_b, z_floor + 0.02),
        (x_edge_right, y_b, z_floor + 0.02),
        (x_edge_right, y_b, top_z),
    ]
    faces = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)]
    mesh = bpy.data.meshes.new("MitoWedgeMesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("MitoWedge", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat_mito_fill)

    edges = [
        ((x_l, y_f - 0.01, z_floor + 0.02), (x_edge_right, y_f - 0.01, z_floor + 0.02)),
        ((x_edge_right, y_f - 0.01, z_floor + 0.02), (x_edge_right, y_f - 0.01, top_z)),
        ((x_l, y_f - 0.01, z_floor + 0.02), (x_edge_right, y_f - 0.01, top_z)),
    ]
    for i, (a, b) in enumerate(edges):
        va, vb = Vector(a), Vector(b)
        mid = (va + vb) * 0.5
        d = vb - va
        quat = d.normalized().to_track_quat("Z", "Y")
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.022, depth=d.length, location=mid)
        bar = bpy.context.active_object
        bar.name = f"MitoEdge_{i}"
        bar.rotation_euler = quat.to_euler()
        bar.data.materials.append(mat_mito_line)


def make_translucent_mat(name, hex_color, alpha=0.20):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    r, g, b, _ = lab.hex_to_linear_rgba(hex_color)
    bsdf.inputs["Base Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Emission Color"].default_value = (r, g, b, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.85
    bsdf.inputs["Alpha"].default_value = alpha
    bsdf.inputs["Roughness"].default_value = 0.35
    return mat


def build_room():
    lab.reset_scene(width=1280, height=720, fps=30)

    # Materials
    m_plinth = lab.make_matte_material("Plinth", "#22262D", roughness=0.80)
    m_floor = lab.make_matte_material("Floor", "#2B3038", roughness=0.74)
    m_wall = lab.make_matte_material("Wall", "#383F49", roughness=0.82)
    m_slab = lab.make_matte_material("Slab", "#444C57", roughness=0.72)
    m_desk = lab.make_matte_material("Desk", "#56606E", roughness=0.55)
    m_sofa = lab.make_matte_material("Sofa", "#434A56", roughness=0.86)
    m_shelf = lab.make_matte_material("Shelf", "#2C323B", roughness=0.78)
    m_grid = lab.make_matte_material("Grid", "#2B3038", roughness=0.90)
    m_book_a = lab.make_matte_material("BookA", "#5A6577", roughness=0.65)
    m_book_b = lab.make_matte_material("BookB", "#728096", roughness=0.62)
    m_person = lab.make_matte_material("Person", "#E2EAEE", roughness=0.50)

    m_dato = lab.make_emissive_material("DatoEmit", lab.PALETTE["dato"], strength=1.0)
    m_mito = lab.make_emissive_material("MitoEmit", lab.PALETTE["mito"], strength=1.0)
    m_ok = lab.make_emissive_material("OkEmit", lab.PALETTE["verified"], strength=1.0)
    m_mito_fill = make_translucent_mat("MitoFill", lab.PALETTE["mito"], alpha=0.18)

    # Subtle infinite lab floor grid beneath the shaking table
    add_floor_grid(z=-0.62, size=14.0, step=1.0, mat=m_grid)

    # Seismic shaking-table base plinth + dampers
    lab.add_beveled_box("ShakerBase", (0.0, 0.0, -0.46), (6.4, 3.8, 0.24), m_plinth, bevel_width=0.05)
    for sx in (-2.4, 2.4):
        for sy in (-1.3, 1.3):
            make_beveled_cylinder(f"Damper_{sx}_{sy}", (sx, sy, -0.24), 0.16, 0.26, m_slab)

    # Room floor slab
    lab.add_beveled_box("RoomFloor", (0.0, 0.0, -0.05), (5.8, 3.2, 0.18), m_floor, bevel_width=0.04)
    z0 = 0.04

    # Cutaway back wall + left wall (clean architectural thickness)
    lab.add_beveled_box("BackWall", (0.0, 1.50, z0 + 1.40), (5.8, 0.20, 2.80), m_wall, bevel_width=0.03)
    lab.add_beveled_box("LeftWall", (-2.80, 0.0, z0 + 1.40), (0.20, 3.2, 2.80), m_wall, bevel_width=0.03)

    # Subtle cyan recessed strip along back baseboard (signature lab cue)
    lab.add_beveled_box("BaseLed", (0.0, 1.38, z0 + 0.04), (5.3, 0.03, 0.03), m_dato, bevel_width=0.005)

    # Hovering cutaway ceiling slab (raised slightly to imply "losa" above room)
    ceil = lab.add_beveled_box("CeilingSlab", (0.0, 0.05, z0 + 3.05), (5.9, 3.25, 0.22), m_slab, bevel_width=0.04)
    ceil.rotation_euler = (0.0, math.radians(-2.2), 0.0)

    # Hanging lamp (shows sway/falling-object hazard)
    make_beveled_cylinder("LampRod", (0.15, 0.15, z0 + 2.52), 0.018, 0.85, m_slab)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.34, radius2=0.10, depth=0.22, location=(0.15, 0.15, z0 + 2.02))
    shade = bpy.context.active_object
    shade.name = "LampShade"
    shade.data.materials.append(m_desk)
    make_sphere("LampBulb", (0.15, 0.15, z0 + 1.93), 0.075, m_mito)

    # Left side: sturdy desk + crouched person underneath (DATO: Drop, Cover, Hold On)
    dx, dy = -1.42, 0.05
    lab.add_beveled_box("DeskTop", (dx, dy, z0 + 1.02), (1.75, 1.05, 0.09), m_desk, bevel_width=0.025)
    for lx in (dx - 0.78, dx + 0.78):
        for ly in (dy - 0.44, dy + 0.44):
            lab.add_beveled_box(f"DeskLeg_{lx:.1f}_{ly:.1f}", (lx, ly, z0 + 0.50), (0.08, 0.08, 1.00), m_slab, bevel_width=0.015)
    add_simple_person_crouched("PersonSafe", dx, dy + 0.04, z0, m_person, m_ok)

    # Open bookshelf (back panel + two side panels + shelves) so books are clearly visible!
    bx, by = 0.05, 1.18
    lab.add_beveled_box("ShelfBack", (bx, by + 0.16, z0 + 1.05), (1.28, 0.05, 2.10), m_shelf, bevel_width=0.01)
    lab.add_beveled_box("ShelfSideL", (bx - 0.61, by, z0 + 1.05), (0.06, 0.36, 2.10), m_desk, bevel_width=0.01)
    lab.add_beveled_box("ShelfSideR", (bx + 0.61, by, z0 + 1.05), (0.06, 0.36, 2.10), m_desk, bevel_width=0.01)
    for sz in (0.04, 0.55, 1.05, 1.55, 2.07):
        lab.add_beveled_box(f"ShelfBoard_{sz}", (bx, by, z0 + sz), (1.26, 0.36, 0.05), m_desk, bevel_width=0.01)
    # Visible books & lab props inside open cubbies
    for i, (ox, oz, w, h, m) in enumerate([
        (-0.42, 0.72, 0.11, 0.30, m_book_a), (-0.28, 0.70, 0.12, 0.25, m_book_b),
        (-0.12, 0.74, 0.10, 0.32, m_book_a), (0.20, 0.71, 0.24, 0.26, m_book_b),
        (-0.34, 1.22, 0.13, 0.28, m_book_b), (-0.18, 1.20, 0.10, 0.24, m_dato),
        (0.18, 1.24, 0.14, 0.30, m_book_a), (0.35, 1.20, 0.11, 0.24, m_book_b),
        (-0.26, 1.72, 0.12, 0.28, m_book_a), (-0.10, 1.69, 0.14, 0.22, m_mito),
        (0.22, 1.73, 0.20, 0.30, m_book_b),
    ]):
        lab.add_beveled_box(f"Book_{i}", (bx + ox, by - 0.02, z0 + oz), (w, 0.24, h), m, bevel_width=0.01)

    # Right side: heavy sofa + orange "triangle of life" wedge flush beside its LEFT face (zero clipping!)
    sx, sy = 1.72, 0.15
    lab.add_beveled_box("SofaBase", (sx, sy, z0 + 0.26), (1.48, 0.92, 0.44), m_sofa, bevel_width=0.06)
    lab.add_beveled_box("SofaBack", (sx, sy + 0.35, z0 + 0.70), (1.48, 0.24, 0.62), m_sofa, bevel_width=0.06)
    lab.add_beveled_box("SofaArmL", (sx - 0.69, sy, z0 + 0.48), (0.20, 0.92, 0.52), m_sofa, bevel_width=0.05)
    lab.add_beveled_box("SofaArmR", (sx + 0.69, sy, z0 + 0.48), (0.20, 0.92, 0.52), m_sofa, bevel_width=0.05)
    # Flush against sofa left edge (sx - 0.79)
    add_triangle_mito_marker(sx - 0.80, sy, z0, z0 + 0.92, 0.92, m_mito, m_mito_fill)

    # Lateral seismic S-wave arrows on the shaking table plinth
    make_arrow("WaveS_Left", (-3.15, -1.62, -0.05), (-2.10, -1.62, -0.05), 0.048, m_dato)
    make_arrow("WaveS_Right", (3.15, -1.62, -0.05), (2.10, -1.62, -0.05), 0.048, m_dato)

    # Studio lights + warm subtle practical glow from the pendant bulb
    specs = [
        ("Key", (5.8, -6.8, 7.2), 680.0, 5.5, "#FFFFFF"),
        ("Fill", (-6.2, -4.5, 4.2), 240.0, 6.0, "#D4E8F2"),
        ("Rim", (1.2, 6.2, 5.4), 320.0, 4.5, "#8BE6EE"),
    ]
    for name, loc, energy, size, col in specs:
        data = bpy.data.lights.new(name=name, type="AREA")
        data.energy = energy
        data.size = size
        c = lab.hex_to_linear_rgba(col)
        data.color = (c[0], c[1], c[2])
        obj = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(obj)
        obj.location = loc
        obj.rotation_euler = (Vector((0.0, 0.2, 1.0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    pt = bpy.data.lights.new(name="LampGlow", type="POINT")
    pt.energy = 28.0
    pc = lab.hex_to_linear_rgba("#FD9B2E")
    pt.color = (pc[0], pc[1], pc[2])
    pt_obj = bpy.data.objects.new("LampGlow", pt)
    bpy.context.collection.objects.link(pt_obj)
    pt_obj.location = (0.15, 0.15, z0 + 1.82)


def main():
    out_dir = HERE / "preview"
    out_dir.mkdir(parents=True, exist_ok=True)
    build_room()

    # View 1: Hero 3/4 cutaway pulled slightly back so both cyan arrows sit cleanly inside frame
    cam = lab.add_camera(location=(6.1, -9.2, 4.15), target=(-0.05, 0.15, 1.05), lens_mm=40.0)
    lab.render_frame(out_dir / "room-hero-34.png", frame=1)

    # View 2: Clean front technical section (ideal for HyperFrames SVG overlays)
    cam.location = (0.0, -10.8, 1.75)
    cam.rotation_euler = (Vector((0.0, 0.0, 1.25)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 45.0
    lab.render_frame(out_dir / "room-section-front.png", frame=1)

    print("RENDERED BOTH PREVIEW VIEWS")


if __name__ == "__main__":
    main()
