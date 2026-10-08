using System;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using Mono.Cecil;
using Mono.Cecil.Cil;
static class TreeBindings {
    static int n;
    static void Check(bool ok,string s){if(!ok)throw new Exception(s);n++;Console.WriteLine("PASS "+s);}
    static void Main(string[] args){
        var path=Path.Combine(args.Single(),"BepInEx/plugins/000shcdese/SHCDESE.dll");
        Check(Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(path))).ToLowerInvariant()=="d7013ce2c112f0189458da8d6d2a739d1f05bb05271b6fca3c10f084ad5a12b0","reviewed installed SE hash");
        using var module=ModuleDefinition.ReadModule(path);
        var v=module.Types.Single(t=>t.FullName=="SHCDESE.Interop.GameVegetation");
        Check(v.ClassSize==156,"vegetation stride");
        var manager=module.Types.Single(t=>t.FullName=="SHCDESE.Interop.GameVegetationManager");
        // Sequential pack=1: five uint fields and two ushort fields precede array.
        var preceding=manager.Fields.TakeWhile(f=>f.Name!="VegetationArray").ToArray();
        Check(preceding.Length==7&&preceding.Take(5).All(f=>f.FieldType.FullName=="System.UInt32")&&preceding.Skip(5).All(f=>f.FieldType.FullName=="System.UInt16"),"manager array starts at24");
        var offsets=new[]{("r_AliveState",0x50),("r_VegetationType",0x52),("r_GlobalId",0x58),("r_TilePositionX",0x6e),("r_TilePositionY",0x70)};
        // GameVegetation is sequential pack1; compute real layout from field types.
        int offset=0;foreach(var field in v.Fields.Where(f=>!f.IsStatic)){
            var wanted=offsets.SingleOrDefault(p=>p.Item1==field.Name);if(wanted.Item1!=null)Check(offset==wanted.Item2,"field "+field.Name);
            offset+=field.FieldType.FullName switch {
                "System.UInt16" or "System.Int16" or "SHCDESE.Interop.Enums.VegetationType" or "SHCDESE.Interop.Enums.AliveState" or "SHCDESE.Interop.GM"=>2,
                "System.UInt32" or "System.Int32"=>4,_=>throw new Exception("Unreviewed field type "+field.FieldType.FullName)};
        }
        var api=module.Types.Single(t=>t.FullName=="SHCDESE.API.GameVegetationManagerAPI");
        var lookup=api.Methods.Single(m=>m.Name=="TryGetVegetationById").Body.Instructions;
        Check(lookup.Any(i=>i.OpCode==OpCodes.Sub&&i.Previous.OpCode==OpCodes.Ldc_I4_1),"public lookup subtracts one");
        var span=api.Methods.Single(m=>m.Name=="GetVegetationAsSpan");
        Check(span.Body.Instructions.Any(i=>i.Operand is MethodReference mr&&mr.Name=="AsSpan"),"span directly exposes native array");
        var detours=module.Types.Single(t=>t.FullName=="SHCDESE.Detours.BulkVegetationDetours");
        var create=detours.Methods.Single(m=>m.Name=="c_game_spawn_vegetation_hook_impl");
        Check(create.ReturnType.FullName=="System.Int64"&&create.Parameters.Count==8,"spawn signature");
        Check(create.Body.Instructions.Count(i=>i.Operand is MethodReference mr&&mr.Name=="Raise")==2,"create pre and post event dispatch");
        Console.WriteLine("TREE_BINDINGS_OK "+n+"; metadata/hash only, native/Unity not loaded");
    }
}
