"""Headless, reproducible pine candidate. Originals in Downloads are read only.

blender --background --disable-autoexec -t 2 --python build_pine_candidate.py -- --pilot
Omit --pilot to build the four growth stages and bounded wind poses.
This writes a review scene, never a game atlas or an installed override.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
OUT = HERE / 'candidates/pine_r1'
WORK = HERE / '_work/pine'
SOURCE = Path.home() / 'Downloads/Pine.blend'
SOURCE_HASH = '3d5416692d0970bb9ed2a1d36c0bdfd568df1858d8e4f72e639b6bd898336216'
parser = argparse.ArgumentParser()
parser.add_argument('--pilot', action='store_true')
parser.add_argument('--variant',type=int,choices=(1,2,3),default=2)
parser.add_argument('--out',default='pine_r1')
parser.add_argument('--no-render',action='store_true')
args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
OUT=HERE/'candidates'/args.out
OUT.mkdir(parents=True, exist_ok=True)
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == SOURCE_HASH
bpy.ops.wm.open_mainfile(filepath=str(SOURCE), load_ui=False, use_scripts=False)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 24
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 5
sc.cycles.transparent_max_bounces = 32
sc.render.use_persistent_data = True
sc.render.threads_mode = 'FIXED'
sc.render.threads = 2
prefs = bpy.context.preferences.addons['cycles'].preferences
for typ in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = typ
        prefs.get_devices()
        if any(d.type == typ for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == typ
            sc.cycles.device = 'GPU'
            break
    except Exception:
        pass

# Keep the author's shader graphs, reconnect the supplied images, and make the
# non-colour map handling explicit. No source image files are modified.
image_report = []
for im in list(bpy.data.images):
    if im.name == 'Render Result':
        continue
    target = WORK / 'Texture' / im.name
    if not target.is_file():
        raise FileNotFoundError(target)
    im.filepath = str(target)
    im.reload()
    if any(k in im.name.lower() for k in ('normal', 'roughness', 'gloss', 'opacity', 'specular')):
        im.colorspace_settings.name = 'Non-Color'
    else:
        im.colorspace_settings.name = 'sRGB'
    image_report.append(dict(name=im.name, original_size=list(im.size)))
    if max(im.size) > 2048:
        ratio = 2048 / max(im.size)
        im.scale(round(im.size[0] * ratio), round(im.size[1] * ratio))
    # Pack only the downscaled review textures into the saved candidate.
    im.pack()
material_tuning = {}
for mat in bpy.data.materials:
    if not mat.use_nodes or not mat.name.startswith('Pine'):
        continue
    hsv = next((n for n in mat.node_tree.nodes if n.type == 'HUE_SAT'), None)
    if hsv:
        original = float(hsv.inputs['Value'].default_value)
        hsv.inputs['Value'].default_value = .62 if ('Bark' in mat.name or 'Cap' in mat.name) else .95
        material_tuning[mat.name] = dict(source_value=original, review_value=float(hsv.inputs['Value'].default_value))
    # Supplied cap texture is gloss, while Blender expects roughness.
    if 'Cap' in mat.name:
        node = next(n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and 'Gloss' in n.image.name)
        shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        inv = mat.node_tree.nodes.new('ShaderNodeMath')
        inv.name = 'Gloss_to_Roughness'
        inv.operation = 'SUBTRACT'
        inv.inputs[0].default_value = 1.
        mat.node_tree.links.new(node.outputs['Color'], inv.inputs[1])
        mat.node_tree.links.new(inv.outputs[0], shader.inputs['Roughness'])
parent_name='Pine' if args.variant==1 else f'Pine{args.variant}'
source_meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent and o.parent.name == parent_name]
assert len(source_meshes) == 6
parts = []
for obj in source_meshes:
    mesh = obj.data.copy()
    mesh.transform(obj.matrix_world)
    parts.append((obj.name, mesh, [s.material for s in obj.material_slots]))
for obj in list(bpy.data.objects):
    bpy.data.objects.remove(obj, do_unlink=True)

# Identify the root on the actual bark surface rather than the source parent pivot.
bark = next(mesh for name, mesh, mats in parts if name.endswith('_Bark'))
points = np.array([tuple(v.co) for v in bark.vertices])
bottom = float(points[:, 2].min())
root_points = points[points[:, 2] < bottom + .005]
root = np.array([np.median(root_points[:, 0]), np.median(root_points[:, 1]), bottom])
all_points = np.concatenate([np.array([tuple(v.co) for v in mesh.vertices]) for _, mesh, _ in parts])
height = float(all_points[:, 2].max() - bottom)
full_height = 6.6

STAGES = {
    'sapling': dict(height=.38, width=.42, crown_start=.18, wind=.075),
    'young': dict(height=.60, width=.62, crown_start=.23, wind=.085),
    'medium': dict(height=.80, width=.82, crown_start=.28, wind=.095),
    'mature': dict(height=1., width=1., crown_start=.33, wind=.105),
}
if args.pilot:
    STAGES = {'mature': STAGES['mature']}
stage_objects = {}
measurements = {}
for stage, cfg in STAGES.items():
    collection = bpy.data.collections.new('PINE_' + stage.upper())
    sc.collection.children.link(collection)
    anchor = bpy.data.objects.new(stage + '_ROOT_GROUND', None)
    anchor['role'] = 'fixed root; wind does not translate this anchor'
    collection.objects.link(anchor)
    objects = []
    stage_min, stage_max = [], []
    root_drift, tip_excursion = 0., 0.
    for name, source_mesh, materials in parts:
        mesh = source_mesh.copy()
        coords = np.array([tuple(v.co) for v in mesh.vertices]) - root
        normalized_z = coords[:, 2] / height
        # Juvenile crown starts lower relative to the tree's height. This is a
        # continuous mesh deformation, not an extra overlapping trunk/crown.
        source_crown_start = .33
        z = np.where(normalized_z < source_crown_start,
                     normalized_z * cfg['crown_start'] / source_crown_start,
                     cfg['crown_start'] + (normalized_z - source_crown_start) *
                     (1 - cfg['crown_start']) / (1 - source_crown_start))
        coords[:, :2] *= full_height / height * cfg['width']
        coords[:, 2] = z * full_height * cfg['height']
        mesh.vertices.foreach_set('co', coords.astype(np.float32).ravel())
        mesh.update()
        role = 'TRUNK_BRANCHES' if name.endswith('_Bark') else ('BRANCH_CAPS' if name.endswith('_Cap') else 'LEAVES_' + name[-2:])
        obj = bpy.data.objects.new(stage + '_' + role, mesh)
        collection.objects.link(obj)
        obj.parent = anchor
        obj['role'] = role
        obj['source_object'] = name
        obj['growth_stage'] = stage
        objects.append(obj)
        # Shallow hierarchical approximation: increasing trunk bend above the
        # pinned base, plus a much smaller branch-tip vertical response.
        basis = obj.shape_key_add(name='Basis')
        sway = obj.shape_key_add(name='WIND_EXCURSION')
        normalized = coords[:, 2] / (full_height * cfg['height'])
        weight = np.clip((normalized - .10) / .90, 0, 1) ** 2
        moved = coords.copy()
        moved[:, 0] += cfg['wind'] * weight
        moved[:, 1] += cfg['wind'] * .35 * weight
        # All connected bark/cap/leaf parts use the same continuous field to
        # retain attachment. No independently shaking leaf-card vertices.
        moved[:, 2] -= cfg['wind'] * .045 * weight
        sway.data.foreach_set('co', moved.astype(np.float32).ravel())
        sway.slider_min = -1.
        sway.slider_max = 1.
        sway.value = -.6
        sway.keyframe_insert('value', frame=1)
        sway.value = .6
        sway.keyframe_insert('value', frame=25)
        action = mesh.shape_keys.animation_data.action
        action.name = stage + '_' + role + '_NATIVE_WIND_25_POSES'
        for fc in action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
        fixed = normalized <= .10
        if fixed.any():
            root_drift = max(root_drift, float(np.linalg.norm(moved[fixed]-coords[fixed], axis=1).max()))
        tip_excursion = max(tip_excursion, float(np.linalg.norm(moved-coords, axis=1).max() * 1.2))
        stage_min.append(coords.min(axis=0))
        stage_max.append(coords.max(axis=0))
    stage_objects[stage] = objects
    measurements[stage] = dict(bounds_min=np.min(stage_min,axis=0).tolist(),
                               bounds_max=np.max(stage_max,axis=0).tolist(),
                               pinned_lower_10_percent_max_drift_m=root_drift,
                               full_excursion_max_m=tip_excursion,
                               mesh_objects=len(objects),
                               polygons=sum(len(o.data.polygons) for o in objects))

world = bpy.data.worlds.new('Mediterranean_sky')
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs[0].default_value = (.62, .68, .78, 1)
bg.inputs[1].default_value = 1.4
sun = bpy.data.lights.new('SUN_screen_upper_left', 'SUN')
sun.energy = .9
sun.angle = math.radians(4)
so = bpy.data.objects.new(sun.name, sun)
sc.collection.objects.link(so)
so.rotation_euler = (math.radians(40), 0, math.radians(-72))
cam = bpy.data.cameras.new('TREE_REVIEW_CAMERA')
cam.type = 'ORTHO'
cam.ortho_scale = 8.1
cam.clip_start = .01
cam.clip_end = 200
co = bpy.data.objects.new(cam.name, cam)
sc.collection.objects.link(co)
sc.camera = co
target = Vector((0, 0, 3.2))
co.rotation_euler = (math.radians(60), 0, math.radians(45))
co.location = target + co.rotation_euler.to_quaternion() @ Vector((0, 0, 25))
sc.render.resolution_x = 640
sc.render.resolution_y = 720
sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = 0
sc.view_settings.gamma = 1
sc.render.fps = 20
sc.frame_start, sc.frame_end = 1, 25
sc.frame_set(13)
for stage, objects in stage_objects.items():
    for obj in objects:
        obj.hide_render = stage != 'mature'
        obj.hide_set(stage != 'mature')

material_graphs = {}
for mat in bpy.data.materials:
    if not mat.use_nodes or not mat.name.startswith('Pine'):
        continue
    material_graphs[mat.name] = [f'{l.from_node.name}.{l.from_socket.name} -> {l.to_node.name}.{l.to_socket.name}' for l in mat.node_tree.links]
report = dict(source=str(SOURCE), source_sha256=SOURCE_HASH, selected_source=f'Pine{args.variant} / Pine 0{args.variant}_*',
              status='candidate awaiting visual review; not deployed', stages=STAGES,
              measurements=measurements, source_root=root.tolist(), source_height=height,
              full_height_world_m=full_height, images=image_report, materials=material_graphs, material_tuning=material_tuning,
              wind='25 linear excursion poses; normal/gust playback comes from native_tables.json',
              review_timing='100 ms per native playback step for review only; engine duration unmeasured',
              camera=dict(type='ORTHO', elevation_deg=30, azimuth_deg=45, scale=cam.ortho_scale),
              protected='Downloaded model and maps unchanged; no game files touched')
(OUT / 'manifest.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / ('pine_pilot.blend' if args.pilot else 'pine_growth_wind.blend')), compress=True)
sc.render.filepath = str(OUT / 'mature_material_check.png')
if not args.no_render:bpy.ops.render.render(write_still=True)
print('PINE_CANDIDATE_READY', OUT, flush=True)
