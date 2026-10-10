using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Security.Cryptography;
using System.Text.Json;
using Mono.Cecil;

static class Bindings
{
    static string Hash(string p) => Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(p))).ToLowerInvariant();
    static void Main(string[] args)
    {
        if(args.Length != 3) throw new ArgumentException("SH1DE root, SHCDE root, output JSON");
        var paths = new Dictionary<string,string> {
            ["SH1DE"] = Path.Combine(args[0], "Stronghold 1 Definitive Edition_Data/Managed/Assembly-CSharp.dll"),
            ["SE"] = Path.Combine(args[1], "BepInEx/plugins/000shcdese/SHCDESE.dll") };
        var modules = new Dictionary<string,object>();
        foreach(var pair in paths)
        {
            using var m = ModuleDefinition.ReadModule(pair.Value);
            var enums = m.GetTypes().Where(t => t.IsEnum && new[]{"Enums/eChimps","Enums/GM","Enums/eMappers","SHCDESE.Interop.eChimps","SHCDESE.Interop.GM"}.Contains(t.FullName))
                .ToDictionary(t=>t.FullName, t=>t.Fields.Where(f=>f.HasConstant).ToDictionary(f=>f.Name,f=>Convert.ToInt32(f.Constant)));
            var apis = new Dictionary<string,string[]>();
            if(pair.Key == "SE")
            {
                foreach(var name in new[]{"SHCDESE.API.GameUnitManagerAPI","SHCDESE.API.GameTribeManagerAPI"})
                {
                    var t=m.GetTypes().Single(t=>t.FullName==name);
                    apis[name]=t.Methods.Where(fn=>new[]{"TryGetUnitById","TryGetTribeById","GetUnitsAsSpan","SetMaxHealth","SetCurrentHealth","GetType","GetAttackNearestUnit","SetAttackNearestUnit","AttackUnitEx","GetMeleeDamageFromTo"}.Contains(fn.Name)).Select(fn=>fn.FullName).ToArray();
                }
                foreach(var name in new[]{"SHCDESE.EventAPI.UnitR3EventHooks","SHCDESE.EventAPI.TribeR3EventHooks"})
                    apis[name]=m.GetTypes().Single(t=>t.FullName==name).Fields.Select(f=>f.Name+":"+f.FieldType.FullName).ToArray();
                if(!apis["SHCDESE.API.GameTribeManagerAPI"].Any(s=>s.Contains("SetAttackNearestUnit"))) throw new Exception("Missing animal aggression capability");
            }
            modules[pair.Key]=new{file=pair.Key+"/"+Path.GetFileName(pair.Value),version=m.Assembly.Name.Version.ToString(),sha256=Hash(pair.Value),enums,apis};
            Console.WriteLine("OBSERVED "+pair.Key+" "+m.Assembly.Name.Version+" "+Hash(pair.Value));
        }
        var native=Path.Combine(args[0],"Stronghold 1 Definitive Edition_Data/Plugins/x86_64/StrongholdDE.dll");
        var evidence=new{status="Read-only installed metadata/native hash evidence",sh1_native_sha256=Hash(native),modules};
        if(File.Exists(args[2])) throw new Exception("Preserve prior evidence");
        Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(args[2]))!);
        File.WriteAllText(args[2],JsonSerializer.Serialize(evidence,new JsonSerializerOptions{WriteIndented=true})+"\n");
    }
}
