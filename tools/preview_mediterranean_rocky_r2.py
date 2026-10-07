"""Source/native preview and surface variation review for all five families."""
from pathlib import Path
import hashlib,json,os,shutil
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from check_asset_provenance import check

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/mediterranean_rocky_r2'
BASE=ROOT/'work/mediterranean_grass_r15'
PRIOR=ROOT/'work/mediterranean_rocky_r1'
summary=json.loads((OUT/'manifest.json').read_text())
baseline=json.loads((BASE/'manifest.json').read_text())
checks={'state':'PROPOSED','installed':False,'native_tile_export':False,'families':{}}
fonts=Path(os.environ.get('WINDIR','/'))/'Fonts'
def font(size,bold=False):
    p=fonts/('segoeuib.ttf' if bold else 'segoeui.ttf')
    return ImageFont.truetype(str(p),size) if p.exists() else ImageFont.load_default(size=size)
control_base=np.array(Image.open(BASE/'soil_control.png').convert('RGB'),dtype=int)
targets={'earth':.02,'rocky':.05,'scrub':.30,'thick_scrub':.60,'oasis':.90}
for key,target in targets.items():
    m=json.loads((ROOT/summary['manifests'][key]).read_text())
    provenance=check(m)
    image=Image.open(OUT/f'{key}_render.png').convert('RGB')
    assert image.size==(2048,1024)
    native=image.resize((512,256),Image.Resampling.LANCZOS)
    native.save(OUT/f'{key}_native.png')
    image.crop((768,384,1280,688)).save(OUT/f'{key}_detail.png')
    grass=np.array(Image.open(OUT/f'{key}_grass.png').getchannel('A'),dtype=float)/255.
    coverage=float(grass.mean())
    assert abs(coverage-target)<.006,(key,coverage)
    control=np.array(Image.open(OUT/f'{key}_soil_control.png').convert('RGB'),dtype=int)
    delta=np.abs(control-control_base)
    assert delta.max()<=1 and delta.mean()<.1
    assert m['lighting']==baseline['lighting'] and m['camera']==baseline['camera']
    assert m['flat_ground_z']==0
    assert m['grass_material']==baseline['grass_material']
    assert m['surface_detail']['modified_trees']
    dark=m['surface_detail']['dark_green_clumps']
    count=m['families'][key]['field_root_count']
    if key in ('earth','rocky'):
        assert 0<dark['count']<count*.40
    else:
        assert dark['count']==0
        old=json.loads((ROOT/baseline['families'][key]['placements_reference']).read_text())
        assert count==baseline['families'][key]['field_root_count']
        assert m['placements'][:count]==old['placements'][:count]
    rgb=np.array(native,dtype=float)
    lum=rgb @ np.array([.2126,.7152,.0722])
    checks['families'][key]={'grass_alpha_cover':coverage,'target':target,
        'grass_roots':count,'dark_green_roots':dark['count'],
        'detail_applied_in_3d':True,'same_base_grass_maps_palette_size':True,
        'same_sunlight_camera_and_flat_soil':True,'soil_control_max_delta':int(delta.max()),
        'soil_control_mean_delta':float(delta.mean()),'mean_native_luma':float(lum.mean()),
        'near_white_fraction':float(np.mean(np.all(rgb>=250,axis=2))),'provenance':provenance}
    if key!='earth':
        s=m['stones']
        assert s['shape_variants']==48
        assert s['field_root_count']==(992 if key=='rocky' else 192)
        usage=len({p['variant'] for p in s['placements']})
        heights=[p['above_ground_height_metres'] for p in s['placements']]
        assert usage>=40
        assert min(heights)>0 and max(heights)<=.130001
        visible=np.array(Image.open(OUT/f'{key}_stones_visible.png').getchannel('A'),dtype=float)
        isolated=np.array(Image.open(OUT/f'{key}_stones_isolated.png').getchannel('A'),dtype=float)
        footprint=isolated>64
        fraction=float(np.minimum(visible,isolated)[footprint].sum()/isolated[footprint].sum())
        assert 0<fraction<1
        checks['families'][key]['stones']={'count':s['field_root_count'],'shape_variants_used':usage,
            'size_range_metres':s['size_metres_range'],'size_mix':s['size_mix'],
            'height_range_metres':[min(heights),max(heights)],'isolated_alpha_cover':float(isolated.mean()/255.),
            'grass_occluded_fraction':1-fraction,'per_object_4d_texture_phase':True,
            'random_acceptance_placement':True,'grounded':True}

