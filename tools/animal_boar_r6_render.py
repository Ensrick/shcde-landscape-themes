"""Headless boar bank using the exact frozen R4 animal/troop renderer."""
from pathlib import Path
import sys, json, hashlib
import numpy as np
from mathutils import Euler
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
import animal_visual_r4_render as renderer

def main():
    args = sys.argv[sys.argv.index('--')+1:]
    inputs_path = Path(args[args.index('--inputs')+1]).resolve()
    inp = json.loads(inputs_path.read_bytes())
    plan = json.loads((ROOT/inp['plan']).read_bytes())
    first = next(j for j in plan['jobs'] if j['species']=='boar' and j['clip']=='Walk')
    renderer.read_project_helpers(ROOT.parent/inp['troop_renderer'], inp['project_inputs'][inp['troop_renderer']])
    cfg = json.loads(json.dumps(inp['config']))
    scene, turntable, camera, parts = renderer.setup_scene(first, inp, cfg, {'ortho':1.0})
    scene.frame_set(first['first']); bpy.context.view_layer.update()
    points, triangles = renderer.world_geometry(parts)
    reference_view = np.asarray(Euler((np.radians(60),0,np.radians(45))).to_matrix())
    projected = points @ reference_view
    height = float(np.ptp(projected[:,1]))
    calibration = {'ortho':height/(plan['native_heights']['boar']/128),
                   'reference_action':'Walk', 'native_height':plan['native_heights']['boar'],
                   'reference_source_sha256':first['sha256'], 'method':'R2 fixed species projection; R4 native facing render; R5 import80PPU'}
    inp['calibrations']['boar'] = calibration
    # One new owned input capsule; never modify R4 or any approved source scene.
    inputs_path.write_text(json.dumps(inp,indent=2)+'\n',encoding='utf-8')
    renderer.main()

if __name__=='__main__':main()
