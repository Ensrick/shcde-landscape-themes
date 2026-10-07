"""Original procedural limestone geometry and shaders; no downloaded source assets."""
import math, random
import bpy, bmesh
from mathutils import Matrix, Vector

def linear_rgb(rgb):
    def channel(v):
        s = v / 255.
        return s / 12.92 if s <= .04045 else ((s + .055) / 1.055) ** 2.4
    return tuple(channel(v) for v in rgb) + (1.,)

def create_stones(scene, seed=26090612, count=64):
    collection = bpy.data.collections.new('Original sparse Mediterranean limestone')
    scene.collection.children.link(collection)
    collection.hide_render = True
    material = bpy.data.materials.new('Original limestone - textured matte warm grey')
    material.use_nodes = True
    nt = material.node_tree
    shader = nt.nodes['Principled BSDF']
    shader.inputs['Roughness'].default_value = .88
    shader.inputs['Specular IOR Level'].default_value = .17
    coordinates = nt.nodes.new('ShaderNodeTexCoord')
    colour_noise = nt.nodes.new('ShaderNodeTexNoise')
    colour_noise.inputs['Scale'].default_value = 6.
    colour_noise.inputs['Detail'].default_value = 3.
    nt.links.new(coordinates.outputs['Generated'], colour_noise.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    for i, (position, rgb) in enumerate(((.15, (94,89,77)), (.50, (137,132,113)), (.85, (172,165,145)))):
        stop = ramp.color_ramp.elements[0] if i == 0 else ramp.color_ramp.elements.new(position)
        stop.position = position
        stop.color = linear_rgb(rgb)
    nt.links.new(colour_noise.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], shader.inputs['Base Color'])
    fine = nt.nodes.new('ShaderNodeTexNoise')
    fine.inputs['Scale'].default_value = 42.
    fine.inputs['Detail'].default_value = 2.
    nt.links.new(coordinates.outputs['Generated'], fine.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .28
    bump.inputs['Distance'].default_value = .025
    nt.links.new(fine.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], shader.inputs['Normal'])
    meshes = []
    for variant in range(5):
        rng = random.Random(seed + variant)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.)
        for vertex in bm.verts:
            v = vertex.co.copy()
            radial = 1. + .18 * math.sin(v.x * 4. + variant) + .14 * math.cos(v.y * 3. - variant) + rng.uniform(-.09, .09)
            vertex.co = Vector((v.x * radial, v.y * radial * (.78 + .035 * variant), v.z * radial * (.42 + .025 * variant)))
        mesh = bpy.data.meshes.new(f'Original limestone shape {variant + 1}')
        bm.to_mesh(mesh)
        bm.free()
        mins = [min(v.co[a] for v in mesh.vertices) for a in range(3)]
        maxs = [max(v.co[a] for v in mesh.vertices) for a in range(3)]
        span = max(maxs[a] - mins[a] for a in range(3))
        for vertex in mesh.vertices:
            vertex.co = Vector(((vertex.co.x - (mins[0]+maxs[0])*.5) / span,
                                (vertex.co.y - (mins[1]+maxs[1])*.5) / span,
                                (vertex.co.z - mins[2]) / span))
        for polygon in mesh.polygons:
            polygon.use_smooth = False
        mesh.materials.append(material)
        meshes.append(mesh)
    rng = random.Random(seed)
    points, placements, objects = [], [], []
    for index in range(count):
        options = [(rng.uniform(0,16), rng.uniform(0,16)) for _ in range(16)]
        def distance(point):
            return min((min(abs(point[0]-a),16-abs(point[0]-a))**2 +
                        min(abs(point[1]-b),16-abs(point[1]-b))**2 for a,b in points), default=1.)
        a,b = max(options, key=distance)
        points.append((a,b))
        size, angle = rng.uniform(.08,.18), rng.uniform(0,math.tau)
        variant = index % len(meshes)
        root = Vector((a-4,4-b,-.20*size))
        matrix = Matrix.Translation(root) @ Matrix.Rotation(angle,4,'Z') @ Matrix.Diagonal((size,size,size*.70,1.))
        obj = bpy.data.objects.new(f'Original limestone root {index:03d}', meshes[variant])
        collection.objects.link(obj)
        obj.matrix_world = matrix
        objects.append(obj)
        placements.append({'index': index, 'variant': variant, 'root': list(root), 'size_metres': size, 'above_ground_height_metres': max(v.co.z for v in meshes[variant].vertices)*size*.70-.20*size,
                           'matrix_world': [list(row) for row in matrix]})
    record = {'provenance': 'Original project geometry and procedural material; authored by Astra (ChatGPT Codex)',
              'third_party_source': None, 'seed': seed, 'period_metres':16, 'field_root_count':count,
              'average_roots_per_square_metre': count/256., 'shape_variants':5, 'size_metres_range':[.08,.18],
              'vertical_scale_multiplier':.70,
              'surface': 'angular flat-normal faces, coherent radial perturbation plus small vertex variation',
              'ground_burial_fraction':.20, 'tile_inset':False, 'placements':placements,
              'material': {'roughness':.88, 'specular_ior':.17, 'colour_noise_scale':6., 'bump_scale':42.,
                           'bump_strength':.28, 'bump_distance':.025,
                           'palette_srgb':[[94,89,77],[137,132,113],[172,165,145]]}}
    return collection, objects, record
