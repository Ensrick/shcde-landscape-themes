"""Execute shipped native spawn in isolated Unicorn memory; never load the game.

The native visual-setup indirect call is skipped AFTER every vegetation field is
written. Native allocation, array addressing, coordinates, ID and return execute.
No hooks, Unity, worker simulation or save-game integration are emulated.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from unicorn import Uc, UC_ARCH_X86, UC_MODE_64, UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_RCX, UC_X86_REG_RDX, UC_X86_REG_R8, UC_X86_REG_R9, UC_X86_REG_RSP, UC_X86_REG_RIP, UC_X86_REG_RAX


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--native', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    data = a.native.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    assert digest == 'fbcb93195fc7efca9bdac5204852efdd76f9818f59a6711750d77c9cef2831e2'
    pe = struct.unpack_from('<I', data, 0x3c)[0]
    count = struct.unpack_from('<H', data, pe+6)[0]
    opt = struct.unpack_from('<H', data, pe+20)[0]
    base = struct.unpack_from('<Q', data, pe+48)[0]
    size = struct.unpack_from('<I', data, pe+24+56)[0]
    sections = [struct.unpack_from('<IIII', data, pe+24+opt+i*40+8) for i in range(count)]
    u = Uc(UC_ARCH_X86, UC_MODE_64)
    u.mem_map(base, (size+4095)//4096*4096)
    for _, va, length, raw in sections:
        if length: u.mem_write(base+va, data[raw:raw+length])
    manager, stack, stop = 0x300000000, 0x400000000, 0x500000000
    u.mem_map(manager, 0xa0000)
    u.mem_map(stack, 0x2000)
    u.mem_map(stop, 0x1000)
    skipped = []
    def code(cpu, address, length, unused):
        if address == base+0x1076e7:
            skipped.append('native visual setup indirect call')
            cpu.reg_write(UC_X86_REG_RIP, base+0x1076ef)
        elif address == stop: cpu.emu_stop()
    u.hook_add(UC_HOOK_CODE, code)
    cases = []
    for slot in (1, 7, 3999):
        u.mem_write(manager, bytes(0xa0000))
        # Occupied preceding native slots force the real allocation loop to slot.
        for prior in range(1, slot):
            u.mem_write(manager+24+156*prior+0x50, struct.pack('<H', 1))
        rsp = stack+0x1000
        u.mem_write(rsp, struct.pack('<Q', stop))
        for offset, value in ((0x28, 1), (0x30, 0), (0x38, 0), (0x40, 3)):
            u.mem_write(rsp+offset, struct.pack('<Q', value))
        x, y, kind = 120+slot%7, 140+slot%5, 2
        # Real game tables are retained, except runtime-initialized row offsets
        # and global ID supplied explicitly as fixture boundaries.
        u.mem_write(base+0x402ff2c+y*12, struct.pack('<I', y*800))
        u.mem_write(base+0x3665f84, struct.pack('<I', 12345))
        for reg, value in ((UC_X86_REG_RCX, manager), (UC_X86_REG_RDX, x),
                           (UC_X86_REG_R8, y), (UC_X86_REG_R9, kind), (UC_X86_REG_RSP, rsp)):
            u.reg_write(reg, value)
        u.emu_start(base+0x107390, stop, count=100000)
        returned = u.reg_read(UC_X86_REG_RAX)
        assert returned == slot, (slot, returned)
        def snapshot(index):
            s = bytes(u.mem_read(manager+24+index*156, 156))
            return {'slot': index, 'alive': struct.unpack_from('<H', s, 0x50)[0],
                    'type': struct.unpack_from('<H', s, 0x52)[0],
                    'global': struct.unpack_from('<I', s, 0x58)[0],
                    'x': struct.unpack_from('<H', s, 0x6e)[0], 'y': struct.unpack_from('<H', s, 0x70)[0]}
        actual, previous = snapshot(slot), snapshot(slot-1)
        assert (actual['x'], actual['y'], actual['type'], actual['global']) == (x, y, kind, 12345), actual
        assert (previous['x'], previous['y']) != (x, y)
        cases.append({'returnedSlot':returned, 'actual':actual, 'preceding':previous})
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open('x', encoding='utf-8', newline='\n') as f:
        json.dump({'nativeHash':digest, 'cases':cases, 'skippedCalls':skipped,
                   'limitations':'isolated native allocation/field/return; managed detours and renderer not executed'}, f, indent=2)
        f.write('\n')
    print('NATIVE_TREE_SLOTS_OK 3')


if __name__ == '__main__': main()
