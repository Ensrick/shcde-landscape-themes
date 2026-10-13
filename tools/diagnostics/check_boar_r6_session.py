"""Fail closed on missing boar runtime evidence; never game/author acceptance."""
import argparse,hashlib,json,re
from pathlib import Path

def check(text,dll_sha,required):
    rows=[];errors=[]
    for line in text.splitlines():
        if any(marker in line for marker in ('BOAR_NATIVE_FAULT','BOAR_DAMAGE_PROOF_FAULT','BOAR_METADATA_FAULT','Boar metadata refused;','Animal extension could not start;')):errors.append('explicit animal/boar fault')
        if 'BZSTAT schema=1 ' not in line or 'plugin=LandscapeAnimals ' not in line:continue
        fields=re.findall(r'\b([A-Za-z_][A-Za-z0-9_]*)=([^\s]+)',line)
        if len(dict(fields))!=len(fields):errors.append('duplicate BZSTAT key');continue
        row=dict(fields)
        if row.get('dll_sha256')!=dll_sha:continue
        if row.get('kind')=='fault' or row.get('state') in ('faulted','degraded','refused') or row.get('mismatch')=='true':errors.append('runtime fault/mismatch')
        if not re.fullmatch(r'\d+',row.get('tick','')):errors.append('missing simulation tick')
        if not row.get('utc','').endswith('Z'):errors.append('missing UTC observation')
        rows.append(row)
    if not any(r.get('kind')=='registry' and r.get('writer')=='BoarNativeController' for r in rows):errors.append('missing actual boar writer registry')
    if not any(r.get('kind')=='profile' and r.get('key')=='boar' and r.get('carrier')=='87' and r.get('variant')=='2' for r in rows):errors.append('missing actual boar profile')
    if 'draw' in required and not any(r.get('stage')=='draw' and r.get('variant')=='2' and r.get('sprite_readback')=='True' for r in rows):errors.append('missing final boar sprite readback')
    if 'group' in required:
        triggers=[r for r in rows if r.get('key')=='boar' and r.get('stage') in ('contact','damage')]
        targets=[r for r in rows if r.get('key')=='boar' and r.get('stage')=='group_target']
        if not any(any(t.get('pack')==r.get('pack') and t.get('id')!=r.get('id') for t in targets) for r in triggers):errors.append('missing different same-pack member target observation')
    if 'persistence' in required and not any(r.get('key')=='boar' and r.get('stage')=='load' and r.get('state')=='restored' for r in rows):errors.append('missing restored behavior envelope')
    return {'state':'PASS' if not errors else 'FAIL','errors':sorted(set(errors)),'matching_rows':len(rows),'required':sorted(required),'scope':'runtime evidence only; native protected scenarios and author acceptance separate'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--log',type=Path,required=True);p.add_argument('--dll-sha',required=True)
    p.add_argument('--require',action='append',choices=['startup','draw','group','persistence'],default=[]);p.add_argument('--output',type=Path)
    a=p.parse_args();digest=a.dll_sha.lower();assert re.fullmatch(r'[0-9a-f]{64}',digest)
    data=a.log.read_bytes();report=check(data.decode('utf-8',errors='replace'),digest,set(a.require)|{'startup'})
    report['log_sha256']=hashlib.sha256(data).hexdigest();report['dll_sha256']=digest
    if a.log.read_bytes()!=data:raise RuntimeError('Log changed during collection; preserve a stable copy')
    output=json.dumps(report,indent=2)+'\n'
    if a.output:a.output.write_text(output,encoding='utf-8')
    print(output,end='');raise SystemExit(0 if report['state']=='PASS' else 1)
if __name__=='__main__':main()
