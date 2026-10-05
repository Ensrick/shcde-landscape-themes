"""Sparse supplied grass meshes over native grass bases, palette on 3D materials."""
from pathlib import Path
import json,hashlib,math,random,sys
import bpy
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'work/grass_additions_r1'
reference=ROOT/'tools/render_ground.py'
scope={'__file__':str(reference),'__name__':'grass_addition_reference'}
exec(compile(reference.read_text(encoding='utf-8').rsplit('\nmain()',1)[0],str(reference),'exec'),scope)
sc,cam=scope['reset']();sc.render.image_settings.color_depth='8'
plan=json.loads((OUT/'plan.json').read_text())
calibrate='--calibrate' in sys.argv
calibration={} if calibrate else json.loads((OUT/'calibration.json').read_text())
inventory={};protos=[];source_hashes={}
for lib,names in (('grass_medium_01',('grass_medium_01_geonodes_mid_c_LOD1','grass_medium_01_geonodes_small_b_LOD1')),
                  ('grass_medium_02',('grass_medium_02_a','grass_medium_02_b'))):
    path=ROOT/f'assets_src/{lib}_4k/{lib}_4k.blend';before=set(i.name for i in bpy.data.images)
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        inventory[lib]=list(src.objects);dst.objects=list(names)
    scope['abs_images'](str(path.parent),before)
    for ob in dst.objects:
        assert ob is not None;protos.append(ob)
    source_hashes[str(path.relative_to(ROOT))]=hashlib.sha256(path.read_bytes()).hexdigest()
