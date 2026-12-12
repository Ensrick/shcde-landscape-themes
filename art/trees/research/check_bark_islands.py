from pathlib import Path
import bpy
import numpy as np
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(root/'candidates/pine_r2/pine_growth_wind_fall.blend'),load_ui=False,use_scripts=False)
o=bpy.data.objects['mature_TRUNK_BRANCHES'];m=o.data
parent=list(range(len(m.vertices)))
def find(x):
    while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
    return x
for e in m.edges:
    a,b=map(find,e.vertices);parent[b]=a
parts={}
for v in m.vertices:parts.setdefault(find(v.index),[]).append(tuple(v.co))
data=[]
for part in parts.values():
    a=np.array(part);data.append({'verts':len(part),'min':a.min(axis=0).tolist(),'max':a.max(axis=0).tolist()})
print('BARK_ISLANDS',len(data),sorted(data,key=lambda v:-v['verts'])[:12],flush=True)
