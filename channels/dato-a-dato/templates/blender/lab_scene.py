"""Reusable Blender 5.2 LTS base kit for Dato vs Dato (matte lab diorama).

Palette matches channels/dato-a-dato/branding/brand.yaml (v3, dark_always).
Uses EEVEE + View Transform 'Standard' so hex colors match HyperFrames 1:1.
"""
from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector

PALETTE = {
    "stage_dark": "#15171A",
    "board": "#222326",
    "matte_mid": "#2D3138",
    "matte_light": "#3E444D",
    "dato": "#03F7FD",
    "mito": "#FD8B03",
    "verified": "#18A87A",
    "nuance": "#F5A623",
    "ink_light": "#F2F6F7",
}


def hex_to_linear_rgba(hex_color: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_color.lstrip("#")
    vals = []
    for i in (0, 2, 4):
        c = int(h[i : i + 2], 16) / 255.0
        lin = c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
        vals.append(lin)
    return (vals[0], vals[1], vals[2], alpha)


def reset_scene(width: int = 1280, height: int = 720, fps: int = 30) -> bpy.types.Scene:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"

    # Exact sRGB hex matching against HyperFrames (never AgX wash-out).
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    # Infinite dark-stage world background (#15171A).
    world = bpy.data.worlds.new("DatoLabWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = hex_to_linear_rgba(PALETTE["stage_dark"])
        bg.inputs["Strength"].default_value = 1.0

    return scene


def make_matte_material(name: str, hex_color: str, roughness: float = 0.78) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = hex_to_linear_rgba(hex_color)
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = 0.05
    return mat


def make_emissive_material(name: str, hex_color: str, strength: float = 1.0) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = hex_to_linear_rgba(hex_color)
    emit.inputs["Strength"].default_value = strength
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def add_beveled_box(
    name: str,
    location: tuple[float, float, float],
    scale: tuple[float, float, float],
    material: bpy.types.Material,
    bevel_width: float = 0.04,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = bevel_width
    bev.segments = 3
    obj.data.materials.append(material)
    return obj


def add_lab_lights() -> None:
    # Soft matte 3-point rig — clean edge separation without harsh glare.
    specs = [
        ("KeyLight", (4.5, -5.0, 6.0), 320.0, 4.5, "#FFFFFF"),
        ("FillLight", (-5.0, -3.5, 3.2), 90.0, 5.0, "#D8E4EB"),
        ("RimLight", (0.5, 5.5, 4.5), 140.0, 4.0, "#9AD8E0"),
    ]
    for name, loc, energy, size, col in specs:
        data = bpy.data.lights.new(name=name, type="AREA")
        data.energy = energy
        data.size = size
        c = hex_to_linear_rgba(col)
        data.color = (c[0], c[1], c[2])
        obj = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(obj)
        obj.location = loc
        direction = Vector((0.0, 0.0, 0.7)) - Vector(loc)
        obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def add_camera(
    location: tuple[float, float, float] = (5.2, -5.6, 3.4),
    target: tuple[float, float, float] = (0.0, 0.0, 0.7),
    lens_mm: float = 42.0,
) -> bpy.types.Object:
    cam_data = bpy.data.cameras.new("LabCam")
    cam_data.lens = lens_mm
    cam_obj = bpy.data.objects.new("LabCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = location
    direction = Vector(target) - Vector(location)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam_obj
    return cam_obj


def animate_orbit(cam_obj: bpy.types.Object, start_deg: float, end_deg: float, radius: float, height: float, target: tuple[float, float, float], frame_start: int, frame_end: int) -> None:
    tgt = Vector(target)
    for frame, deg in ((frame_start, start_deg), (frame_end, end_deg)):
        rad = math.radians(deg)
        cam_obj.location = (tgt.x + radius * math.cos(rad), tgt.y + radius * math.sin(rad), height)
        cam_obj.rotation_euler = (tgt - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        cam_obj.keyframe_insert(data_path="location", frame=frame)
        cam_obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def render_frame(out_png: Path, frame: int = 1) -> None:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    scene.frame_set(frame)
    scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)
