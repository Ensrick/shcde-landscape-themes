"""Read-only acquisition audit for the proposed hyena-carried boar.

This deliberately does not install a detour or authorize a boar placement. The
observed search has side effects and the contact adapter remains unresolved.
Use --native for the actual CrusaderDE.dll and --output for a new local receipt.
The decoder dependencies are the project's isolated research dependencies.
"""
from pathlib import Path
import argparse
import hashlib
import json
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
PIN = "fbcb93195fc7efca9bdac5204852efdd76f9818f59a6711750d77c9cef2831e2"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_native_hash(data):
    actual = hashlib.sha256(data).hexdigest()
    require(actual == PIN, "Changed native binary: re-audit; no offsets authorized")
    return actual


def audit(native):
    data = Path(native).read_bytes()
    digest = verify_native_hash(data)
    sys.path.insert(0, str(ROOT / "work/animal_native_logic_r1/deps"))
    import capstone
    import pefile

    pe = pefile.PE(data=data)
    image_base = pe.OPTIONAL_HEADER.ImageBase
    decoder = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    typed = struct.unpack("<Q", pe.get_data(0x321cb0 + 87 * 8, 8))[0] - image_base
    require(typed == 0x156dc0, "Changed hyena update table entry")
    functions = {}
    # Explicit ranges include the split unwind fragments of the search. A
    # single PE exception entry covers only its first fragment, not its body.
    for name, start, end in (
        ("hyena_update", 0x156dc0, 0x157801),
        ("predator_search", 0x190780, 0x190991),
        ("predator_attack_setup", 0x181240, 0x1812fd),
        ("generic_unit_update", 0x182b00, 0x184eb1),
        ("generic_melee_acquisition", 0x195170, 0x195ca1),
        ("melee_occupancy_query", 0x188a20, 0x188b35),
        ("path_setup", 0x196280, 0x19678d),
        ("melee_damage", 0x199110, 0x1999a0),
    ):
        code = pe.get_data(start, end - start)
        decoded = list(decoder.disasm(code, image_base + start))
        require(sum(i.size for i in decoded) == len(code), "Incomplete decode: " + name)
        functions[name] = {
            "start_rva": hex(start), "end_rva_exclusive": hex(end),
            "sha256": hashlib.sha256(code).hexdigest(),
            "instructions": [{"rva": hex(i.address - image_base),
                              "asm": i.mnemonic + " " + i.op_str}
                             for i in decoded],
        }
    by_rva = {row["rva"]: row["asm"] for fn in functions.values()
              for row in fn["instructions"]}
    anchors = {
        "0x156f3d": "call 0x180190780",
        "0x156f52": "call 0x180181240",
        "0x156f20": "lea edx, [r8 + 0x19]",
        "0x156f0c": "mov edx, 0x32",
        "0x156ee0": "mov edx, 0xc8",
        "0x156fc0": "mov eax, 0xcf",
        "0x157025": "cmp dword ptr [rbx + r13 + 0x9f8], eax",
        "0x157060": "call 0x180196280",
        "0x190811": "mov dword ptr [rsi + 0x14de318], r14d",
        "0x19092b": "mov word ptr [rsi + rax*2 + 0x14d94f8], di",
        "0x190933": "inc dword ptr [rsi + 0x14de318]",
        "0x19094d": "mov r14d, edi",
        "0x19096e": "mov eax, r14d",
        "0x1812b7": "mov word ptr [rcx + r9 + 0x99e], r8w",
        "0x1812c0": "mov word ptr [rcx + r9 + 0x9f6], r8w",
        "0x1812d1": "mov dword ptr [rcx + r9 + 0x9f8], eax",
        "0x1812de": "inc word ptr [rdx + r9 + 0xa0a]",
        "0x1812f0": "mov word ptr [rcx + r9 + 0x918], r10w",
        "0x184043": "call 0x180195170",
        "0x18410c": "call qword ptr [r14 + rax*8 + 0x321cb0]",
        "0x195a8a": "call 0x180188a20",
        "0x195b27": "mov word ptr [r10 + rsi + 0x996], bx",
        "0x195bef": "mov word ptr [rdi + rsi + 0x918], ax",
        "0x195c55": "call 0x180199110",
        "0x188a53": "movsx edi, word ptr [r13 + rax*2 + 0x4c559b0]",
        "0x199240": "mov dword ptr [r12 + rsi + 0xa20], r8d",
    }
    for address, expected in anchors.items():
        require(by_rva.get(address) == expected, "Changed instruction " + address)
    return {
        "state": "OBSERVED boundary only; full boar integration NOT authorized",
        "native_sha256": digest,
        "native_carrier": {"name": "CHIMP_TYPE_HYENA", "value": 87},
        "table_rva": "0x321cb0", "functions": functions,
        "verified_anchors": anchors,
        "findings": [
            "Hyena state0 directly calls autonomous native search, not player/tribe order events.",
            "Search receives25/50/200 tile-distance parameters depending on native pack state.",
            "Search resets/fills manager candidate scratch storage; returning0 alone does not undo its side effects.",
            "Attack setup sets target identity/state207 and increments the target's aggression counter.",
            "Once state207 is entered, the update validates stored target globalID then calls0x196280 toward the target's tile without re-entering attack setup.",
            "Filtering attack setup alone therefore does not bound later chase, revoke a separated contact target or expire retaliation.",
            "Generic melee acquisition0x195170 runs before the typed animal update and independently writes combat target/globalID and state106.",
            "Generic acquisition queries spatial occupancy lists through0x188a20 for the current cell and up to24 neighboring candidates; native melee reach is not proof of actual body overlap.",
            "Native melee damage0x199110 is the SE OnUnitTakeMeleeDamage detour; Post plus same-identity HP delta can verify a real hit, unlike an intended target or a Pre damage proposal.",
            "A shared type87 tribe order edit would also affect ordinary wolves/hyenas.",
            "Existing policy tests exercise a pure decision kernel, not these native production calls.",
        ],
        "unresolved": [
            "Authoritative actual body-contact/collision representation and reachability adapter.",
            "Generic update's attack/retaliation paths and all non-state0 acquisition paths.",
            "Native synchronous per-unit filtering that preserves ordinary wolves/hyenas and scratch state.",
            "Generic melee acquisition filtering and reciprocal combat-target writes on other units.",
            "Canceling an already-built native path when a permitted target ceases to qualify; rejecting a new path call alone does not prove cancellation.",
            "Bounded retaliation simulation clock, expiry, leash, save/reset and actual HP-loss attribution.",
            "Startup hook conflict refusal, coexistence and detach/rollback verification.",
        ],
        "recommendation": "Withhold boar placement until those native contracts pass. Do not substitute camel behavior or a Unity-frame target-clearing loop.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(not args.output.exists(), "Preserve previous audit; select a new output")
    result = audit(args.native)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    print(json.dumps({"native_sha256": result["native_sha256"],
                      "anchors": len(result["verified_anchors"]),
                      "boar_runtime": "UNRESOLVED; no runtime mutation"}))


if __name__ == "__main__":
    main()