# These downloads contain texture preview geometry, not actual foliage meshes.
for lib in ('leafy_grass','grass_path_2'):
    path=ROOT/f'assets_src/{lib}_4k/{lib}_4k.blend'
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):inventory[lib]=list(src.objects)
(OUT/'source_inventory.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def recolour(mat,palette,gain,copies):
    def visit(tree):
        for n in list(tree.nodes):
            if n.type=='GROUP' and n.node_tree:
                source=n.node_tree
                if source.name not in copies:copies[source.name]=source.copy()
                n.node_tree=copies[source.name];visit(n.node_tree)
            if n.type not in ('BSDF_PRINCIPLED','BSDF_DIFFUSE','BSDF_TRANSLUCENT'):continue
            socket=n.inputs.get('Base Color') or n.inputs.get('Color')
            if not socket or not socket.is_linked:continue
            original=socket.links[0].from_socket
            bw=tree.nodes.new('ShaderNodeRGBToBW');ramp=tree.nodes.new('ShaderNodeValToRGB');ramp.name='Native grass palette on model'
            tree.links.new(original,bw.inputs[0]);tree.links.new(bw.outputs[0],ramp.inputs[0])
            cr=ramp.color_ramp;cr.elements.remove(cr.elements[1])
            for i,(position,colour) in enumerate(zip((0.,.16,.50,.80),palette)):
                stop=cr.elements[0] if i==0 else cr.elements.new(position)
                stop.position=position;stop.color=tuple(min(1.,linear(c/255.)*g) for c,g in zip(colour,gain))+(1.,)
            tree.links.new(ramp.outputs['Color'],socket)
    visit(mat.node_tree)
def groundcover_material(name,palette,gain):
    mat=bpy.data.materials.new(name+'_leafy_groundcover');mat.use_nodes=True;nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.95
    diff=nt.nodes.new('ShaderNodeTexImage');diff.image=bpy.data.images.load(str(ROOT/'assets_src/leafy_grass_4k/textures/leafy_grass_diff_4k.jpg'),check_existing=True)
    nt.links.new(diff.outputs['Color'],bs.inputs['Base Color'])
    recolour(mat,palette,gain,{})
    mask=nt.nodes.new('ShaderNodeTexImage');mask.image=bpy.data.images.load(str(ROOT/'assets_src/leafy_grass_4k/textures/leafy_grass_mask_4k.png'),check_existing=True);mask.image.colorspace_settings.name='Non-Color'
    remap=nt.nodes.new('ShaderNodeMapRange');remap.inputs['From Min'].default_value=.08;remap.inputs['From Max'].default_value=.45;remap.clamp=True
    nt.links.new(mask.outputs['Color'],remap.inputs['Value'])
    transparent=nt.nodes.new('ShaderNodeBsdfTransparent');mix=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(remap.outputs[0],mix.inputs[0]);nt.links.new(transparent.outputs[0],mix.inputs[1]);nt.links.new(bs.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    return mat
placements=[]
for name,family in plan['families'].items():
    mats={};groups={};meshes=[];gain=(1.,1.,1.) if calibrate else calibration[name]['linear_material_gain']
    for proto in protos:
        mesh=proto.data.copy();mesh.materials.clear()
        for original in proto.data.materials:
            if original.name not in mats:
                mat=original.copy();recolour(mat,family['palette_srgb'],gain,groups);mats[original.name]=mat
            mesh.materials.append(mats[original.name])
        meshes.append(mesh)
    cover_gain=(1.,1.,1.) if calibrate else calibration[name]['groundcover_linear_gain']
    cover_mat=groundcover_material(name,family['palette_srgb'],cover_gain)
    rows=family['rows'][:1] if calibrate else family['rows']
    for row in rows:
        sid=row['id'];h=row['size'][1];rng=random.Random(87000+row['offset']);roots=[];objects=[]
        for k,(proto,mesh) in enumerate(zip(protos,meshes)):
            bb=[Vector(p) for p in proto.bound_box];native_h=max(p.z for p in bb)-min(p.z for p in bb)
            height=.07 if k==1 else .13
            scale=min(1.10,height/native_h)*rng.uniform(.97,1.03);angle=rng.uniform(0,2*math.pi)
            local=Matrix.Rotation(angle,4,'Z')@Matrix.Scale(scale,4)@Matrix.Translation(Vector((0,0,-min(p.z for p in bb))))
            relative=[local@p for p in bb];candidates=[]
            for attempt in range(500):
                a=rng.uniform(.12,.88);b=rng.uniform(.12,.88);root=scope['tile_world'](0,0,0,0,a,b);root.z=.001
                corners=[Matrix.Translation(root)@p for p in relative]
                if min(p.x for p in corners)<.025 or max(p.x for p in corners)>.975 or min(p.y for p in corners)<-.975 or max(p.y for p in corners)>-.025:continue
                px=scope['frame_px'](corners,0,0,0,0)
                if max(y for x,y in px)>=h-1.5 or min(x for x,y in px)<1 or max(x for x,y in px)>63:continue
                distance=min(((a-aa)**2+(b-bb)**2 for aa,bb in roots),default=1.)
                candidates.append((distance,a,b,root))
                if len(candidates)==16:break
            assert candidates,'No unclipped source mesh placement'
            _,a,b,root=max(candidates,key=lambda p:p[0]);roots.append((a,b))
            ob=bpy.data.objects.new('sparse_palette_grass',mesh);sc.collection.objects.link(ob);ob.matrix_world=Matrix.Translation(root)@local;objects.append(ob)
            placements.append({'family':name,'id':sid,'source':proto.name,'root':[a,b],'height_px':native_h*scale*scope['ZPX']})
        # One small, flat textured leaf patch complements the four actual grass
        # meshes. It is explicitly a material patch, not invented foliage mesh.
        sites=[(rng.uniform(.25,.75),rng.uniform(.25,.75)) for _ in range(24)]
        a,b=max(sites,key=lambda p:min((p[0]-aa)**2+(p[1]-bb)**2 for aa,bb in roots))
        angle=rng.uniform(0,2*math.pi);radius=.085
        verts=[(0,0,0)]+[(math.cos(angle+i*math.tau/9)*radius*rng.uniform(.80,1.),math.sin(angle+i*math.tau/9)*radius*rng.uniform(.80,1.),0) for i in range(9)]
        faces=[(0,i+1,(i+1)%9+1) for i in range(9)]
        cover_mesh=bpy.data.meshes.new('flat_leafy_patch');cover_mesh.from_pydata(verts,[],faces);cover_mesh.materials.append(cover_mat)
        uv=cover_mesh.uv_layers.new()
        for loop in cover_mesh.loops:
            x,y,z=verts[loop.vertex_index];uv.data[loop.index].uv=(.5+x/(2*radius),.5+y/(2*radius))
        cover=bpy.data.objects.new('flat_leafy_groundcover',cover_mesh);sc.collection.objects.link(cover)
        cover.location=scope['tile_world'](0,0,0,0,a,b);cover.location.z=.001
        placements.append({'family':name,'id':sid,'source':'leafy_grass material on flat patch','root':[a,b],'height_px':0.,'radius_metres':radius})
        sc.render.resolution_x=64*4;sc.render.resolution_y=h*4
        up=cam.rotation_euler.to_matrix()@Vector((0,1,0));back=cam.rotation_euler.to_matrix()@Vector((0,0,1))
        cam.location=scope['tile_world'](0,0,0,0,.5,.5)+up*((h/2-16)/scope['PPU'])+back*50
        path=OUT/f'calibration/{name}.png' if calibrate else OUT/f'renders/{name}/{sid}.png';path.parent.mkdir(parents=True,exist_ok=True)
        cover.hide_render=calibrate
        sc.render.filepath=str(path);bpy.ops.render.render(write_still=True)
        if calibrate:
            for ob in objects:ob.hide_render=True
            cover.hide_render=False
            sc.render.filepath=str(OUT/f'calibration/groundcover_{name}.png');bpy.ops.render.render(write_still=True)
        for ob in objects:bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.objects.remove(cover,do_unlink=True);bpy.data.meshes.remove(cover_mesh)
    print('GRASS_ADDITION_FAMILY '+name,flush=True)
for path in (ROOT/'assets_src/leafy_grass_4k/leafy_grass_4k.blend',ROOT/'assets_src/leafy_grass_4k/textures/leafy_grass_diff_4k.jpg',ROOT/'assets_src/leafy_grass_4k/textures/leafy_grass_mask_4k.png',Path(__file__),reference,OUT/'plan.json'):
    source_hashes[str(path.relative_to(ROOT))]=hashlib.sha256(path.read_bytes()).hexdigest()
(OUT/('calibration_render_recipe.json' if calibrate else 'render_recipe.json')).write_text(json.dumps({'state':'PROPOSED','complete':True,'source_hashes':source_hashes,'placements':placements,
    'model_palette_calibration':calibration,'clumps_per_tile':4,'flat_groundcover_patches_per_tile':1,'base_plane_z':0,'nonuniform_scale':False,'installed':False},indent=2),encoding='utf-8')
print('GRASS_ADDITIONS_COMPLETE',flush=True)
