import importlib.util,unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('gate',Path(__file__).resolve().parents[2]/'tools/diagnostics/check_boar_r6_session.py')
gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)
HASH='a'*64
def row(body):return f'BZSTAT schema=1 plugin=LandscapeAnimals version=0.2.4 dll_sha256={HASH} tick=10 utc=2026-10-13T00:00:00Z {body}'
START='\n'.join([row('kind=registry writer=BoarNativeController key=boar'),row('kind=profile key=boar carrier=87 variant=2')])
class Gate(unittest.TestCase):
    def test_old_ready_is_not_evidence(self):self.assertEqual(gate.check('ANIMALS_READY',HASH,{'startup'})['state'],'FAIL')
    def test_startup_only(self):self.assertEqual(gate.check(START,HASH,{'startup'})['state'],'PASS')
    def test_group_missing(self):self.assertEqual(gate.check(START,HASH,{'group'})['state'],'FAIL')
    def test_same_unit_not_group(self):self.assertEqual(gate.check(START+'\n'+row('kind=sight key=boar stage=contact id=1 pack=101')+'\n'+row('kind=sight key=boar stage=group_target id=1 pack=101'),HASH,{'group'})['state'],'FAIL')
    def test_different_group_not_proof(self):self.assertEqual(gate.check(START+'\n'+row('kind=sight key=boar stage=contact id=1 pack=101')+'\n'+row('kind=sight key=boar stage=group_target id=2 pack=102'),HASH,{'group'})['state'],'FAIL')
    def test_group_fixture(self):self.assertEqual(gate.check(START+'\n'+row('kind=sight key=boar stage=contact id=1 pack=101')+'\n'+row('kind=sight key=boar stage=group_target id=2 pack=101'),HASH,{'group'})['state'],'PASS')
    def test_fault(self):self.assertEqual(gate.check(START+'\n'+row('kind=fault key=boar state=degraded'),HASH,{'startup'})['state'],'FAIL')
    def test_foreign_dll(self):self.assertEqual(gate.check(START,'b'*64,{'startup'})['state'],'FAIL')
    def test_duplicate(self):self.assertEqual(gate.check(START+'\n'+row('kind=sight key=boar key=animals'),HASH,{'startup'})['state'],'FAIL')
if __name__=='__main__':unittest.main()
