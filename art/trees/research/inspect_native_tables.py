"""Read-only tree animation table audit for the pinned local CrusaderDE.dll.

Usage: python inspect_native_tables.py DLL OUTPUT_JSON
Addresses are research evidence for this hash, never runtime patch addresses.
"""
import hashlib
import json
import struct
import sys
from pathlib import Path

source, output = map(Path, sys.argv[1:])
data = source.read_bytes()
digest = hashlib.sha256(data).hexdigest()
expected = 'fbcb93195fc7efca9bdac5204852efdd76f9818f59a6711750d77c9cef2831e2'
if digest != expected:
    raise SystemExit('Different native DLL: re-audit addresses before reading tables')
pe = struct.unpack_from('<I', data, 0x3c)[0]
count = struct.unpack_from('<H', data, pe + 6)[0]
optional_size = struct.unpack_from('<H', data, pe + 20)[0]
base = struct.unpack_from('<Q', data, pe + 48)[0]
sections = [struct.unpack_from('<IIII', data, pe + 24 + optional_size + i * 40 + 8) for i in range(count)]
def raw(address):
    rva = address - base
    return next(offset + rva - va for vs, va, size, offset in sections if va <= rva < va + size)
tables = {}
for name, address, kind, maximum in [
    ('standing_normal', 0x18031e9c0, 'b', 176),
    ('standing_gust', 0x18031ea70, 'b', 176),
    ('fall_larger', 0x18031e5f0, 'i', 124),
    ('fall_smallest', 0x18031e7e0, 'i', 120),
]:
    values = list(struct.unpack_from('<' + str(maximum) + kind, data, raw(address)))
    end = next((i for i, value in enumerate(values) if value <= 0), len(values))
    tables[name] = dict(address=hex(address), values_before_terminator=values[:end],
                        terminator=values[end] if end < len(values) else None)
report = dict(native_sha256=digest, native_base=hex(base), tables=tables,
              tree_handlers=[hex(v) for v in struct.unpack_from('<5Q', data, raw(0x18031dc70))])
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(report, indent=2), encoding='utf-8')
for name, table in tables.items():
    print(name, 'steps:', len(table['values_before_terminator']), 'sequence:', table['values_before_terminator'])
