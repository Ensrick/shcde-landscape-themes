"""Source-linked facing/PPU regression: old camera expression must fail first."""
from pathlib import Path
import argparse,ast,json,math,re

ROOT=Path(__file__).resolve().parents[1]

def azimuth(path,facing):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    nodes=[n for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='az' for t in n.targets)]
    assert len(nodes)==1
    return eval(compile(ast.Expression(nodes[0].value),str(path),'eval'),{'facing':facing})

def turn(path,facing):
    tree=ast.parse(path.read_text(encoding='utf-8'));node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='native_turn')
    env={'math':math};exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),env)
    return math.degrees(env['native_turn'](facing))

def projected_forward(camera_azimuth):
    angle=math.radians(camera_azimuth)
    return [-math.sin(angle),math.cos(angle)*.5]

def main():
    p=argparse.ArgumentParser();p.add_argument('--baseline',action='store_true');p.add_argument('--ppu-only',action='store_true');p.add_argument('--out',type=Path);a=p.parse_args()
    vectors=[];checks=0
    for d in ([] if a.ppu_only else range(8)):
        angle=azimuth(ROOT/'tools/animal_export_r2_render.py',d) if a.baseline else -turn(ROOT/'tools/animal_visual_r4_render.py',d)
        actual=projected_forward(angle);expected=projected_forward(225+45*d);vectors.append({'facing':d,'actual':actual,'expected':expected})
        if max(abs(x-y) for x,y in zip(actual,expected))>1e-8:
            print('ANIMAL_VISUAL_FAILED NATIVE_FACING_HANDEDNESS facing='+str(d));return 42
        checks+=1
    path=ROOT/('runtime/releases/animals_r2/src/AnimalArt.cs' if a.baseline else 'runtime/releases/animals_r4/src/AnimalArt.cs')
    source=path.read_text();ppu=re.findall(r'new Vector2\(frame.PivotX, frame.PivotY\),\s*(\d+),\s*0, SpriteMeshType.FullRect',source)
    assert len(ppu)==1
    if ppu!=['64']:print('ANIMAL_VISUAL_FAILED NATIVE_PPU');return 43
    checks+=1
    for key,expected in [('samples',64),('filter_width',.75),('denoise',False)]:
        data=json.loads((ROOT/'art/animals/visual_r4/inputs.json').read_bytes());assert data['config']['render'][key]==expected;checks+=1
    assert 'texture.filterMode = FilterMode.Point' in source;checks+=1
    old=(ROOT/'runtime/releases/animals_r2/src/AnimalArt.cs').read_text()
    assert source==old.replace('new Vector2(frame.PivotX, frame.PivotY), 100,','new Vector2(frame.PivotX, frame.PivotY), 64,');checks+=1
    result={'checks':checks,'vectors':vectors,'ppu':64,'boundary':'actual source camera/turn expression and Sprite.Create literal; no real Unity/native playback'}
    if a.out:a.out.write_text(json.dumps(result,indent=2)+'\n')
    print('ANIMAL_VISUAL_OK',checks);return 0

if __name__=='__main__':raise SystemExit(main())
