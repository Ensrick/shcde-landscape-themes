"""Find close full-frame copies of SH1 rock art in the extracted Crusader terrain.

This is a source-availability audit, not a runtime mapping. Different atlas
encoding prevents exact hash matching. Require identical size/anchor/PPU, close
opaque-pixel color, and near-identical alpha silhouette before reporting a match.
No crops, recolors, source substitution, or game installation are performed.
"""
from pathlib import Path
import argparse
import json
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/legacy_terrain'

def load(game):
    inventory=json.loads((OUT/game/'inventory.json').read_text())['sprites']
    result={}
    for key,meta in inventory.items():
        group,sid=key.split('/')
        path=OUT/game/group/f'{int(sid):04}.png'
        if not path.exists(): continue
        pixels=np.asarray(Image.open(path).convert('RGBA'),dtype=np.float32)
        mask=pixels[:,:,3]>200
        if not mask.any():continue
        result[key]={'meta':meta,'pixels':pixels,'opaque':mask,
                     'mean_rgb':pixels[:,:,:3][mask].mean(axis=0)}
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write-selection',action='store_true',
                        help='Record the author-approved native-only rock sources; does not install them.')
    args=parser.parse_args()
    sources=load('crusader')
    reference=load('stronghold')
    buckets={}
    for key,item in sources.items():
        buckets.setdefault(tuple(item['meta']['size']),[]).append((key,item))
    targets={key:item for key,item in reference.items()
             if key.startswith('tile_rocks8/') or (key.startswith('tile_cliffs/') and int(key.split('/')[1])<=32)}
    rows=[]
    for key,a in targets.items():
        matches=[];m=a['meta'];p=a['pixels'];mask=a['opaque'];sil=p[:,:,3]>128
        for other,b in buckets.get(tuple(m['size']),[]):
            n=b['meta']
            if m['ppu']!=n['ppu'] or max(abs(m['pivot'][i]-n['pivot'][i]) for i in (0,1))>.0001:continue
            if np.max(np.abs(a['mean_rgb']-b['mean_rgb']))>6:continue
            q=b['pixels'];common=mask & b['opaque'];other_sil=q[:,:,3]>128
            iou=float(np.logical_and(sil,other_sil).sum()/np.logical_or(sil,other_sil).sum())
            if iou<.98 or not common.any():continue
            mae=float(np.abs(p[:,:,:3]-q[:,:,:3])[common].mean())
            alpha_mae=float(np.abs(p[:,:,3]-q[:,:,3]).mean())
            if mae<=5 and alpha_mae<=2:
                matches.append({'crusader_sprite':other,'opaque_rgb_mae':mae,'alpha_iou':iou,'alpha_mae':alpha_mae})
        matches.sort(key=lambda v:v['opaque_rgb_mae'])
        rows.append({'sh1_sprite':key,'matches':matches})
    rows.sort(key=lambda r:(r['sh1_sprite'].split('/')[0],int(r['sh1_sprite'].split('/')[1])))
    summary={g:{'references':sum(r['sh1_sprite'].startswith(g+'/') for r in rows),
                'references_with_close_full_frame_copy':sum(r['sh1_sprite'].startswith(g+'/') and bool(r['matches']) for r in rows)}
             for g in ('tile_rocks8','tile_cliffs')}
    report={'status':'availability_audit_not_runtime_validation','crusader_frames_searched':len(sources),
        'criteria':{'size_anchor_ppu_match':True,'minimum_alpha_iou':.98,'maximum_opaque_rgb_mae':5,'maximum_alpha_mae':2},
        'summary':summary,'matches':rows,
        'limitation':'No match means no close complete frame under these criteria in the extracted terrain groups; does not exclude unused atlas regions or art under unrelated names.'}
    (OUT/'retained_rock_matches.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    if args.write_selection:
        entries=[]
        for r in rows:
            if not r['matches'] or not r['sh1_sprite'].startswith('tile_rocks8/'):continue
            sid=int(r['sh1_sprite'].split('/')[1])
            match=r['matches'][0]
            group,source_id=match['crusader_sprite'].split('/')
            src=sources[match['crusader_sprite']]['meta']
            dst=sources[f'tile_rocks8/{sid}']['meta']
            assert src['ppu']==dst['ppu']
            assert max(abs(src['size'][i]*src['pivot'][i]-dst['size'][i]*dst['pivot'][i]) for i in (0,1))<.001
            entries.append({'target_group':'tile_rocks8','target_id':sid,
                'source_game':'crusader','source_group':group,'source_id':int(source_id),
                'source_size':src['size'],'source_pivot':src['pivot'],
                'source_rgba_sha256':src['rgba_sha256'],
                'reference_sh1_id':sid,'reference_opaque_rgb_mae':match['opaque_rgb_mae']})
        selection={'schema':'landscape_native_rock_selection/1','theme':'byzantine',
            'status':'native_sources_selected_not_installed','selected_on':'2026-10-03',
            'user_condition':'Use the SH1-style rocks if they exist in Crusader DE.',
            'runtime_mapping_verified':False,'native_pixels_in_recipe':False,
            'preserve_source_geometry':True,'preserve_native_gameplay':True,
            'entries':entries,'unresolved':{
                'sh1_rock_frames_without_native_match':[int(r['sh1_sprite'].split('/')[1]) for r in rows if r['sh1_sprite'].startswith('tile_rocks8/') and not r['matches']],
                'sh1_cliff_faces_without_native_match':[int(r['sh1_sprite'].split('/')[1]) for r in rows if r['sh1_sprite'].startswith('tile_cliffs/') and not r['matches']],
                'crusader_additional_rock_ids':list(range(545,741)),
                'missing_art_import_not_assumed_from_conditional_approval':True}}
        dest=ROOT/'art/terrain/rocks_selection.json'
        dest.write_text(json.dumps(selection,indent=2)+'\n',encoding='utf-8')
        print('Native source selections written:',len(entries),dest)
    print(json.dumps(summary,indent=2))
    for r in rows:
        if r['matches']: print(r['sh1_sprite'],'->',r['matches'][0]['crusader_sprite'],round(r['matches'][0]['opaque_rgb_mae'],3))

if __name__=='__main__':main()
