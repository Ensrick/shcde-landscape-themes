"""Emulate shipped x64 cell-acceptance code in Unicorn; never load or launch SHCDE.

Fixture only: no native brush-size approximation. Starts after the game's native
footprint iterator supplies one cell; exercises its actual acceptance branches,
stores and observer sites. External refresh/random helpers are stubbed.
"""
from pathlib import Path
import hashlib,json,re,struct,sys
from unicorn import Uc,UC_ARCH_X86,UC_MODE_64,UC_HOOK_CODE
from unicorn.x86_const import *
ROOT=Path(__file__).resolve().parents[1];data=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(data).hexdigest()=='fbcb93195fc7efca9bdac5204852efdd76f9818f59a6711750d77c9cef2831e2'
pe=struct.unpack_from('<I',data,0x3c)[0];count=struct.unpack_from('<H',data,pe+6)[0];opt=struct.unpack_from('<H',data,pe+20)[0]
BASE=struct.unpack_from('<Q',data,pe+48)[0]
sections=[struct.unpack_from('<IIII',data,pe+24+opt+i*40+8) for i in range(count)]
def raw(rva,length):
    return next(data[start+rva-va:start+rva-va+length] for _,va,size,start in sections if va<=rva<va+size)
source=(ROOT/'runtime/releases/mixed_palettes_r3/src/TerrainPlacementObserver.cs').read_text()
ZERO=int(re.search(r'ZeroPaintRva = (0x[0-9a-f]+)',source)[1],16)
for name,rva in [('ZeroPaintBytes',ZERO),('RefreshBytes',0xd90d0)]:
    expected=bytes(int(x,16) for x in re.findall(r'0x([0-9a-f]+)',re.search(name+r' = \{([^}]+)',source)[1]))
    assert raw(rva,len(expected))==expected,(name,raw(rva,len(expected)).hex(),expected.hex())
MANAGER=0x300000000;STACK=0x400000000;CELL=123;Y=300
uc=Uc(UC_ARCH_X86,UC_MODE_64)
uc.mem_map(BASE+0x70000,0x1000);uc.mem_write(BASE+0x70000,raw(0x70000,0x1000))
uc.mem_map(BASE+0x7a000,0x2000);uc.mem_write(BASE+0x7a000,raw(0x7a000,0x2000))
for rva in (0xd9000,0x64000,0x61000):uc.mem_map(BASE+rva,0x1000)
for rva in (0xd90d0,0x64a50,0x61ed0):uc.mem_write(BASE+rva,b'\xc3')
uc.mem_map(BASE+0x4ddd000,0x1000)
uc.mem_map(MANAGER,0x2050000);uc.mem_map(STACK,0x2000)
seen=[]
def on_code(cpu,address,size,unused):
    if address in (BASE+0x70952,BASE+0x7b007):cpu.emu_stop()
    elif address==BASE+ZERO and cpu.reg_read(UC_X86_REG_R13)==0:
        seen.append((cpu.reg_read(UC_X86_REG_R12),cpu.reg_read(UC_X86_REG_RBP)))
    elif address==BASE+0xd90d0:
        seen.append((cpu.reg_read(UC_X86_REG_EDX),cpu.reg_read(UC_X86_REG_R8D)))
uc.hook_add(UC_HOOK_CODE,on_code)
results=[]
def fixture(name,kind,prop=0,flags=0x8000,unit=0,vegetation=0,expected=True,clear=False,old_type=0):
    seen.clear();rsp=STACK+0x800
    for reg in (UC_X86_REG_RAX,UC_X86_REG_RBX,UC_X86_REG_RCX,UC_X86_REG_RDX,UC_X86_REG_RSI,UC_X86_REG_RDI,UC_X86_REG_RBP,UC_X86_REG_R8,UC_X86_REG_R9,UC_X86_REG_R12,UC_X86_REG_R13,UC_X86_REG_R14,UC_X86_REG_R15):uc.reg_write(reg,0)
    uc.reg_write(UC_X86_REG_RDI,MANAGER);uc.reg_write(UC_X86_REG_RSP,rsp);uc.reg_write(UC_X86_REG_RBP,CELL)
    uc.reg_write(UC_X86_REG_R12,Y);uc.reg_write(UC_X86_REG_R13,BASE if clear else prop);uc.reg_write(UC_X86_REG_R15,kind)
    uc.mem_write(rsp+0x88,struct.pack('<I',CELL));uc.mem_write(rsp+0x90,struct.pack('<I',Y));uc.mem_write(rsp+0xc8,b'\0')
    for off,value in [(0x898400+CELL*4,struct.pack('<I',flags)),(0xb0bca0+CELL*2,struct.pack('<H',unit)),(0xa6f260+CELL*2,struct.pack('<H',vegetation)),(0x9d2500+CELL,bytes([old_type])),(0xd7e5a0+CELL,b'\x08'),(0xdccac0+CELL,b'\x08'),(0x204e818,b'\0')]:uc.mem_write(MANAGER+off,value)
    uc.emu_start(BASE+(0x7aedf if clear else 0x70105),BASE+0x7b060,count=2000)
    assert bool(seen)==expected,(name,seen)
    assert all(pair==(Y,CELL) for pair in seen),(name,seen)
    stored=uc.mem_read(MANAGER+0x9d2500+CELL,1)[0]
    if expected and not clear and kind in (1,2,16,32,64,128):assert stored==kind,(name,stored)
    results.append({'case':name,'accepted':expected,'observedCenters':seen,'storedType':stored});print('PASS',name)
for kind in (1,2,16,32,64,128):fixture('property-zero surface '+str(kind),kind)
for kind in (1,2,16,32,64,128):fixture('same-type repaint '+str(kind),kind,old_type=kind)
for name,flags in [('building',0x8400),('wall',0x8100),('sea',1),('map edge',0x10)]:fixture('reject '+name,1,flags=flags,expected=False)
fixture('reject unit occupancy',1,unit=5,expected=False)
fixture('reject vegetation occupancy',1,vegetation=5,expected=False)
fixture('nonzero stone resource',0,prop=0x20000)
fixture('cleanup/earth accepted',0,clear=True)
fixture('cleanup refuses tree',0,flags=0x9000,clear=True,expected=False)
fixture('cleanup refuses wall',0,flags=0x8100,clear=True,expected=False)
out=ROOT/'work/placement_contract_r3';out.mkdir(parents=True,exist_ok=True)
(out/'emulator_checks.json').write_text(json.dumps({'state':'offline emulated cell kernels; actual process remains untested','cases':results},indent=2)+'\n')
print('NATIVE_CELL_TESTS_OK',len(results))
