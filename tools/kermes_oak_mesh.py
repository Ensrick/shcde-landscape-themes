"""Shared geometry operations. Work on copies; keep source UVs and materials."""
import bpy,bmesh
import numpy as np
def coords(items):
    a=np.empty(len(items)*3,dtype=np.float32);items.foreach_get('co',a);return a.reshape(-1,3)
def base_mesh(obj):
    mesh=obj.data.copy();temp=bpy.data.objects.new('_scratch',mesh);bpy.context.scene.collection.objects.link(temp)
    temp.shape_key_clear();mesh.vertices.foreach_set('co',coords(obj.data.shape_keys.key_blocks['Basis'].data).ravel())
    bpy.data.objects.remove(temp,do_unlink=True);return mesh
def clip(mesh,z,above,wood=None):
    bm=bmesh.new();bm.from_mesh(mesh)
    # glTF splits coincident vertices at UV/normal seams. Weld the disposable
    # cut copy so the cut edge forms a ring; loop UVs remain independent.
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-5)
    res=bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,plane_co=(0,0,z),plane_no=(0,0,1),clear_inner=above,clear_outer=not above)
    edges=[e for e in res['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
    caps=[]
    if edges and wood:
        caps=bmesh.ops.holes_fill(bm,edges=edges,sides=0).get('faces',[])
        index=len(mesh.materials);mesh.materials.append(wood)
        for f in caps:f.material_index=index;f.smooth=False
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();mesh.update();return len(caps)
def keep_rooted_stem(mesh):
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-5)
    seed=min(bm.verts,key=lambda v:v.co.z);keep={seed};pending=[seed]
    while pending:
        v=pending.pop()
        for e in v.link_edges:
            other=e.other_vert(v)
            if other not in keep:keep.add(other);pending.append(other)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in keep],context='VERTS');bm.to_mesh(mesh);bm.free();mesh.update()
def remove_upper_leaf_clusters(mesh,cut_z,roughness):
    # Remove entire connected cards/fronds rather than slicing leaf polygons
    # through a plane, which produces an artificial hedge-like end on cypresses.
    bm=bmesh.new();bm.from_mesh(mesh);seen=set();remove=[]
    import math
    for seed in bm.verts:
        if seed in seen:continue
        seen.add(seed);pending=[seed];part=[]
        while pending:
            v=pending.pop();part.append(v)
            for edge in v.link_edges:
                other=edge.other_vert(v)
                if other not in seen:seen.add(other);pending.append(other)
        x=sum(v.co.x for v in part)/len(part);y=sum(v.co.y for v in part)/len(part);z=sum(v.co.z for v in part)/len(part)
        # Stable spatial irregularity preserves a rough branching silhouette.
        threshold=cut_z+roughness*math.sin(x*13.7+y*9.2)
        if z>threshold:remove.extend(part)
    if remove:bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(mesh);bm.free();mesh.update()
def wood_material():
    m=bpy.data.materials.new('EXPOSED_WOOD');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links
    p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.82
    uv=n.new('ShaderNodeTexCoord');wave=n.new('ShaderNodeTexWave');wave.wave_type='RINGS';wave.rings_direction='Z'
    wave.inputs['Scale'].default_value=11;wave.inputs['Distortion'].default_value=.65;wave.inputs['Detail Scale'].default_value=1.7
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.2;ramp.color_ramp.elements[0].color=(.32,.16,.057,1)
    ramp.color_ramp.elements[1].position=.7;ramp.color_ramp.elements[1].color=(.62,.43,.22,1)
    l.new(uv.outputs['Object'],wave.inputs['Vector']);l.new(wave.outputs['Color'],ramp.inputs['Fac']);l.new(ramp.outputs['Color'],p.inputs['Base Color']);return m
