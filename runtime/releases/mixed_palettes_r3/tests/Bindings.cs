using System;
using System.IO;
using System.Linq;
using Mono.Cecil;
static class Bindings
{
    static int count;
    static void Require(ModuleDefinition module, string type, string method, string[] parameters, bool instance)
    {
        var t=module.Types.Single(x=>x.FullName==type);
        var candidates=t.Methods.Where(x=>x.Name==method).ToArray();
        var m=candidates.SingleOrDefault(x=>x.Parameters.Select(p=>p.ParameterType.FullName).SequenceEqual(parameters));
        if(m==null) throw new Exception("Installed hook signature differs: "+string.Join("; ",candidates.Select(x=>x.FullName)));
        if(!m.IsPublic || m.HasThis!=instance) throw new Exception("Hook access/signature changed: "+type+"."+method);
        count++;Console.WriteLine("PASS installed metadata "+type+"."+method);
    }
    static void Main(string[] args)
    {
        string game=args.Single();
        using var se=ModuleDefinition.ReadModule(Path.Combine(game,"BepInEx/plugins/000shcdese/SHCDESE.dll"));
        using var unity=ModuleDefinition.ReadModule(Path.Combine(game,"Stronghold Crusader Definitive Edition_Data/Managed/Assembly-CSharp.dll"));
        Require(se,"SHCDESE.Detours.BulkMapEditorDetours","c_game_editor_place_vegetation_hook_impl",new[]{"System.IntPtr","System.Int32","System.Int32","SHCDESE.Interop.eMappers"},false);
        Require(se,"SHCDESE.Detours.BulkVegetationDetours","c_game_vegetation_growth_handler_hook_impl",new[]{"RedBird.Core.Memory.NativePointer`1<SHCDESE.Interop.GameVegetationManager>","System.Int32","System.Int32"},false);
        Require(se,"SHCDESE.Detours.BulkMapEditorDetours","c_game_editor_brush_set_tiletype_hook_impl",new[]{"System.IntPtr","System.Int32","System.Int32","System.Int32","System.Int32","System.Int32","System.Int32","System.Byte"},false);
        foreach(string method in new[]{"c_game_editor_brush_set_tiletype_to_none_hook_impl","c_game_editor_brush_even_height_hook_impl"})
            Require(se,"SHCDESE.Detours.BulkMapEditorDetours",method,new[]{"System.IntPtr","System.Int32","System.Int32","System.Int32"},false);
        foreach(string method in new[]{"c_game_editor_brush_set_height_to_preset_hook_impl","c_game_editor_brush_raise_tileheight_hook_impl"})
            Require(se,"SHCDESE.Detours.BulkMapEditorDetours",method,new[]{"System.IntPtr","System.Int32","System.Int32","System.Int32","System.Int32"},false);
        Require(se,"SHCDESE.Detours.BulkMapEditorDetours","c_game_editor_brush_set_height_to_number_hook_impl",new[]{"System.IntPtr","System.Int32","System.Int32","System.Int32","System.Int16"},false);
        Require(se,"SHCDESE.Detours.BulkBuildingDetours","c_game_building_spawn_hook_impl",new[]{"RedBird.Core.Memory.NativePointer`1<SHCDESE.Interop.GameBuildingManager>","System.Int32","System.Int32","System.Int32","System.Int16","SHCDESE.Interop.eStructs","System.Int32","System.Int32","System.Int32"},false);
        Require(unity,"GameMap","mapGameTileToTilemapCoord",new[]{"System.Int32","System.Int32","System.Int32&","System.Int32&"},true);
        Require(unity,"TilemapManager","triggerTMTileRefresh",new[]{"UnityEngine.Vector2Int","System.Int32","System.Int32","System.Boolean"},true);
        Require(unity,"GameMap","addUpdatePixie",new[]{"System.Int32","System.Int32","System.Int32","System.Int32","System.Int32","System.Single","System.Int32","System.Int32","System.Boolean","System.Int32","System.Int32","System.Int32"},true);
        Require(unity,"SpriteMapping","SetBodySprite",new[]{"UnityEngine.SpriteRenderer","System.Int32","System.Int32","System.Int32","System.Boolean","System.Int32","System.Int32"},false);
        foreach(string field in new[]{"pixies","flies","orgs"})
        {
            if(!unity.Types.Single(t=>t.FullName=="GameMap").Fields.Any(f=>f.Name==field && f.IsPrivate)) throw new Exception("Missing cache field "+field);
            count++;
        }
        Console.WriteLine("BINDINGS_OK "+count+"; metadata only, no Unity/native code loaded or game launched");
    }
}
