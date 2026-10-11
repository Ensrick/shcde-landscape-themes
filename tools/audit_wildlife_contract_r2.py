"""Read native defaults and hunter selection without loading either game DLL.

These are offline observations, not runtime addresses or permission to patch.
Dependencies: pinned pefile/capstone in work/animal_native_logic_r1/deps.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "work/animal_native_logic_r1/deps"))
import pefile
import capstone


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sh1", type=Path, required=True)
    parser.add_argument("--crusader", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(not args.output.exists(), "Preserve previous evidence; choose a new output")
    previous = json.loads((ROOT / "docs/research/animal_native_logic_r1/SH1_BEAR_STATS.json").read_text(encoding="utf8"))
    evidence = previous["managed_evidence"]
    names = {
        "SH1DE": evidence["modules"]["SH1DE"]["enums"]["Enums/eChimps"],
        "SHCDE": evidence["modules"]["SE"]["enums"]["SHCDESE.Interop.eChimps"],
    }
    native = {
        "SH1DE": args.sh1 / "Stronghold 1 Definitive Edition_Data/Plugins/x86_64/StrongholdDE.dll",
        "SHCDE": args.crusader / "Stronghold Crusader Definitive Edition_Data/Plugins/x86_64/CrusaderDE.dll",
    }
    managed = {
        "SH1DE": args.sh1 / "Stronghold 1 Definitive Edition_Data/Managed/Assembly-CSharp.dll",
        "SE": args.crusader / "BepInEx/plugins/000shcdese/SHCDESE.dll",
    }
    for key, file in managed.items():
        require(sha(file.read_bytes()) == evidence["modules"][key]["sha256"], "Changed managed identity evidence: " + key)
    raw = {key: file.read_bytes() for key, file in native.items()}
    require(sha(raw["SH1DE"]) == previous["sha256"], "Changed SH1 native binary")
    require(sha(raw["SHCDE"]) == "fbcb93195fc7efca9bdac5204852efdd76f9818f59a6711750d77c9cef2831e2", "Changed Crusader native binary; re-audit")
    pe = {key: pefile.PE(data=data) for key, data in raw.items()}
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    md.detail = True
    section = next(s for s in pe["SHCDE"].sections if s.Name.rstrip(b"\0") == b".text")
    text = section.get_data()
    patterns = {
        "health": "45 8B 84 86 ?? ?? ?? ?? 85 D2",
        "arrow_damage_received": "42 8B 94 82 ?? ?? ?? ?? 48 8B 5C 24 ?? 41 83 F8 ?? 75",
        "bolt_damage_received": "42 8B 94 82 ?? ?? ?? ?? 41 83 F8",
        "melee": "45 8B BC 90 ?? ?? ?? ?? 33 DB",
        "movement_delay": "41 0F B7 84 BE ?? ?? ?? ?? 66 89 83 ?? ?? ?? ?? 66 89 83 ?? ?? ?? ?? 48 89 AB",
        "updates": "41 FF 94 C6 ?? ?? ?? ?? 8B 15",
    }
    tables = {"SH1DE": {"health": 0x380ad0, "arrow_damage_received": 0x380bf0,
                          "bolt_damage_received": 0x380d10, "melee": 0x380e30, "movement_delay": 0x380890}, "SHCDE": {}}
    reads = {}
    for key, pattern in patterns.items():
        regex = re.compile(b"".join(b"." if x == "??" else re.escape(bytes.fromhex(x)) for x in pattern.split()), re.DOTALL)
        hits = list(regex.finditer(text))
        require(len(hits) == 1, "Non-unique native table signature: " + key)
        pos = hits[0].start()
        instruction = next(md.disasm(text[pos:pos+20], section.VirtualAddress + pos))
        displacement = next(o.mem.disp for o in instruction.operands if o.type == capstone.x86.X86_OP_MEM)
        tables["SHCDE"][key] = displacement
        reads[key] = {"rva": hex(instruction.address), "instruction": instruction.mnemonic + " " + instruction.op_str}
        if key == "melee":
            # Recover from the actual PE unwind function boundary. A fixed backwards
            # byte window can begin inside an instruction and produce bogus decoding.
            function = next(e.struct for e in pe["SHCDE"].DIRECTORY_ENTRY_EXCEPTION
                            if e.struct.BeginAddress <= instruction.address < e.struct.EndAddress)
            aligned = list(md.disasm(pe["SHCDE"].get_data(function.BeginAddress,
                                function.EndAddress-function.BeginAddress), function.BeginAddress))
            prefix = [i for i in aligned if instruction.address-40 <= i.address < instruction.address]
            require(any(i.mnemonic == "imul" and i.op_str == "rdx, rcx, 0x5a" for i in prefix), "Unverified matrix stride")
    def i32(game, rva):
        return struct.unpack("<i", pe[game].get_data(rva, 4))[0]
    def stats(game, name):
        enum = names[game]
        index = enum[name]
        count = 70 if game == "SH1DE" else 90
        if game == "SH1DE":
            require(enum.get("CHIMP_NUM_TYPES") == count, "Changed SH1 declared enum extent")
            enum = {n: i for n, i in enum.items() if n != "CHIMP_NUM_TYPES"}
        require(len(enum) == count and set(enum.values()) == set(range(count)), "Unexpected enum/table extent")
        result = {key: i32(game, rva + index*4) for key, rva in tables[game].items() if key not in ("melee", "updates")}
        result.update(native_type=index,
                      melee_to_peasant=i32(game, tables[game]["melee"] + (index*count + enum["CHIMP_TYPE_PEASANT"])*4),
                      outgoing_melee={n: i32(game, tables[game]["melee"] + (index*count + i)*4) for n, i in enum.items()},
                      incoming_melee={n: i32(game, tables[game]["melee"] + (i*count + index)*4) for n, i in enum.items()})
        return result
    animals = {
        "sh1_wolf": stats("SH1DE", "CHIMP_TYPE_WOLF"),
        "sh1_bear": stats("SH1DE", "CHIMP_TYPE_BEAR"),
        "crusader_hyena": stats("SHCDE", "CHIMP_TYPE_HYENA"),
        "crusader_lion": stats("SHCDE", "CHIMP_TYPE_LION"),
    }
    # Inspect the actual hunter update and its species test/conditional carry assignment.
    hunter = struct.unpack("<Q", pe["SHCDE"].get_data(tables["SHCDE"]["updates"] + names["SHCDE"]["CHIMP_TYPE_HUNTER"]*8, 8))[0] - pe["SHCDE"].OPTIONAL_HEADER.ImageBase
    require(hunter == 0x12fc70, "Unexpected hunter implementation")
    species = list(md.disasm(pe["SHCDE"].get_data(0x13069c, 0x37), 0x13069c))
    carry = list(md.disasm(pe["SHCDE"].get_data(0x130741, 0x30), 0x130741))
    lines = [i.mnemonic + " " + i.op_str for i in species + carry]
    for line in ("cmp word ptr [rcx + r14 + 0x6e6], 0x2c", "setne bpl",
                 "mov word ptr [rdi + r14 + 0xa0c], bp", "mov eax, 0x101",
                 "mov ecx, 0x689", "cmovne eax, ecx", "mov dword ptr [rdi + r13 + 0x660], eax"):
        require(line in lines, "Changed hunter carry branch: " + line)
    require(names["SHCDE"]["CHIMP_TYPE_DEER"] == 44 and names["SHCDE"]["CHIMP_TYPE_GOAT"] == 86, "Changed native prey identities")
    # Both visual variants use the same native type in the actual animal controller.
    runtime = (ROOT / "runtime/releases/animals_r1/src/AnimalRuntime.cs").read_text(encoding="utf8")
    records = (ROOT / "runtime/releases/animals_r1/src/AnimalRecords.cs").read_text(encoding="utf8")
    require("new AnimalRecords((int)eChimps.CHIMP_TYPE_DEER," in runtime, "Deer carrier changed")
    require("if (greek && type == deer)" in records and "nextDeer ^= 1" in records, "Deer/stag variant carrier changed")
    require("(gm != 91 && gm != 222)" in runtime, "Animal hook may touch hunter artwork; re-audit")
    hunter_result = {
        "native_deer_type": 44, "native_goat_type": 86, "native_hunter_type": 6,
        "hunter_update_rva": hex(hunter), "deer_carry_image_1based": 257,
        "other_prey_carry_image_1based": 1673, "frames_per_facing": 16,
        "facings": 8, "selection": "Confirmed prey type44 -> flag0 -> frame257; non-deer prey -> flag1 -> frame1673",
        "deer_stag_integration": "Both keep type44; retain native selection, carrying, production and dropoff. No hunter hook required.",
        "instructions": [{"rva": hex(i.address), "instruction": i.mnemonic + " " + i.op_str} for i in species + carry],
        "candidate_controller_sha256": sha((ROOT / "runtime/releases/animals_r1/src/AnimalRuntime.cs").read_bytes()),
        "candidate_records_sha256": sha((ROOT / "runtime/releases/animals_r1/src/AnimalRecords.cs").read_bytes()),
    }
    props = ("health", "movement_delay", "arrow_damage_received", "bolt_damage_received", "melee_to_peasant")
    comparison = {key: {"wolf": animals["sh1_wolf"][key], "hyena": animals["crusader_hyena"][key],
                        "same": animals["sh1_wolf"][key] == animals["crusader_hyena"][key]} for key in props}
    result = {"state": "OBSERVED read-only native defaults/selection; behavior overrides not installed",
              "native_sha256": {key: sha(value) for key, value in raw.items()},
              "table_rva": {key: {k: hex(v) for k, v in value.items()} for key, value in tables.items()},
              "native_reads": reads, "animals": animals, "wolf_hyena_comparison": comparison,
              "hunter": hunter_result,
              "limits": ["Unmodified native values, not live mod-config values or DPS.",
                         "Equal scalar stats do not prove equal pack/aggro/birth behavior.",
                         "SH1 and Crusader unit numbers differ; map counterpart names, not numeric row positions.",
                         "No native AI transplant or wildlife package installation is claimed."]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
    print(json.dumps({"wolf_hyena": comparison, "hunter_carry": "Native deer/stag type44 selects deer artwork; preserve native path"}))


if __name__ == "__main__":
    main()
