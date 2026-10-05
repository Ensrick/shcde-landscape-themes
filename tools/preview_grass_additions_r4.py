"""Fivefold blade height and stronger material contrast over a fixed flat base."""
from pathlib import Path
import json,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'tools/preview_grass_additions_r1.py'
code=source.read_text(encoding='utf-8')
for old,new in (
    ('work/grass_additions_r1','work/grass_additions_r4'),
    ('enumerate(zip(protos,meshes))','enumerate(list(zip(protos,meshes))*3)'),
    ('height=.07 if k==1 else .13','height=.14 if k%4==1 else .27'),
    ('scale=min(1.10,height/native_h)','scale=min(2.40,height/native_h)'),
    ("local=Matrix.Rotation(angle,4,'Z')@Matrix.Scale(scale,4)","local=Matrix.Rotation(angle,4,'Z')@Matrix.Diagonal((1.,1.,5.,1.))@Matrix.Scale(scale,4)"),
    ("'height_px':native_h*scale*scope['ZPX']","'height_px':5*native_h*scale*scope['ZPX']"),
    ('angle=rng.uniform(0,2*math.pi);radius=.085','angle=rng.uniform(0,2*math.pi);radius=.11'),
    ("'clumps_per_tile':4", "'clumps_per_tile':12"),
    ("'nonuniform_scale':False", "'nonuniform_scale':True"),
    ('for i,(position,colour) in enumerate(zip((0.,.16,.50,.80),palette)):',
     "for i,(position,colour) in enumerate(zip((0.,.16,.50,.80),palette)):\n                mid=palette[1];colour=[max(0.,min(255.,m+(c-m)*1.65)) for c,m in zip(colour,mid)]"),
):
    assert old in code,old;code=code.replace(old,new)
exec(compile(code,str(source),'exec'))
path=ROOT/'work/grass_additions_r4'/('calibration_render_recipe.json' if '--calibrate' in sys.argv else 'render_recipe.json')
recipe=json.loads(path.read_text());recipe['source_hashes'][str(source.relative_to(ROOT))]=hashlib.sha256(source.read_bytes()).hexdigest()
recipe.update(blade_height_multiplier_vs_r3=5.,upright_target_metres=1.35,low_target_metres=.70,
              material_palette_contrast=1.65,top_padding_pixels=64,ground_geometry_unchanged=True)
path.write_text(json.dumps(recipe,indent=2),encoding='utf-8')
