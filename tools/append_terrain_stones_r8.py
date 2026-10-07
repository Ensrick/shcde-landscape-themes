"""Append irregular embedded stones; preserve the entire existing R6 layout."""
from pathlib import Path
import math
import random

import bpy
from mathutils import Matrix, Vector


def append_stones(collection, objects, record, family):
    # Run before the inherited1.25 geometry scale. Existing objects stay intact.
    addition = {'scrub': 256, 'thick_scrub': 448}.get(family, 0)
    if not addition:
        return
    rng = random.Random(26090780 + (1 if family == 'thick_scrub' else 0))
    meshes = list(dict.fromkeys(obj.data for obj in objects))
    occupied = []
    for p in record['placements']:
        x, y, _ = p['root']
        radius = .5 * p['size_metres'] * max(1., p['axis_scale_multipliers'][1])
        occupied.append((x+4, 4-y, radius))
    clusters = [(rng.uniform(0, 16), rng.uniform(0, 16), rng.uniform(.22, .70)) for _ in range(37)]
    start = len(objects)
    for j in range(addition):
        # A few visible medium fragments among many small chips, all very low.
        category = 'larger' if j % 19 == 0 else 'medium' if j % 4 == 0 else 'small'
        low, high, cap = {'small': (.055, .12, .038), 'medium': (.12, .24, .055),
                          'larger': (.24, .34, .070)}[category]
        size = rng.uniform(low, high)
        angle = rng.uniform(0, math.tau)
        yscale, zscale = rng.uniform(.60, 1.15), rng.uniform(.52, .95)
        radius = .5*size*max(1., yscale)
        grouped = rng.random() < .52
        for attempt in range(2048):
            if grouped:
                x, y, sigma = rng.choice(clusters)
                a, b = (x+rng.gauss(0, sigma)) % 16, (y+rng.gauss(0, sigma)) % 16
            else:
                a, b = rng.uniform(0, 16), rng.uniform(0, 16)
            clearance = min(math.hypot(min(abs(a-x), 16-abs(a-x)), min(abs(b-y), 16-abs(b-y)))
                            -radius-r for x, y, r in occupied)
            if clearance > .004:
                break
        else:
            raise AssertionError(('R8 stone placement failed', family, j))
        occupied.append((a, b, radius))
        mesh = rng.choice(meshes)
        top = max(v.co.z for v in mesh.vertices)*size*zscale
        exposed = min(cap, top*rng.uniform(.40, .72))
        root = Vector((a-4, 4-b, exposed-top))
        matrix = Matrix.Translation(root) @ Matrix.Rotation(angle, 4, 'Z') @ Matrix.Diagonal((size, size*yscale, size*zscale, 1.))
        index = start+j
        obj = bpy.data.objects.new(f'R8 added limestone root {index:04d}', mesh)
        collection.objects.link(obj)
        obj.matrix_world = matrix
        objects.append(obj)
        variant = int(mesh.name.rsplit(' ', 1)[-1])
        record['placements'].append(dict(index=index, variant=variant, root=list(root), size_metres=size,
            axis_scale_multipliers=[1., yscale, zscale], size_category=category, grouped=grouped,
            above_ground_height_metres=exposed, periodic_clearance_metres=clearance,
            matrix_world=[list(row) for row in matrix]))
    record['field_root_count'] = len(objects)
    record['size_mix'] = {c: sum(p['size_category'] == c for p in record['placements']) for c in ('small', 'medium', 'larger')}
    record['size_metres_range'] = [min(p['size_metres'] for p in record['placements']), max(p['size_metres'] for p in record['placements'])]
    record['height_caps_metres'] = {c: max(p['above_ground_height_metres'] for p in record['placements'] if p['size_category'] == c) for c in ('small', 'medium', 'larger')}
    record['r8_additions'] = dict(authoring_source=Path(__file__).name, original_prefix_count=start,
        added_count=addition, seed=26090780+(1 if family == 'thick_scrub' else 0),
        base_geometry_unchanged=True, reused_original_shapes=True, cluster_centres=clusters,
        burial='40-72% of shape height exposed, low category caps; terrain supplies grass occlusion',
        min_pre_scale_clearance_metres=min(p['periodic_clearance_metres'] for p in record['placements'][start:]))
