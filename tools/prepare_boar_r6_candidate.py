"""Freeze the personal boar art candidate without writing to the game."""
from pathlib import Path
import hashlib,json,shutil,argparse
ROOT=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',type=Path,required=True)
    args=parser.parse_args();work=args.work.resolve();packed=work/'packed_b'
    receipt=json.loads((packed/'export.json').read_bytes());old=ROOT/'runtime/releases/animals_r5/animals'
    assert receipt['boar_keys']==1200 and receipt['total_keys']==8992 and receipt['raw_frames']==944
    assert receipt['originalR5ExportSha256']==sha(old/'export.json')
    assert receipt['packer_sha256']==sha(ROOT/'tools/animal_boar_r6_pack.py')
    # Wrapper delegates to the frozen renderer, which records its own hash.
    assert receipt['renderer_sha256']==sha(ROOT/'tools/animal_visual_r4_render.py')
    original=(old/'frames.tsv').read_text(encoding='utf-8').splitlines()[1:]
    new=(packed/'frames.tsv').read_text(encoding='utf-8').splitlines()[1:]
    assert new[:len(original)]==original and len(original)==7792
    release=ROOT/'runtime/releases/animals_r6';out=release/'animals';out.mkdir(exist_ok=True)
    for name,digest in receipt['files_sha256'].items():
        assert sha(packed/name)==digest
        if (out/name).exists():assert sha(out/name)==digest,'never overwrite a differing candidate'
        else:shutil.copy2(packed/name,out/name)
    inherited={p.name:sha(p) for p in old.glob('*.png')};assert len(inherited)==11
    receipt['inherited_r5_atlases_sha256']=inherited
    receipt['scope']='personal local author QA only; NOT distribution cleared'
    (out/'export.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8',newline='\n')
    licence=ROOT/'art/animals/bear_boar_r1/BOAR_PERSONAL_INTAKE.json'
    provenance={
        'state':'PROPOSED; not installed; no public redistribution',
        'baseline':'animals_r5: 0.2.3, exact 11 atlas bytes inherited',
        'new_art':'2 boar pages + combined8992-key table; no existing image changes',
        'licence_evidence':str(licence.relative_to(ROOT)).replace('\\','/'),
        'licence_evidence_sha256':sha(licence),
        'licence_scope':'AnimalMesh3D personal-use statement; conflicting CC BY metadata does not clear distribution',
        'original_source_plan':'art/animals/visual_r4/source_plan.json',
        'original_source_plan_sha256':sha(ROOT/'art/animals/visual_r4/source_plan.json'),
        'recipes_sha256':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'tools/animal_boar_r6_render.py',ROOT/'tools/animal_boar_r6_pack.py')},
        'native_binary_sha256':'fbcb93195fc7efca9bdac5204852efdd76f9818f59a6711750d77c9cef2831e2',
        'raw_frames':944,'boar_native_keys':1200,'all_native_keys':8992,'ppu':80,
        'inherited_r5_atlases_sha256':inherited,
        'candidate_art_sha256':{p.name:sha(p) for p in sorted(out.iterdir())},
        'remaining':['Unity Mono producer execution','native contact/retaliation and group pursuit','native halt occupancy branch','hook teardown','same-victim arbitrary direct HP writes in callbacks','composite save snapshot coherence','author gameplay acceptance']}
    (release/'PROVENANCE.json').write_text(json.dumps(provenance,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('BOAR_R6_ART_FROZEN 1200 new keys; 7792 prior rows and11 prior atlas hashes preserved; no game writes')
if __name__=='__main__':main()
