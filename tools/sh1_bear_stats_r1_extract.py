"""Read the audited installed SH1DE tables; never load or execute the engine DLL."""
from pathlib import Path
import argparse, hashlib, json, struct, sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'work/animal_native_logic_r1/deps'))
import pefile, capstone

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--game',type=Path,required=True)
    p.add_argument('--managed-evidence',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    dll=a.game/'Stronghold 1 Definitive Edition_Data/Plugins/x86_64/StrongholdDE.dll'
    data=dll.read_bytes(); pe=pefile.PE(data=data)
    digest=hashlib.sha256(data).hexdigest()
    evidence=json.loads(a.managed_evidence.read_text(encoding='utf-8'))
    sh1=evidence['modules']['SH1DE']
    assert sh1['enums']['Enums/eChimps']['CHIMP_TYPE_BEAR']==47
    assert sh1['enums']['Enums/eChimps']['CHIMP_TYPE_WOLF']==45
    assert sh1['enums']['Enums/GM']['GM_BODY_BEAR']==94
    # Exact audited bytes gate this version. A game update must trigger re-audit.
    assert digest==evidence['sh1_native_sha256'], 'Native binary changed since managed/native audit'
    # Capture the actual native reads that establish each table's meaning.
    md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64)
    ranges={'init':(0x117800,0x117950),'melee':(0x116b00,0x116c00),'projectile':(0x11181a,0x11186a)}
    dis={name:[{'rva':hex(i.address),'mnemonic':i.mnemonic,'operands':i.op_str} for i in md.disasm(pe.get_data(start,end-start),start)] for name,(start,end) in ranges.items()}
    txt='\n'.join(i['operands'] for rows in dis.values() for i in rows)
    for value in ('0x380ad0','0x380e30','0x380bf0','0x380d10','0x380890','0x380410'): assert value in txt
    assert any(i['mnemonic']=='imul' and i['operands']=='rcx, r8, 0x46' for i in dis['melee'])
    count=70
    def array(rva,fmt='I',n=count): return list(struct.unpack('<'+str(n)+fmt,pe.get_data(rva,n*4)))
    tables={'health':array(0x380ad0),'movement_delay':array(0x380890),'sprite_bank':array(0x380410),
        'arrow_damage_taken':array(0x380bf0,'i'),'bolt_damage_taken':array(0x380d10,'i'),'melee':array(0x380e30,'i',count*count)}
    assert tables['sprite_bank'][47]==94 and tables['sprite_bank'][45]==92
    row=tables['melee'][47*count:48*count]
    stats={'native_type':47,'health':tables['health'][47],'movement_delay':tables['movement_delay'][47],
        'sprite_bank':tables['sprite_bank'][47],'arrow_damage_taken':tables['arrow_damage_taken'][47],
        'bolt_damage_taken':tables['bolt_damage_taken'][47], 'outgoing_melee_by_type':row,
        'incoming_melee_by_type':[tables['melee'][i*count+47] for i in range(count)]}
    enum=sh1['enums']['Enums/eChimps']; stats['comparisons']={}
    for name in ('CHIMP_TYPE_PEASANT','CHIMP_TYPE_HUNTER','CHIMP_TYPE_ARCHER','CHIMP_TYPE_XBOWMAN','CHIMP_TYPE_SPEARMAN','CHIMP_TYPE_PIKEMAN','CHIMP_TYPE_MACEMAN','CHIMP_TYPE_SWORDSMAN','CHIMP_TYPE_KNIGHT','CHIMP_TYPE_WOLF','CHIMP_TYPE_BEAR'):
        i=enum[name];stats['comparisons'][name]={'id':i,'health':tables['health'][i],'movement_delay':tables['movement_delay'][i],
            'bear_melee_to':row[i], 'melee_to_bear':tables['melee'][i*count+47]}
    result={'status':'VERIFIED offline native defaults for this binary; no live battle test',
        'source':'SH1DE/StrongholdDE.dll','sha256':digest,'bytes':len(data),
        'managed_evidence':evidence,'tables_rva':{'health':'0x380ad0','movement_delay':'0x380890','sprite_bank':'0x380410','melee':'0x380e30','arrow':'0x380bf0','bolt':'0x380d10'},
        'native_disassembly':dis,'bear':stats,
        'cautions':['Engine integer units; not UI HP or DPS. Melee table is damage per native application, not per animation swing.',
            'Fear/difficulty and other native adjustments can modify damage.',
            'Projectile type1 chooses arrow table; inspected alternate normal route chooses bolt table. Siege/special routes differ.',
            'SH1DE type47 is BEAR; SHCDE type47 is CAMEL. Never copy by numeric unit index across games.']}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    assert not a.output.exists(), 'Do not overwrite frozen evidence'
    a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in stats.items() if k not in ('outgoing_melee_by_type','incoming_melee_by_type','comparisons')}))

if __name__=='__main__':main()
