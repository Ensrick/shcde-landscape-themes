"""Read-only current game date-palm sprite counts/pivots; no Firefly pixels committed."""
import argparse,json,hashlib
from pathlib import Path
import UnityPy
p=argparse.ArgumentParser();p.add_argument('resources',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
env=UnityPy.load(str(a.resources));rows=[]
for obj in env.objects:
    if obj.type.name!='Sprite':continue
    name=obj.peek_name()
    if name and name.startswith('Tree_Oak-'):
        sprite=obj.read();rows.append({'name':name,'id':int(name.rsplit('-',1)[1]),'width':sprite.m_Rect.width,'height':sprite.m_Rect.height,'pivot':[sprite.m_Pivot.x,sprite.m_Pivot.y],'ppu':sprite.m_PixelsToUnits})
rows.sort(key=lambda r:r['id']);assert [r['id'] for r in rows]==list(range(148)),('Native group mismatch',len(rows))
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps({'gm':70,'semantic_type':2,'frames':rows,'resources_sha256':hashlib.sha256(a.resources.read_bytes()).hexdigest()},indent=2)+'\n')
print('NATIVE_DATE_PALM_CONTRACT_OK',len(rows))
