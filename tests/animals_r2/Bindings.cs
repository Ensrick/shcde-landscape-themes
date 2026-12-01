using System;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using Mono.Cecil;
using Mono.Cecil.Cil;

static class Bindings
{
    static int checks;
    static void Check(bool value, string message) { if (!value) throw new Exception(message); checks++; Console.WriteLine("PASS " + message); }
    static TypeDefinition Type(ModuleDefinition m, string name) => m.GetTypes().Single(t => t.FullName == name);
    static void Property(TypeDefinition t, string name, string returns, bool stat)
    { var p = t.Properties.Single(p => p.Name == name); Check(p.PropertyType.FullName == returns && p.GetMethod != null && p.GetMethod.IsStatic == stat && p.GetMethod.Parameters.Count == 0, t.FullName + "." + name); }
    static void Method(ModuleDefinition m, string type, string name, string returns, params string[] parameters)
    { var fn = Type(m,type).Methods.Single(fn => fn.Name == name && fn.Parameters.Select(p => p.ParameterType.FullName).SequenceEqual(parameters)); Check(fn.IsStatic && fn.ReturnType.FullName == returns, type + "." + name); }
    static int Size(ModuleDefinition m, TypeReference t)
    {
        switch (t.FullName)
        {
            case "System.Byte": case "System.SByte": return 1;
            case "System.Int16": case "System.UInt16": return 2;
            case "System.UInt32": case "System.Int32": case "System.Single": return 4;
            case "System.UInt64": case "System.Int64": case "System.Double": return 8;
        }
        var local = m.GetTypes().SingleOrDefault(x => x.FullName == t.FullName);
        if (local?.IsEnum == true) return Size(m,local.Fields.Single(f => f.Name == "value__").FieldType);
        if (local?.IsValueType == true && local.ClassSize > 0 && local.Name.EndsWith("e__FixedBuffer")) return local.ClassSize;
        throw new Exception("Unreviewed layout field " + t.FullName);
    }
    static void Main(string[] args)
    {
        // One argument preserves the original frozen baseline check. Six arguments qualify an
        // explicitly pinned update cohort; this remains metadata-only, without loading its code.
        if (args.Length != 1 && args.Length != 6)
            throw new ArgumentException("Expected game directory, or game + SE path/version/SHA256 + Landscape path/version");
        string game = args[0];
        string se = args.Length == 6 ? args[1] : Path.Combine(game,"BepInEx/plugins/000shcdese/SHCDESE.dll");
        string seVersion = args.Length == 6 ? args[2] : "2.14.1.0";
        string seSha256 = args.Length == 6 ? args[3] : "b170f163e69f7e8f64bda5874d282f4eb5ae5d9d1852e985ed6bef194c80d780";
        string landscape = args.Length == 6 ? args[4] : Directory.GetFiles(Path.Combine(game,"BepInEx/plugins"),"LandscapeThemes.dll",SearchOption.AllDirectories).Single();
        string landscapeVersion = args.Length == 6 ? args[5] : "0.4.2.0";
        Check(seSha256.Length == 64 && seSha256.All(c => (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f')), "explicit lowercase SHA256");
        using var s = ModuleDefinition.ReadModule(se);
        Console.WriteLine("READ_ONLY_SE " + s.Assembly.Name.Version + " sha256=" + Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(se))).ToLowerInvariant());
        Check(s.Assembly.Name.Version == new Version(seVersion), "reviewed explicit SE version");
        Check(Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(se))).ToLowerInvariant() == seSha256, "reviewed SE binary hash");
        using var l = ModuleDefinition.ReadModule(landscape);
        Check(l.Assembly.Name.Version == new Version(landscapeVersion), "explicit LandscapeThemes version contract");
        var p = Type(l,"LandscapeThemes.PlacementPalettes");
        Property(p,"Current",p.FullName,true); Property(p,"Ready","System.Boolean",false); Property(p,"Loading","System.Boolean",false);
        var map = p.Fields.Single(f => f.Name == "Map"); Check(map.IsInitOnly && map.FieldType.FullName == "LandscapeThemes.PaletteMap" && !map.IsStatic, "read-only palette-map field");
        Property(Type(l,"LandscapeThemes.PaletteMap"),"Selected","System.String",false);
        Property(Type(l,"LandscapeThemes.ThemeButton"),"InEditor","System.Boolean",true);
        Method(s,"SHCDESE.Detours.BulkMapEditorDetours","c_game_editor_place_animal_hook_impl","System.Int64","RedBird.Core.Memory.NativePointer`1<SHCDESE.Interop.GameTribeManager>","SHCDESE.Interop.eMappers","System.Int32","System.Int32","System.UInt16");
        var u = Type(s,"SHCDESE.Interop.GameUnit"); Check(u.ClassSize == 1168 && u.PackingSize == 1 && u.IsSequentialLayout, "native unit layout stride/pack");
        var wanted = new[]{("r_AnimationFrame",0),("r_SpriteAnimationGroup",4),("r_GameMaterialIndex",8),("r_CurrentSpriteAnimationFrame",0x44),("r_Direction",0x50),("r_AliveState",0x88),("r_UnitChimp",0x8a),("r_GlobalId",0x94),("r_AIState",0x2bc),("r_TribeLeaderUnitId",0x2d2),("r_CurrentSpeed",0x348),("r_CurrentHealth",0x3c4),("r_MaxHealth",0x3c8)};
        int offset = 0, found = 0;
        foreach (var field in u.Fields.Where(f => !f.IsStatic))
        {
            var expected = wanted.SingleOrDefault(w => w.Item1 == field.Name);
            if (expected.Item1 != null) { Check(offset == expected.Item2, "named field " + field.Name); found++; }
            if (found == wanted.Length) break;
            offset += Size(s,field.FieldType);
        }
        Check(found == wanted.Length,"every read field verified");
        var lookup = Type(s,"SHCDESE.API.GameUnitManagerAPI").Methods.Single(m => m.Name == "TryGetUnitById").Body.Instructions;
        Check(lookup.Any(i => i.OpCode == OpCodes.Sub && i.Previous.OpCode == OpCodes.Ldc_I4_1),"SE unit lookup uses one-based IDs");
        var projectile = Type(s,"SHCDESE.Interop.GameProjectile");
        int po=0; bool pf=false;
        foreach (var f in projectile.Fields.Where(f=>!f.IsStatic)) {
            if (f.Name=="r_ProjectileType") { Check(po==0x3e,"named projectile type offset"); pf=true; break; }
            po+=Size(s,f.FieldType);
        }
        Check(pf,"projectile identity adapter present");
        foreach (string name in new[]{"GetDefaultHealth","SetDefaultHealth","GetMeleeDamageFromTo","SetMeleeDamageFromTo","GetSpeed","SetSpeed","SetMaxHealth","SetCurrentHealth","GetUnitsAsSpan"})
            Check(Type(s,"SHCDESE.API.GameUnitManagerAPI").Methods.Any(m=>m.Name==name && !m.IsStatic),"installed public stat API " + name);
        var lib=Type(s,"SHCDESE.API.LowLevel.CrusaderLibrary");
        Check(lib.Events.Any(e=>e.Name=="LibraryLoaded"),"native readiness event");
        using var acs = ModuleDefinition.ReadModule(Path.Combine(game,"Stronghold Crusader Definitive Edition_Data/Managed/Assembly-CSharp.dll"));
        Method(acs,"SpriteMapping","SetBodySprite","System.Void","UnityEngine.SpriteRenderer","System.Int32","System.Int32","System.Int32","System.Boolean","System.Int32","System.Int32");
        const string ret = "EngineInterface/LoadMapReturnData";
        Method(acs,"EngineInterface","LoadMapFile",ret,"System.String","System.Boolean");
        Method(acs,"EngineInterface","LoadSaveFile",ret,"System.String");
        Method(acs,"EngineInterface","loadMap",ret,"System.Int32","System.String","System.Boolean","System.Boolean","System.Int32","System.Int32","System.Boolean");
        Method(acs,"EngineInterface","newMapEditor",ret,"System.Int32","System.Int32","System.Boolean","System.Boolean");
        Console.WriteLine("ANIMAL_BINDINGS_OK " + checks + "; metadata only, no native/Unity execution or game launch");
    }
}
