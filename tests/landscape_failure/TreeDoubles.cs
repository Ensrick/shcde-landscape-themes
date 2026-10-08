// Boundary doubles: real PlacementPalettes subscription/handlers and PaletteMap.
// Hook installation itself is not exercised. The SE API's slot-minus-one matches
// installed decompilation; slot fields come from the shipped native emulator.
using System;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.InteropServices;
using SHCDESE.Interop;
using SHCDESE.Interop.Enums;
using SHCDESE.EventAPI;
using RedBird.Core.Memory;
namespace BepInEx.Logging { public class ManualLogSource { public void LogInfo(object x){} public void LogError(object x){} } }
namespace R3 { public class Stream<T> {
    public Stream<T> Observable => this;
    private readonly List<Action<T>> actions = new();
    public IDisposable Subscribe(Action<T> action){actions.Add(action);return new Token();}
    public void Raise(T e){foreach(var a in actions)a(e);}
    public void Clear()=>actions.Clear();
    private class Token:IDisposable { public void Dispose(){} }
} }
namespace RedBird.Core.Memory { public struct NativePointer<T> { } }
namespace SHCDESE.API.LowLevel { public class CrusaderLibraryLoadContext {} }
namespace SHCDESE.Interop.Enums { public enum eMappers { Tree=42 } public enum VegetationType:ushort { None=0, Palm=2, Pine=3, Birch=4 } }
namespace SHCDESE.Interop {
    [StructLayout(LayoutKind.Explicit,Size=156)] public struct GameVegetation {
        [FieldOffset(0x50)] public ushort r_AliveState;
        [FieldOffset(0x52)] public VegetationType r_VegetationType;
        [FieldOffset(0x58)] public uint r_GlobalId;
        [FieldOffset(0x6e)] public ushort r_TilePositionX;
        [FieldOffset(0x70)] public ushort r_TilePositionY;
    }
    [StructLayout(LayoutKind.Explicit,Size=180)] public struct GameVegetationManager { [FieldOffset(24)] public GameVegetation VegetationArray; }
    public struct GameBuilding { public uint r_GlobalId; public int r_BuildingType,r_TilePositionXBegin,r_TilePositionYBegin; }
}
namespace SHCDESE.EventAPI {
    public enum EventHookPhase { Pre,Post }
    public class VegCreate { public EventHookPhase Phase; public long ReturnValue; public ushort TileX,TileY; public VegetationType VegetationType; }
    public class VegDelete { public EventHookPhase Phase; public int VegetationId; }
    public class BuildingCreate { public EventHookPhase Phase; public long ReturnValue; public int Building,TileX,TileY; }
    public class BuildingDelete { public EventHookPhase Phase; public int BuildingId; }
    public static class VegetationR3EventHooks { public static readonly R3.Stream<VegCreate> OnVegetationCreate=new();public static readonly R3.Stream<VegDelete> OnVegetationDelete=new(); }
    public static class BuildingR3EventHooks { public static readonly R3.Stream<BuildingCreate> OnBuildingSpawn=new();public static readonly R3.Stream<BuildingDelete> OnBuildingDelete=new(); }
}
namespace SHCDESE.API {
    public unsafe class GameVegetationManagerAPI {
        public static readonly GameVegetationManagerAPI Instance=new();
        public static GameVegetation[] Entries=new GameVegetation[4000];
        private static GCHandle pin;
        public static void Reset() {if(pin.IsAllocated)pin.Free();Entries=new GameVegetation[4000];pin=GCHandle.Alloc(Entries,GCHandleType.Pinned);}
        public Span<GameVegetation> GetVegetationAsSpan()=>Entries.AsSpan();
        public bool TryGetVegetationById(int id,out GameVegetation* v) {v=null;if(id<=0||id>Entries.Length)return false;v=(GameVegetation*)pin.AddrOfPinnedObject()+(id-1);return true;}
    }
    public class GameTileManagerAPI {
        public const int MAX_WIDTH=800,MAX_HEIGHT=800;public static readonly GameTileManagerAPI Instance=new();
        public int GetTileXFromTileIdAndY(int id,int y)=>id-y*800;public int GetTileId(int x,int y)=>y*800+x;
        public int GetTileBuildingId(int id)=>0;
    }
    public unsafe class GameBuildingManagerAPI { public static readonly GameBuildingManagerAPI Instance=new();public bool TryGetBuildingById(int id,out GameBuilding* b){b=null;return false;} }
    public class ModSaveDataAPI {
        public static readonly ModSaveDataAPI Instance=new(); public Func<object,byte[]> Save;public Action<byte[],object> Load;public Action Unload;
        public bool RegisterModDataHandler(string k,Func<object,byte[]> save,Action<byte[],object> load,Action unload){Save=save;Load=load;Unload=unload;return true;}
    }
}
namespace MonoMod.RuntimeDetour {
    public class Hook:IDisposable {
        private readonly MethodInfo method;public Hook(MethodInfo m,Delegate d){method=m;TreeFixture.Hooks[m.Name]=d;}
        public T GenerateTrampoline<T>() where T:Delegate => (T)Delegate.CreateDelegate(typeof(T),method);
        public void Dispose(){}
    }
}
namespace SHCDESE.Detours {
    public static class BulkMapEditorDetours {
        public static long c_game_editor_place_vegetation_hook_impl(IntPtr m,int x,int y,eMappers p){TreeFixture.EditorCalls++;TreeFixture.Edit?.Invoke();return 9001;}
        public static long c_game_editor_brush_set_tiletype_hook_impl(IntPtr m,int b,int id,int y,int u,int p,int t,byte o)=>0;
        public static long c_game_editor_brush_set_tiletype_to_none_hook_impl(IntPtr m,int id,int y,int b)=>0;
        public static long c_game_editor_brush_set_height_to_preset_hook_impl(IntPtr m,int id,int y,int b,int v)=>0;
        public static long c_game_editor_brush_raise_tileheight_hook_impl(IntPtr m,int id,int y,int b,int v)=>0;
        public static long c_game_editor_brush_set_height_to_number_hook_impl(IntPtr m,int id,int y,int b,short v)=>0;
        public static long c_game_editor_brush_even_height_hook_impl(IntPtr m,int id,int y,int b)=>0;
    }
    public static class BulkVegetationDetours { public static long c_game_vegetation_growth_handler_hook_impl(NativePointer<GameVegetationManager> m,int id,int u){TreeFixture.GrowthCalls++;TreeFixture.Growth?.Invoke();return 8001;} }
}
namespace LandscapeThemes {
    internal class ThemeState { internal string CurrentName=PaletteMap.Desert; internal bool Themed=>CurrentName==PaletteMap.Byzantine; internal int Revision=>0; }
    internal static class ThemeButton { internal static bool InEditor=true; }
    internal class TerrainPlacementObserver { internal TerrainPlacementObserver(BepInEx.Logging.ManualLogSource log,PlacementPalettes p,SHCDESE.API.LowLevel.CrusaderLibraryLoadContext c){} }
    internal static class RuntimeDiagnostics { internal static readonly Dictionary<string,long> Counts=new();internal static void Count(string key,long amount=1){Counts.TryGetValue(key,out long n);Counts[key]=n+amount;}internal static void Event(string s,string st,string d=""){} }
}
internal static class TreeFixture {
    internal static readonly Dictionary<string,Delegate> Hooks=new();internal static Action Edit,Growth;internal static int EditorCalls,GrowthCalls;
    internal static long Place()=> (long)Hooks["c_game_editor_place_vegetation_hook_impl"].DynamicInvoke(IntPtr.Zero,120,140,eMappers.Tree);
    internal static long Grow(int id)=> (long)Hooks["c_game_vegetation_growth_handler_hook_impl"].DynamicInvoke(default(NativePointer<GameVegetationManager>),id,0);
}