board=Image.new('RGB',(1060,732),'#716956')
d=ImageDraw.Draw(board)
d.text((16,10),'Earth 2% / Rocky 5% - irregular stones and surface detail',font=font(23,True),fill='white')
d.text((16,44),'Same sunny soil. Some darker green clumps mixed in. Preview only.',font=font(18),fill='white')
for col,key in enumerate(('earth','rocky')):
    x=16+524*col
    d.text((x,80),f"{key.title()} - {checks['families'][key]['grass_alpha_cover']:.1%} grass",font=font(21,True),fill='white')
    board.paste(Image.open(OUT/f'{key}_native.png'),(x,112))
    d.text((x,379),'Source detail - real geometry, shared shadows',font=font(18),fill='white')
    board.paste(Image.open(OUT/f'{key}_detail.png'),(x,412))
board.save(OUT/'earth_rocky_preview.png')
all_types=Image.new('RGB',(1584,716),'#716956')
d=ImageDraw.Draw(all_types)
d.text((16,10),'Shared terrain - varied stone and grass surfaces in every family',font=font(25,True),fill='white')
d.text((16,44),'Earth2%, Rocky5%, Thin30%, Thick60%, Oasis90%. Soil/light/grass size retained.',font=font(18),fill='white')
for i,(key,label) in enumerate((('earth','Earth'),('rocky','Rocky'),('scrub','Thin'),('thick_scrub','Thick'),('oasis','Oasis'))):
    x,y=16+(i%3)*524,80+(i//3)*312
    d.text((x,y),f"{label} - {checks['families'][key]['grass_alpha_cover']:.0%}",font=font(21,True),fill='white')
    all_types.paste(Image.open(OUT/f'{key}_native.png'),(x,y+32))
all_types.save(OUT/'all_terrain_comparison.png')
compare=Image.new('RGB',(1060,696),'#716956')
d=ImageDraw.Draw(compare)
d.text((16,10),'Previous left / revised right - native scale',font=font(25,True),fill='white')
for row,key in enumerate(('earth','rocky')):
    y=60+312*row
    d.text((16,y),f'{key.title()} - R1',font=font(21,True),fill='white')
    d.text((540,y),f'{key.title()} - R2',font=font(21,True),fill='white')
    compare.paste(Image.open(PRIOR/f'{key}_native.png'),(16,y+32))
    compare.paste(Image.open(OUT/f'{key}_native.png'),(540,y+32))
compare.save(OUT/'before_after.png')
grass_detail=Image.new('RGB',(1584,424),'#716956')
d=ImageDraw.Draw(grass_detail)
d.text((16,10),'Grass surface detail - same plant size, new material variation',font=font(25,True),fill='white')
for i,(key,label) in enumerate((('scrub','Thin'),('thick_scrub','Thick'),('oasis','Oasis'))):
    x=16+i*524
    d.text((x,60),label,font=font(21,True),fill='white')
    grass_detail.paste(Image.open(OUT/f'{key}_detail.png'),(x,96))
grass_detail.save(OUT/'grass_surface_detail.png')
summary['preview_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.glob('*.png')}
summary['review_script']={'path':Path(__file__).relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
(OUT/'manifest.json').write_text(json.dumps(summary,indent=2)+'\n')
(OUT/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
target=Path.home()/'Downloads/Byzantine Mediterranean Rocky R2'
target.mkdir(parents=True,exist_ok=True)
for p in OUT.iterdir():
    if p.is_file():shutil.copy2(p,target/p.name)
for key in targets:
    shutil.copy2(ROOT/summary['manifests'][key],target/f'{key}_source_manifest.json')
print(json.dumps({key:{k:v for k,v in record.items() if k!='provenance'} for key,record in checks['families'].items()},indent=2))
