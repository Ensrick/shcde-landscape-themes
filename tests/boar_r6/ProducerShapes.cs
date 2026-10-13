using System;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using Mono.Cecil;
using Mono.Cecil.Cil;
using MonoMod.Cil;

internal static class ProducerShapes
{
    static int checks;
    static void Check(bool yes,string note){if(!yes)throw new Exception(note);checks++;Console.WriteLine("PASS "+note);}
    static void Main(string[] args)
    {
        string game=args[0],candidate=Path.GetFullPath(args[1]);
        var directories=new[]{Path.GetDirectoryName(candidate)!,Path.Combine(game,"BepInEx/core"),Path.Combine(game,"BepInEx/plugins/000shcdese"),Path.Combine(game,"Stronghold Crusader Definitive Edition_Data/Managed")};
        AssemblyLoadContext.Default.Resolving+=(context,name)=>{foreach(string d in directories){string p=Path.Combine(d,name.Name+".dll");if(File.Exists(p))return context.LoadFromAssemblyPath(p);}return null;};
        using var module=ModuleDefinition.ReadModule(Path.Combine(game,"BepInEx/plugins/000shcdese/SHCDESE.dll"));
        var asm=AssemblyLoadContext.Default.LoadFromAssemblyPath(candidate);
        if(args.Length>2 && args[2]=="--inspect-layout")
        {
            var se=AssemblyLoadContext.Default.LoadFromAssemblyPath(Path.Combine(game,"BepInEx/plugins/000shcdese/SHCDESE.dll"));
            var unit=se.GetType("SHCDESE.Interop.GameUnit",true)!;
            foreach(var f in unit.GetFields(BindingFlags.Public|BindingFlags.Instance))
            {int offset=System.Runtime.InteropServices.Marshal.OffsetOf(unit,f.Name).ToInt32();if(offset>=0x350 && offset<=0x358)Console.WriteLine("FIELD "+f.Name+" +0x"+offset.ToString("x"));}
            return;
        }
        asm.GetType("LandscapeAnimals.BoarNativeController",true)!.GetMethod("ValidateLayout",BindingFlags.Static|BindingFlags.NonPublic)!.Invoke(null,null);
        Check(true,"actual installed GameUnit Marshal size and every guarded read/write offset");
        var type=asm.GetType("LandscapeAnimals.BoarDamageProof",true)!;
        object instance=RuntimeHelpers.GetUninitializedObject(type); // no game singleton, hook or native call
        foreach(var item in new[]{("c_game_unit_takedamage_melee_hook_impl",false),("c_game_unit_takedamage_projectile_hook_impl",true),("c_game_projectile_spawn_hook_impl",false)})
        {
            var method=module.GetTypes().SelectMany(t=>t.Methods).Single(m=>m.Name==item.Item1);
            int originalCount=method.Body.Instructions.Count;
            Check(method.Body.Instructions.Count(i=>i.Operand is MethodReference m && m.Name=="Raise")==2,item.Item1+" Pre/Post shape");
            Check(method.Body.Instructions.Count(i=>i.Operand is MethodReference m && m.Name=="Invoke" && m.DeclaringType.FullName.StartsWith("SHCDESE.Detours.Bulk"))==1,item.Item1+" exactly one native invocation");
            using var ctx=new ILContext(method);
            ctx.ReferenceBag=new RuntimeILReferenceBag();
            string patch=item.Item1.Contains("spawn")?"PatchSpawn":"PatchDamage";
            type.GetMethod(patch,BindingFlags.Instance|BindingFlags.NonPublic)!.Invoke(instance,patch=="PatchSpawn"?new object[]{ctx}:new object[]{ctx,item.Item2});
            Check(method.Body.Instructions.Count>originalCount,item.Item1+" actual production manipulator completed");
            Check(method.Body.Instructions.Count(i=>i.Operand is MethodReference m && m.Name=="Raise")==2,item.Item1+" native subscribers preserved");
            Check(method.Body.Instructions.Count(i=>i.Operand is MethodReference m && m.Name=="Invoke" && m.DeclaringType.FullName.StartsWith("SHCDESE.Detours.Bulk"))==1,item.Item1+" original still once");
        }
        Console.WriteLine("BOAR_PRODUCER_SHAPES_OK "+checks+"; installed metadata and production IL edits, no native/Mono execution or game launch");
    }
}
