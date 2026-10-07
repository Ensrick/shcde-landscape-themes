"""Original varied low limestone: haphazard layout and independent surface phases."""
from pathlib import Path
import importlib.util,math,random
import bpy,bmesh
from mathutils import Matrix,Vector

DETAIL=Path(__file__).with_name('mediterranean_surface_detail_r2.py')
spec=importlib.util.spec_from_file_location('mediterranean_surface_r2',DETAIL)
detail=importlib.util.module_from_spec(spec)
spec.loader.exec_module(detail)


def create_stones(scene,seed=26090624,count=992):
    collection=bpy.data.collections.new('R2 haphazard embedded Mediterranean limestone')
    scene.collection.children.link(collection)
    collection.hide_render=True
    material,material_record=detail.limestone_material()
    meshes=[]
    for variant in range(48):
        rng=random.Random(26090680+variant)
        bm=bmesh.new()
        bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1.)
        horizontal=rng.uniform(.55,1.2)
        vertical=rng.uniform(.38,.74)
        for v in bm.verts:
            p=v.co.copy()
            radius=1.+.16*math.sin(p.x*3.+variant)+.17*math.cos(p.y*4.-variant)+rng.uniform(-.14,.14)
            v.co=Vector((p.x*radius,p.y*radius*horizontal,p.z*radius*vertical))
            # A broad off-centre cut face produces real angular chips, not round identical pebbles.
            if variant%3==0:
                v.co.x=min(v.co.x,.48)
            if variant%4==0:
                v.co.z=min(v.co.z,.32)
        mesh=bpy.data.meshes.new(f'R2 limestone shape {variant:02d}')
        bm.to_mesh(mesh)
        bm.free()
        lo=[min(v.co[a] for v in mesh.vertices) for a in range(3)]
        hi=[max(v.co[a] for v in mesh.vertices) for a in range(3)]
        width=max(hi[0]-lo[0],hi[1]-lo[1])
        for v in mesh.vertices:
            v.co=Vector(((v.co.x-(lo[0]+hi[0])*.5)/width,
                         (v.co.y-(lo[1]+hi[1])*.5)/width,(v.co.z-lo[2])/width))
        mesh.materials.append(material)
        meshes.append(mesh)
    rng=random.Random(seed)
    centres=[(rng.uniform(0,16),rng.uniform(0,16),rng.uniform(.18,.85)) for _ in range(52)]
    positions,objects,placements=[],[],[]
    if count==992:
        sizes=[(.32,.62,'larger',.13)]*16+[(.14,.32,'medium',.075)]*200+[(.035,.16,'small',.045)]*776
    else:
        assert count==192
        sizes=[(.045,.085,'small',.035)]*128+[(.085,.15,'medium',.050)]*48+[(.15,.23,'larger',.065)]*16
    # Large pieces first; sizes within each tier are broad and continuous.
    for index,(low,high,category,cap) in enumerate(sizes):
        size=rng.uniform(low,high)
        angle=rng.uniform(0,math.tau)
        yscale=rng.uniform(.60,1.15)
        zscale=rng.uniform(.52,.95)
        radius=.5*size*max(1.,yscale)
        grouped=rng.random()<.55
        for attempt in range(2048):
            if grouped:
                ax,by,sigma=rng.choice(centres)
                a,b=(ax+rng.gauss(0,sigma))%16,(by+rng.gauss(0,sigma))%16
            else:
                a,b=rng.uniform(0,16),rng.uniform(0,16)
            clearance=min((math.hypot(min(abs(a-x),16-abs(a-x)),min(abs(b-y),16-abs(b-y)))-radius-r
                           for x,y,r in positions),default=16.)
            if clearance>.004:
                break
        else:
            raise AssertionError(('Cannot place non-overlapping stone',index))
        positions.append((a,b,radius))
        variant=rng.randrange(len(meshes))
        mesh=meshes[variant]
        top=max(v.co.z for v in mesh.vertices)*size*zscale
        exposed=min(cap,top*rng.uniform(.40,.72))
        burial=exposed-top
        root=Vector((a-4,4-b,burial))
        matrix=Matrix.Translation(root) @ Matrix.Rotation(angle,4,'Z') @ Matrix.Diagonal((size,size*yscale,size*zscale,1.))
        obj=bpy.data.objects.new(f'R2 limestone root {index:04d}',mesh)
        collection.objects.link(obj)
        obj.matrix_world=matrix
        objects.append(obj)
        placements.append({'index':index,'variant':variant,'root':list(root),'size_metres':size,
            'axis_scale_multipliers':[1.,yscale,zscale],'size_category':category,'grouped':grouped,
            'above_ground_height_metres':exposed,'periodic_clearance_metres':clearance,
            'matrix_world':[list(row) for row in matrix]})
    record={'provenance':'Original project geometry and procedural material by Astra (ChatGPT Codex)',
        'third_party_source':None,'authoring_source':'tools/create_mediterranean_stones_rocky_r2.py',
        'seed':seed,'field_root_count':count,'shape_variants':48,'material':material_record,
        'period_metres':16,'tile_inset':False,'placements':placements,
        'layout':'Accept first random valid location; 55% clustered around 52 random centres, 45% uniform; no best-candidate regular spacing',
        'cluster_centres':centres,'size_mix':{c:sum(p['size_category']==c for p in placements) for c in ('small','medium','larger')},
        'size_metres_range':[min(p['size_metres'] for p in placements),max(p['size_metres'] for p in placements)],
        'height_caps_metres':{c:max(cap for low,high,category,cap in sizes if category==c) for c in ('small','medium','larger')}}
    return collection,objects,record
