
import bpy
import math
import os
import subprocess
from mathutils import Vector

# Clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene

# Render settings
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 120

# Background
scene.world.color = (0.025, 0.025, 0.025)

# Materials
def make_material(name, color, roughness=0.3, metallic=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)

    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    return mat

soap_mat = make_material(
    "Pastel Pink Soap",
    (0.95, 0.18, 0.42),
    0.22
)

blade_mat = make_material(
    "Silver Blade",
    (0.65, 0.72, 0.82),
    0.18,
    0.8
)

table_mat = make_material(
    "Dark Background",
    (0.035, 0.045, 0.07),
    0.4
)

# Soap
bpy.ops.mesh.primitive_cube_add(
    size=1,
    location=(0, 0, 0)
)

soap = bpy.context.object
soap.name = "Pink Soap"
soap.dimensions = (3.2, 2.0, 0.8)

bpy.ops.object.transform_apply(
    location=False,
    rotation=False,
    scale=True
)

bevel = soap.modifiers.new("Rounded Edges", "BEVEL")
bevel.width = 0.16
bevel.segments = 8

soap.modifiers.new("Weighted Normals", "WEIGHTED_NORMAL")
soap.data.materials.append(soap_mat)

# Table
bpy.ops.mesh.primitive_cube_add(
    size=1,
    location=(0, 0, -0.55)
)

table = bpy.context.object
table.dimensions = (200, 200, 0.2)
table.data.materials.append(table_mat)

# Blade
bpy.ops.mesh.primitive_cube_add(
    size=1,
    location=(0, 0, 2.5)
)

blade = bpy.context.object
blade.name = "Silver Cutting Blade"
blade.dimensions = (3.5, 0.08, 0.035)
blade.data.materials.append(blade_mat)

bevel = blade.modifiers.new("Blade Edges", "BEVEL")
bevel.width = 0.015
bevel.segments = 3

# Blade animation
blade.location.z = 2.5
blade.keyframe_insert(data_path="location", frame=1)

blade.location.z = 0.35
blade.keyframe_insert(data_path="location", frame=55)

blade.location.z = 2.5
blade.keyframe_insert(data_path="location", frame=120)

# Camera
bpy.ops.object.camera_add(location=(5, -8, 6))
camera = bpy.context.object

camera.rotation_euler = (
    Vector((0, 0, 0)) - camera.location
).to_track_quat('-Z', 'Y').to_euler()

camera.data.lens = 50
scene.camera = camera

# Lighting
def add_light(location, power, size, color):
    bpy.ops.object.light_add(
        type='AREA',
        location=location
    )

    light = bpy.context.object
    light.data.energy = power
    light.data.shape = 'DISK'
    light.data.size = size
    light.data.color = color

    light.rotation_euler = (
        Vector((0, 0, 0)) - light.location
    ).to_track_quat('-Z', 'Y').to_euler()

add_light((1, -4, 7), 900, 5, (1, 0.75, 0.8))
add_light((-4, 1, 4), 700, 4, (0.6, 0.75, 1))
add_light((4, 3, 5), 1000, 3, (1, 1, 1))

# Render PNG frames
os.makedirs("/tmp/soap_frames", exist_ok=True)

scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = "/tmp/soap_frames/frame_"
scene.frame_set(1)

bpy.ops.render.render(animation=True)

# Convert PNG frames into MP4 using FFmpeg
subprocess.run([
    "ffmpeg",
    "-y",
    "-framerate", "24",
    "-i", "/tmp/soap_frames/frame_%04d.png",
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-movflags", "+faststart",
    "/tmp/soap_cutting.mp4"
], check=True)

print("SOAP VIDEO CREATED SUCCESSFULLY")
