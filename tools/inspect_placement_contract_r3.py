"""Read-only native evidence for per-placement terrain styles. Never loads the DLL."""
from pathlib import Path
import hashlib, json, re, struct, sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'work/native_brush_audit/deps'))
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
data = Path(sys.argv[1]).read_bytes()
pe = struct.unpack_from('<I', data, 0x3c)[0]
n, opt = struct.unpack_from('<H', data, pe+6)[0], struct.unpack_from('<H', data, pe+20)[0]
base = struct.unpack_from('<Q', data, pe+48)[0]
sections = [struct.unpack_from('<IIII', data, pe+24+opt+i*40+8) for i in range(n)]
def offset(rva):
    return next(raw+rva-va for _,va,size,raw in sections if va<=rva<va+size)
def decode(rva, length):
    return list(Cs(CS_ARCH_X86, CS_MODE_64).disasm(data[offset(rva):offset(rva)+length], base+rva))
out = ROOT/'work/placement_contract_r3'; out.mkdir(parents=True,exist_ok=True)
for rva,length,name in [(0x6fa10,1100,'none_near'),(0xd90d0,240,'enqueue'),(0x70916,100,'paint_accept')]:
    (out/(name+'.txt')).write_text('\n'.join(f'{i.address-base:x} {i.bytes.hex()} {i.mnemonic} {i.op_str}' for i in decode(rva,length)))
pattern = '4C 8B DC 45 89 43 ?? 89 54 24 ?? 48 83 EC ?? 49 89 73'
regex = b''.join(b'.' if x=='??' else re.escape(bytes([int(x,16)])) for x in pattern.split())
hits=list(re.finditer(regex,data,re.DOTALL)); assert len(hits)==1
raw=hits[0].start(); rva=next(raw-r+va for _,va,s,r in sections if r<=raw<r+s)
lines=[]
for i in decode(rva,2500):
    lines.append(f'{i.address-base:x} {i.bytes.hex()} {i.mnemonic} {i.op_str}')
    if i.mnemonic=='ret': break
(out/'none.txt').write_text('\n'.join(lines))
print('native SHA256',hashlib.sha256(data).hexdigest(),'none RVA',hex(rva))
print((out/'paint_accept.txt').read_text()); print((out/'none.txt').read_text())
