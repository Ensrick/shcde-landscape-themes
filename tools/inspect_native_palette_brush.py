"""Read-only disassembly evidence to identify the exact editor brush footprint.

No native code is loaded/executed or patched. Address data is local research only.
"""
from pathlib import Path
import sys,struct,re,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'work/native_brush_audit/deps'))
from capstone import Cs,CS_ARCH_X86,CS_MODE_64
source=Path(sys.argv[1]);data=source.read_bytes();pe=struct.unpack_from('<I',data,0x3c)[0];count=struct.unpack_from('<H',data,pe+6)[0]
size=struct.unpack_from('<H',data,pe+20)[0];base=struct.unpack_from('<Q',data,pe+48)[0]
sections=[struct.unpack_from('<IIII',data,pe+24+size+i*40+8) for i in range(count)]
pattern='48 89 5C 24 ?? 44 89 4C 24 ?? 44 89 44 24 ?? 89 54 24 ?? 55 56 57 41 54 41 55 41 56 41 57 48 83 EC ?? 4D 63 E1'
regex=b''.join(b'.' if s=='??' else re.escape(bytes([int(s,16)])) for s in pattern.split());hits=list(re.finditer(regex,data,re.DOTALL));assert len(hits)==1,len(hits)
offset=hits[0].start();va=base+next(offset-raw+virtual for _,virtual,rawsize,raw in sections if raw<=offset<raw+rawsize)
lines=[f'native_sha256={hashlib.sha256(data).hexdigest()}\nbrush={hex(va)}']
for i in Cs(CS_ARCH_X86,CS_MODE_64).disasm(data[offset:offset+3500],va):
    lines.append(f'{i.address:x} {i.mnemonic:8} {i.op_str}')
    if i.mnemonic=='ret':break
out=ROOT/'work/native_brush_audit/brush.txt';out.parent.mkdir(parents=True,exist_ok=True);out.write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
