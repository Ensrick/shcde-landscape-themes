"""Headless Cycles: complete missing Oasis sizes using frozen R6 art settings."""
from pathlib import Path
import random,sys
ROOT=Path(__file__).resolve().parents[1]

def adapt_driver(code):
    old="""        patch=(row['offset']-88)//16
        rr,cc=scope['piece_order'](4)[(row['offset']-88)%16]
        tile_roots=[(i,a-cc,b-rr) for i,(a,b) in enumerate(patches[patch]) if int(a)==cc and int(b)==rr]
"""
    new="""        off=row['offset']
        if off>=52:
            n=3;pattern=(off-52)//9;rr,cc=scope['piece_order'](3)[(off-52)%9]
        elif off>=36:
            n=2;pattern=(off-36)//4;rr,cc=scope['piece_order'](2)[(off-36)%4]
        else:
            n=1;pattern=off;rr=cc=0
        tile_roots=roots_for_patch(n,pattern,rr,cc)
"""
    assert old in code;code=code.replace(old,new)
    extra="""
def roots_for_patch(n,pattern,rr,cc):
    rand=random.Random(90270+pattern);points=[]
    for index in range(6*n*n):
        candidates=[(rand.uniform(0,n),rand.uniform(0,n)) for _ in range(32)]
        def distance(point):
            return min((min(abs(point[0]-a),n-abs(point[0]-a))**2+min(abs(point[1]-b),n-abs(point[1]-b))**2 for a,b in points),default=1.)
        points.append(max(candidates,key=distance))
    return [(i,a-cc,b-rr) for i,(a,b) in enumerate(points) if int(a)==cc and int(b)==rr]
"""
    code=code.replace('placements=[]',extra+'\nplacements=[]')
    return code

source=ROOT/'tools/preview_grass_additions_r5.py'
code=source.read_text()
for old,new in (('grass_additions_r5','oasis_all_sizes_r7'),('range(192)','range(96)'),("'clumps_per_patch':192","'clumps_per_patch':96")):
    assert old in code;code=code.replace(old,new)
code=code.replace("exec(compile(code,str(source),'exec'))","exec(compile(adapt_driver(code),str(source),'exec'))")
exec(compile(code,str(source),'exec'))
