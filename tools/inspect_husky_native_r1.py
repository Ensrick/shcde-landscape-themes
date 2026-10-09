from pathlib import Path
import bpy,json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from check_asset_provenance import check
p=ROOT/'assets_src/animals_quaternius/Husky.fbx'
gate=check({'input_sha256':{q.relative_to(ROOT).as_posix():hashlib.sha256(q.read_bytes()).hexdigest() for q in (p,Path(__file__))}})
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(p),use_anim=True)
result={'provenance':gate,'actions':[{'name':a.name,'range':list(a.frame_range)} for a in bpy.data.actions]}
(ROOT/'work/animal_sources_r2/husky_inventory.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
print(json.dumps(result),flush=True)
