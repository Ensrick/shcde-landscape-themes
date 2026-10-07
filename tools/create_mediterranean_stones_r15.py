"""Append varied pebbles without changing a single approved R14 placement."""
from pathlib import Path
import importlib.util, math, random
import bpy
from mathutils import Matrix, Vector

REFERENCE = Path(__file__).with_name('create_mediterranean_stones_r14.py')
spec = importlib.util.spec_from_file_location('approved_r14_stones', REFERENCE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


def create_stones(scene, seed=26090612, count=64):
    assert count == 64, 'The approved prefix must remain 64 stones'
    collection, objects, record = base.create_stones(scene, seed=seed, count=count)
    meshes = [objects[i].data for i in range(5)]
    prefix = list(record['placements'])
    positions = [(p['root'][0]+4, 4-p['root'][1], p['size_metres']) for p in prefix]
    rng = random.Random(seed+15000)
    added_sizes = ([(.045,.085,'small')]*64 + [(.085,.15,'medium')]*48 + [(.15,.23,'larger')]*16)
    rng.shuffle(added_sizes)
    for offset, (low, high, category) in enumerate(added_sizes):
        size, angle = rng.uniform(low,high), rng.uniform(0,math.tau)
        options = []
        grouped = offset % 3 == 0
        for _ in range(32):
            if grouped:
                ax, by, _ = positions[rng.randrange(64)]
                radius, theta = rng.uniform(.25,.9), rng.uniform(0,math.tau)
                point = ((ax+radius*math.cos(theta))%16, (by+radius*math.sin(theta))%16)
            else:
                point = (rng.uniform(0,16),rng.uniform(0,16))
            clearance = min(math.hypot(min(abs(point[0]-a),16-abs(point[0]-a)),
                                       min(abs(point[1]-b),16-abs(point[1]-b)))
                            -.5*(width+size) for a,b,width in positions)
            options.append((clearance,point))
        clearance, (a,b) = max(options)
        assert clearance > .03, 'New stone would overlap an existing footprint'
        positions.append((a,b,size))
        index = 64+offset
        variant = index % 5
        top = max(v.co.z for v in meshes[variant].vertices)*size*.70
        burial = min(-.20*size, .035-top)
        root = Vector((a-4,4-b,burial))
        matrix = Matrix.Translation(root) @ Matrix.Rotation(angle,4,'Z') @ Matrix.Diagonal((size,size,size*.70,1.))
        obj = bpy.data.objects.new(f'Additional limestone root {index:03d}',meshes[variant])
        collection.objects.link(obj)
        obj.matrix_world = matrix
        objects.append(obj)
        record['placements'].append({'index':index,'variant':variant,'root':list(root),
            'size_metres':size,'above_ground_height_metres':top+burial,
            'size_category':category,'near_original_group':grouped,
            'matrix_world':[list(row) for row in matrix]})
    assert record['placements'][:64] == prefix
    record.update(field_root_count=192,average_roots_per_square_metre=.75,
        size_metres_range=[.045,.23],preserved_prefix_count=64,added_count=128,
        append_seed=seed+15000,added_size_mix={'small':64,'medium':48,'larger':16},
        added_width_ranges={'small':[.045,.085],'medium':[.085,.15],'larger':[.15,.23]},
        added_height_cap_metres=.035,
        append_layout='Every third addition near an original pebble; periodic candidates with footprint clearance',
        authoring_source='tools/create_mediterranean_stones_r15.py',
        reference_source='tools/create_mediterranean_stones_r14.py')
    return collection,objects,record
