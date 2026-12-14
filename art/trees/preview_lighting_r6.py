"""Lighting-only previews from preserved R3 scenes. Headless, CPU, no installation.

--contrast renders the R7 contrast candidate; approved R6 previews stay intact.
"""
from pathlib import Path
import hashlib, json, math, sys
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
raw_args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
contrast = '--contrast' in raw_args
OUT = ROOT/('work/landscape_tone_r7/trees' if contrast else 'work/landscape_tone_r6/trees')
OUT.mkdir(parents=True, exist_ok=True)
trees = [a for a in raw_args if a != '--contrast'] or ['pine02', 'cypress01', 'cypress03']
recipe = {'sun_energy':2.7, 'world_strength_multiplier':1.5,
          'fills':[{'name':'soft_front', 'position':[7,-9,12], 'energy':700, 'size':9},
                   {'name':'soft_rear', 'position':[-7,9,10], 'energy':350, 'size':10}],
          'materials_unchanged':True, 'fixed_world_lights':True}
if contrast:
    # Less uniform fill, more directional illumination: preserve the approved
    # brightness while separating lit needles/leaves from sheltered foliage.
    recipe.update(sun_energy=5.5, world_strength_multiplier=1.05,
        fills=[{'name':'soft_front','position':[7,-9,12],'energy':650,'size':9},
               {'name':'soft_rear','position':[-7,9,10],'energy':100,'size':10}])
    # The uncorrected ratio gave 12-14% more relative contrast but darkened the
    # pine by 6%. Lift all actual lights equally to recover the approved level.
    recipe['brightness_compensation'] = 1.16
    recipe['sun_energy'] *= recipe['brightness_compensation']
    recipe['world_strength_multiplier'] *= recipe['brightness_compensation']
    for fill in recipe['fills']: fill['energy'] *= recipe['brightness_compensation']
records = {}

def material_digest():
    data = []
    for mat in bpy.data.materials:
        if not mat.use_nodes: continue
        nodes = []
        for n in mat.node_tree.nodes:
            inputs = []
            for socket in n.inputs:
                if hasattr(socket, 'default_value'):
                    value = socket.default_value
                    try: value = list(value)
                    except TypeError: pass
                    inputs.append((socket.name, value))
            nodes.append((n.name, n.bl_idname, inputs))
        links = [(l.from_node.name,l.from_socket.name,l.to_node.name,l.to_socket.name) for l in mat.node_tree.links]
        data.append((mat.name,nodes,links))
    return hashlib.sha256(json.dumps(data, sort_keys=True, default=str).encode()).hexdigest()

for tree in trees:
    source = HERE/f'candidates/forest_r3/{tree}/lifecycle.blend'
    manifest = json.loads(source.with_name('manifest.json').read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == manifest['scene_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    sc = bpy.context.scene
    for obj in bpy.data.objects:
        if obj.type == 'MESH':
            obj.hide_render = not (obj.get('growth_stage') == 'mature' and obj.get('tree_mode') == 'standing')
            obj.hide_set(obj.hide_render)
    sc.frame_set(13)
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
    sc.render.use_persistent_data = True
    sc.cycles.samples = 32; sc.cycles.use_animated_seed = False; sc.cycles.seed = 0
    sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.render.resolution_x = 512; sc.render.resolution_y = 600; sc.render.resolution_percentage = 100
    sc.camera.data.type = 'ORTHO'; sc.camera.data.sensor_fit = 'HORIZONTAL'
    sc.camera.data.ortho_scale = 512 / (2048 / 45.25)
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.use_nodes = False
    digest = material_digest()
    before = {'lights':{o.name:{'energy':o.data.energy,'type':o.data.type} for o in bpy.data.objects if o.type=='LIGHT'},
              'world_strengths':{n.name:n.inputs['Strength'].default_value for n in sc.world.node_tree.nodes if n.type=='BACKGROUND'}}
    for version in (('proposed',) if contrast else ('current','proposed')):
        if version == 'proposed':
            for obj in bpy.data.objects:
                if obj.type == 'LIGHT' and obj.data.type == 'SUN': obj.data.energy = recipe['sun_energy']
            for node in sc.world.node_tree.nodes:
                if node.type == 'BACKGROUND': node.inputs['Strength'].default_value *= recipe['world_strength_multiplier']
            for spec in recipe['fills']:
                light = bpy.data.lights.new(('R7_' if contrast else 'R6_')+spec['name'], 'AREA')
                light.energy = spec['energy']; light.shape = 'DISK'; light.size = spec['size']
                obj = bpy.data.objects.new(light.name, light); sc.collection.objects.link(obj)
                obj.location = spec['position']
                obj.rotation_euler = (Vector((0,0,4))-obj.location).to_track_quat('-Z','Y').to_euler()
        for azimuth in (45,225):
            sc.camera.rotation_euler = (math.radians(60),0,math.radians(azimuth))
            sc.camera.location = Vector((0,0,4))+sc.camera.rotation_euler.to_quaternion()@Vector((0,0,35))
            sc.render.filepath = str(OUT/f'{tree}_{version}_a{azimuth}.png')
            bpy.ops.render.render(write_still=True)
        assert material_digest() == digest, 'Lighting preview changed a material'
        print('R7_PREVIEW' if contrast else 'R6_PREVIEW',tree,version,flush=True)
    assert hashlib.sha256(source.read_bytes()).hexdigest() == manifest['scene_sha256']
    records[tree] = {'source':str(source),'source_sha256':manifest['scene_sha256'],
                     'material_sha256_unchanged':digest,'before':before,
                     'pine_size_factor':manifest['uniform_size_factor_from_r2']}
    (OUT/'recipe.json').write_text(json.dumps({'preview_only':True,'round':'contrast_r7' if contrast else 'brightness_r6','recipe':recipe,'sources':records,
        'angles':[45,225], 'native_pixel_scale':2048/45.25,'elevation':30,'frame':13},indent=2))
