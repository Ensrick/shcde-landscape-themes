"""Inspect Rocky/Earth against unchanged R15 ground; measure real rendered layers."""
from pathlib import Path
import hashlib, json, os, shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from check_asset_provenance import check

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/mediterranean_rocky_r1'
BASE=ROOT/'work/mediterranean_grass_r15'
summary=json.loads((OUT/'manifest.json').read_text())
baseline=json.loads((BASE/'manifest.json').read_text())
checks={'state':'PROPOSED','installed':False,'native_tile_export':False,'families':{}}
fonts=Path(os.environ.get('WINDIR','/'))/'Fonts'
def font(size,bold=False):
    p=fonts/('segoeuib.ttf' if bold else 'segoeui.ttf')
    return ImageFont.truetype(str(p),size) if p.exists() else ImageFont.load_default(size=size)
board=Image.new('RGB',(1060,732),'#716956')
d=ImageDraw.Draw(board)
d.text((16,10),'Sunny Mediterranean ground: Earth and Rocky',font=font(25,True),fill='white')
d.text((16,44),'Common soil, light and grass materials. Preview only.',font=font(18),fill='white')
control_base=np.array(Image.open(BASE/'soil_control.png').convert('RGB'),dtype=int)
for col,key in enumerate(('earth','rocky')):
    mp=ROOT/summary['manifests'][key]
    m=json.loads(mp.read_text())
    provenance=check(m)
    image=Image.open(OUT/f'{key}_render.png').convert('RGB')
    assert image.size==(2048,1024)
    native=image.resize((512,256),Image.Resampling.LANCZOS)
    native.save(OUT/f'{key}_native.png')
    alpha=np.array(Image.open(OUT/f'{key}_grass.png').getchannel('A'),dtype=float)/255.
    coverage=float(alpha.mean())
    target=.05 if key=='earth' else .10
    assert abs(coverage-target)<.006,(key,coverage)
    control=np.array(Image.open(OUT/f'{key}_soil_control.png').convert('RGB'),dtype=int)
    delta=np.abs(control-control_base)
    assert delta.max()<=1 and delta.mean()<.1,(key,delta.max(),delta.mean())
    assert m['lighting']==baseline['lighting']
    assert m['camera']==baseline['camera']
    assert m['flat_ground_z']==0
    assert m['grass_material']==baseline['grass_material']
    assert m['dry_clumps']['palette_srgb']==baseline['dry_clumps']['palette_srgb']
    count=m['families'][key]['field_root_count']
    heights=[p['height_native_px'] for p in m['placements'][:count]]
    checks['families'][key]={'grass_alpha_cover':coverage,'target':target,
        'selected_root_count':count,'height_native_px_range':[min(heights),max(heights)],
        'soil_control_max_delta':int(delta.max()),'soil_control_mean_delta':float(delta.mean()),
        'same_light_camera_grass_shader':True,'provenance':provenance}
    x=16+524*col
    d.text((x,80),f'{key.title()} - {coverage:.1%} grass',font=font(21,True),fill='white')
    board.paste(native,(x,112))
    detail=image.crop((768,384,1280,688))
    detail.save(OUT/f'{key}_detail.png')
    d.text((x,379),'Source detail - same render, no recolouring',font=font(18),fill='white')
    board.paste(detail,(x,412))
    if key=='rocky':
        stones=m['stones']
        assert stones['field_root_count']==992
        assert stones['added_size_mix']=={'small':768,'medium':24,'larger':8}
        heights=[p['above_ground_height_metres'] for p in stones['placements']]
        assert 0<min(heights) and max(heights)<=.07501
        visible=np.array(Image.open(OUT/'rocky_stones_visible.png').getchannel('A'),dtype=float)
        isolated=np.array(Image.open(OUT/'rocky_stones_isolated.png').getchannel('A'),dtype=float)
        footprint=isolated>64
        fraction=float(np.minimum(visible,isolated)[footprint].sum()/isolated[footprint].sum())
        assert 0<fraction<1
        stone_cover=float(isolated.mean()/255.)
        assert stone_cover>.02,'Rocky field is not visibly more stony than grassy baselines'
        checks['stones']={'root_count':992,'larger_added_count':8,'isolated_alpha_cover':stone_cover,
            'grass_occluded_fraction':1-fraction,'exposed_height_range_metres':[min(heights),max(heights)],
            'same_material_as_r15':stones['material']==baseline['stones']['scrub']['material'],
            'all_colour_art_rendered_together_in_3d':True}
        assert checks['stones']['same_material_as_r15']
board.save(OUT/'earth_rocky_preview.png')
comparison=Image.new('RGB',(1584,716),'#716956')
d=ImageDraw.Draw(comparison)
d.text((16,10),'Shared sunny soil - full terrain family comparison',font=font(25,True),fill='white')
d.text((16,44),'Earth and Rocky are new; Thin, Thick and Oasis are unchanged R15 previews.',font=font(18),fill='white')
for i,(key,label,folder) in enumerate((('earth','Earth - 5%',OUT),('rocky','Rocky - 10%',OUT),
        ('scrub','Thin - 30%',BASE),('thick_scrub','Thick - 60%',BASE),('oasis','Oasis - 90%',BASE))):
    x,y=16+(i%3)*524,80+(i//3)*312
    d.text((x,y),label,font=font(21,True),fill='white')
    source=folder/f'{key}_native.png'
    comparison.paste(Image.open(source).convert('RGB'),(x,y+32))
    if folder==BASE:
        checks.setdefault('untouched_r15_images',{})[key]=hashlib.sha256(source.read_bytes()).hexdigest()
comparison.save(OUT/'all_terrain_comparison.png')
summary['preview_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.glob('*.png')}
summary['review_script']={'path':Path(__file__).relative_to(ROOT).as_posix(),
    'sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(OUT/'manifest.json').write_text(json.dumps(summary,indent=2)+'\n')
(OUT/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
target=Path.home()/'Downloads/Byzantine Mediterranean Rocky R1'
target.mkdir(parents=True,exist_ok=True)
for p in OUT.iterdir():
    if p.is_file():shutil.copy2(p,target/p.name)
for key in ('earth','rocky'):
    shutil.copy2(ROOT/summary['manifests'][key],target/f'{key}_source_manifest.json')
print(json.dumps(checks,indent=2))
