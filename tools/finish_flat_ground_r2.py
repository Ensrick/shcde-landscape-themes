"""Finish and inspect isolated flat-ground review, never install."""
from pathlib import Path
import json, shutil
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'work/custom_ground_flat_r2'
original=ROOT/'tools/finish_custom_grass_review.py'
code=original.read_text(encoding='utf-8')
code=code.replace('custom_grass_sparse_r1','custom_ground_flat_r2')
code=code.replace('Custom Earth — installed / shorter, spaced grass tufts','Custom Earth — installed / FLAT surface-scattered grass')
code=code.replace('Raised singles — native-size sprites, enlarged 3× for review','Single frames — FLAT ground, enlarged 3× for review')
code=code.replace('Byzantine Short Sparse Grass R1','Byzantine Flat Sparse Ground R2')
code=code.replace("'prototype_inventory.json'","'source_objects.json'")
code=code.replace("p['blade_height_pixels']","p['height_px']")
# Correct the left-hand label: those installed singles are the rejected domes.
code=code.replace("'Single frames — FLAT ground, enlarged 3× for review'", "('Installed single frames — raised' if not after else 'New single frames — FLAT surface')")
exec(compile(code,str(original),'exec'),{'__file__':str(original),'__name__':'flat_ground_finisher'})
recipe=json.loads((OUT/'recipe.json').read_text())
assert len(recipe['ground_checks'])==152
assert all(g['vertices']==4 and g['z_min']==g['z_max']==0 for g in recipe['ground_checks'])
assert len(recipe['placements'])>=152*3
assert all(abs(p['root_z']-.001)<1e-6 for p in recipe['placements'])
assert any(p['source'].startswith('grass_medium_02') for p in recipe['placements'])
checks=json.loads((OUT/'checks.json').read_text())
checks.update(flat_plane_frames=152,maximum_ground_vertex_height=0,
              grass_bending=False,grass_nonuniform_scaling=False,
              sources_used=sorted(set(p['source'] for p in recipe['placements'])),
              placement_count=len(recipe['placements']))
(OUT/'checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
dest=Path.home()/'Downloads/Byzantine Flat Sparse Ground R2'
shutil.copy2(OUT/'checks.json',dest/'checks.json')
print('FLAT_CHECKS '+json.dumps({k:checks[k] for k in ('frames','flat_plane_frames','maximum_ground_vertex_height','placement_count','coverage_min','coverage_mean','coverage_max')}))
