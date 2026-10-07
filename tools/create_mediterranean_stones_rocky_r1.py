"""Original rocky-field limestone, with small embedded stones and few larger ones."""
from pathlib import Path
import importlib.util, math, random
import bpy
from mathutils import Matrix, Vector

REFERENCE = Path(__file__).with_name('create_mediterranean_stones_r15.py')
spec = importlib.util.spec_from_file_location('approved_r15_pebbles', REFERENCE)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


def create_stones(scene, seed=26090624):
    collection, objects, record = base.create_stones(scene, seed=seed)
    meshes = [objects[i].data for i in range(5)]
    positions = [(p['root'][0]+4, 4-p['root'][1], p['size_metres']) for p in record['placements']]
    rng = random.Random(seed+16000)
    # Place the few larger objects first, while generous clearance is available.
    sizes = [( .32,.48,'larger',.075)]*8 + [(.22,.32,'medium',.050)]*24
    sizes += [(.070,.23,'small',.035)]*768
    for offset, (low,high,category,height_cap) in enumerate(sizes):
        size,angle = rng.uniform(low,high),rng.uniform(0,math.tau)
        grouped = category == 'small' and offset%3 == 0
        options=[]
        for _ in range(32):
            if grouped:
                ax,by,_ = positions[rng.randrange(len(positions))]
                radius,theta = rng.uniform(.20,.70),rng.uniform(0,math.tau)
                point=((ax+radius*math.cos(theta))%16,(by+radius*math.sin(theta))%16)
            else:
                point=(rng.uniform(0,16),rng.uniform(0,16))
            clearance=min(math.hypot(min(abs(point[0]-a),16-abs(point[0]-a)),
                                     min(abs(point[1]-b),16-abs(point[1]-b)))
                          -.5*(width+size) for a,b,width in positions)
            options.append((clearance,point))
        clearance,(a,b)=max(options)
        assert clearance > .012, ('Stone footprints overlap',offset,clearance)
        positions.append((a,b,size))
        index=len(objects)
        variant=index%5
        top=max(v.co.z for v in meshes[variant].vertices)*size*.70
        burial=min(-.20*size,height_cap-top)
        root=Vector((a-4,4-b,burial))
        matrix=Matrix.Translation(root) @ Matrix.Rotation(angle,4,'Z') @ Matrix.Diagonal((size,size,size*.70,1.))
        obj=bpy.data.objects.new(f'Rocky limestone root {index:04d}',meshes[variant])
        collection.objects.link(obj)
        obj.matrix_world=matrix
        objects.append(obj)
        record['placements'].append({'index':index,'variant':variant,'root':list(root),
            'size_metres':size,'above_ground_height_metres':top+burial,
            'size_category':category,'near_existing_group':grouped,
            'periodic_footprint_clearance_metres':clearance,
            'matrix_world':[list(row) for row in matrix]})
    record.update(field_root_count=len(objects),average_roots_per_square_metre=len(objects)/256.,
        preserved_prefix_count=192,added_count=800,append_seed=seed+16000,
        added_size_mix={'small':768,'medium':24,'larger':8},
        added_width_ranges={'small':[.070,.23],'medium':[.22,.32],'larger':[.32,.48]},
        size_metres_range=[.045,.48],height_caps_metres={'small':.035,'medium':.050,'larger':.075},
        authoring_source='tools/create_mediterranean_stones_rocky_r1.py',
        reference_source='tools/create_mediterranean_stones_r15.py',
        note='Independent rocky field; same original limestone material, no raised ground tile geometry.')
    return collection,objects,record
