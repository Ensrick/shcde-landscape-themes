"""Headless material/light comparison only. Never saves scenes or installs art."""
from pathlib import Path
import bpy
import hashlib, json, math, sys
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
raw_args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
stronger = '--stronger' in raw_args
OUT = ROOT / ('review/foliage_r4b' if stronger else 'review/foliage_r4')
OUT.mkdir(parents=True, exist_ok=True)
trees = [a for a in raw_args if a != '--stronger'] or ['pine02', 'cypress01', 'cypress03']
recipe = {'roughness_min': .18, 'roughness_max': .36, 'roughness_default': .28,
          'specular': .6, 'coat': .25, 'coat_roughness': .2,
          'sun_energy': 1.8, 'fill_energy': 450, 'fill_size': 9}
if stronger:
    recipe.update(roughness_min=.16, roughness_max=.32, roughness_default=.24,
                  specular=.7, coat=.35, coat_roughness=.17, sun_energy=3.6, fill_energy=700)
records = {}
for tree in trees:
    source = ROOT / f'candidates/forest_r3/{tree}/lifecycle.blend'
    manifest = json.loads(source.with_name('manifest.json').read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == manifest['scene_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    sc = bpy.context.scene
    for obj in bpy.data.objects:
        if obj.type == 'MESH':
            visible = obj.get('growth_stage') == 'mature' and obj.get('tree_mode') == 'standing'
            obj.hide_render = not visible
            obj.hide_set(not visible)
    sc.frame_set(13)
    sc.render.engine = 'CYCLES'
    sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
    sc.render.use_persistent_data = True
    sc.cycles.samples = 48; sc.cycles.use_animated_seed = False; sc.cycles.seed = 0
    sc.cycles.use_denoising = True
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for device_type in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = device_type; prefs.get_devices()
            if any(d.type == device_type for d in prefs.devices):
                for d in prefs.devices: d.use = d.type == device_type
                sc.cycles.device = 'GPU'
                if device_type == 'OPTIX': sc.cycles.denoiser = 'OPTIX'
                break
        except Exception: pass
    sc.render.resolution_x = 512; sc.render.resolution_y = 600; sc.render.resolution_percentage = 100
    sc.camera.data.type = 'ORTHO'; sc.camera.data.sensor_fit = 'HORIZONTAL'
    sc.camera.data.ortho_scale = 512 / (2048 / 45.25)
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.use_nodes = False
    lights_before = {o.name: {'energy': o.data.energy, 'type': o.data.type} for o in bpy.data.objects if o.type == 'LIGHT'}
    for version in ('current', 'proposed'):
        if version == 'proposed':
            for mat in bpy.data.materials:
                if not mat.use_nodes or 'WITHERED' in mat.name or not ('Leaf' in mat.name or 'FOLIAGE' in mat.name): continue
                nodes = mat.node_tree.nodes
                for shader in [n for n in nodes if n.type == 'BSDF_PRINCIPLED']:
                    remap = nodes.get('R3_leaf_roughness')
                    if remap:
                        remap.inputs['To Min'].default_value = recipe['roughness_min']
                        remap.inputs['To Max'].default_value = recipe['roughness_max']
                    else: shader.inputs['Roughness'].default_value = recipe['roughness_default']
                    shader.inputs['Specular IOR Level'].default_value = recipe['specular']
                    shader.inputs['Coat Weight'].default_value = recipe['coat']
                    shader.inputs['Coat Roughness'].default_value = recipe['coat_roughness']
            for obj in bpy.data.objects:
                if obj.type == 'LIGHT' and obj.data.type == 'SUN': obj.data.energy = recipe['sun_energy']
            light = bpy.data.lights.new('R4_soft_front_fill', 'AREA')
            light.energy = recipe['fill_energy']; light.shape = 'DISK'; light.size = recipe['fill_size']
            obj = bpy.data.objects.new(light.name, light); sc.collection.objects.link(obj)
            obj.location = (7, -9, 12)
            obj.rotation_euler = (Vector((0, 0, 4)) - obj.location).to_track_quat('-Z', 'Y').to_euler()
        for azimuth in (45, 225):
            sc.camera.rotation_euler = (math.radians(60), 0, math.radians(azimuth))
            sc.camera.location = Vector((0, 0, 4)) + sc.camera.rotation_euler.to_quaternion() @ Vector((0, 0, 35))
            sc.render.filepath = str(OUT/f'{tree}_{version}_a{azimuth}.png')
            bpy.ops.render.render(write_still=True)
        print('FOLIAGE_R4_PREVIEW', tree, version, flush=True)
    records[tree] = {'source': str(source), 'sha256': manifest['scene_sha256'],
                     'uniform_size_factor_from_r2': manifest['uniform_size_factor_from_r2'], 'lights_before': lights_before}
    assert hashlib.sha256(source.read_bytes()).hexdigest() == manifest['scene_sha256']
(OUT/'render_recipe.json').write_text(json.dumps({'installed': False, 'recipe': recipe, 'sources': records,
    'scale_pixels_per_blender_unit': 2048/45.25, 'elevation_degrees': 30,
    'azimuths': [45,225], 'pose':13, 'source_scenes_modified':False},indent=2))
