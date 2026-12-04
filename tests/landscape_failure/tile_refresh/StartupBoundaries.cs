using UnityEngine;
using System;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.InteropServices;
using SHCDESE.Interop;
using SHCDESE.Interop.Enums;
using SHCDESE.EventAPI;
using RedBird.Core.Memory;
namespace BepInEx.Logging { public class ManualLogSource { public void LogInfo(object x){Probe.Hit("log-info");} public void LogError(object x){Probe.Errors.Add(x.ToString());} public void LogWarning(object x){} } }
namespace R3 { public class Stream<T> {
    public Stream<T> Observable=>this; private readonly List<Action<T>> actions=new();
    public IDisposable Subscribe(Action<T> action){int n=++Probe.SubscribeCalls;Probe.Hit("subscription"+n);actions.Add(action);Probe.Subscriptions++;return new Token(this,action,n);}
    public void Raise(T e){foreach(var a in actions.ToArray())a(e);}
    public void Clear()=>actions.Clear();
    private sealed class Token:IDisposable { private Stream<T> stream;private Action<T> action;private readonly int n;
      internal Token(Stream<T> s,Action<T> a,int i){stream=s;action=a;n=i;}
      public void Dispose(){if(stream==null)return;Probe.Trace.Add("subscription"+n);if(Probe.SubscriptionDisposeFailure==n)throw Probe.CleanupError;stream.actions.Remove(action);stream=null;Probe.Subscriptions--;}
    }
} }
namespace RedBird.Core.Memory { public struct NativePointer<T> { } }
namespace SHCDESE.API.LowLevel { public class CrusaderLibraryLoadContext {} public sealed class CrusaderLibrary { public static readonly CrusaderLibrary Instance=new(); public event Action<CrusaderLibraryLoadContext> LibraryLoaded { add{} remove{} } } }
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
        // Controlled API results only: no native tile/building layout or allocator is emulated.
        internal static readonly Dictionary<int,int> BuildingIds=new();
        public int GetTileBuildingId(int id)=>BuildingIds.TryGetValue(id,out int building)?building:0;
    }
    public unsafe class GameBuildingManagerAPI {
        public static readonly GameBuildingManagerAPI Instance=new();
        private static readonly GameBuilding[] entries=new GameBuilding[8];
        private static readonly GCHandle pin=GCHandle.Alloc(entries,GCHandleType.Pinned);
        private static readonly HashSet<int> available=new();
        internal static void Reset(){Array.Clear(entries,0,entries.Length);available.Clear();}
        internal static void Put(int id,GameBuilding value){if(id<=0||id>=entries.Length)throw new ArgumentOutOfRangeException(nameof(id));entries[id]=value;available.Add(id);}
        public bool TryGetBuildingById(int id,out GameBuilding* b){b=null;if(!available.Contains(id))return false;b=(GameBuilding*)pin.AddrOfPinnedObject()+id;return true;}
    }
    public sealed class SaveContext { public bool IsMapEditorSave;public string FilePath="fixture"; }
    public sealed class LoadContext { public string FilePath="fixture"; }
    public class ModSaveDataAPI {
      public static readonly ModSaveDataAPI Instance=new();public readonly Dictionary<string,object> Handlers=new();public int Calls;
      public bool RegisterModDataHandler(string k,Func<SaveContext,byte[]> save,Action<byte[],LoadContext> load,Action unload){Probe.Hit("registration"+(++Calls));if(Handlers.ContainsKey(k))return false;Handlers.Add(k,new Handler(save,load,unload));Probe.Trace.Add("register:"+k);return true;}
      public bool UnregisterModDataHandler(string k){Probe.Trace.Add("unregister:"+k);if(Probe.FailUnregister==k)throw Probe.CleanupError;return Handlers.Remove(k);}
      private sealed class Handler {
        internal readonly Func<SaveContext,byte[]> Save;internal readonly Action<byte[],LoadContext> Load;internal readonly Action Unload;
        internal Handler(Func<SaveContext,byte[]> save,Action<byte[],LoadContext> load,Action unload){Save=save;Load=load;Unload=unload;}
      }
      internal byte[] Save(string key)=>((Handler)Handlers[key]).Save(new SaveContext());
      internal void Load(string key,byte[] bytes)=>((Handler)Handlers[key]).Load(bytes,new LoadContext());
      internal void Unload(string key)=>((Handler)Handlers[key]).Unload();
    }

}
namespace MonoMod.RuntimeDetour {
    public struct HookConfig { public bool ManualApply; }
    public class Hook:IDisposable {
      public static readonly List<Hook> Created=new();public static int Calls;public readonly int Number;public readonly MethodInfo Method;public readonly Delegate Replacement;public bool Applied,Closed;
      public Hook(MethodInfo m,Delegate d):this(m,d,default(HookConfig)){}
      public Hook(MethodInfo m,Delegate d,HookConfig c){Number=++Calls;Probe.Hit("hook"+Number);Method=m;Replacement=d;Created.Add(this);if(!c.ManualApply)Apply();}
      public T GenerateTrampoline<T>() where T:Delegate { Probe.Hit("trampoline"+Number);return (T)Delegate.CreateDelegate(typeof(T),Method); }
      public void Apply(){Applied=true;TreeFixture.Hooks[Method.Name]=Replacement;Probe.OnApply?.Invoke(this);Probe.Hit("apply"+Number);}
      public void Dispose(){if(Closed)return;Probe.Trace.Add("hook"+Number);if(Probe.HookDisposeFailure==Number)throw Probe.CleanupError;Applied=false;Closed=true;if(TreeFixture.Hooks.TryGetValue(Method.Name,out var d)&&System.Object.ReferenceEquals(d,Replacement))TreeFixture.Hooks.Remove(Method.Name);}
      public static int Active=>Created.FindAll(h=>h.Applied&&!h.Closed).Count;
    }
}
namespace SHCDESE.Detours {
    public static class BulkMapEditorDetours {
        public static long c_game_editor_place_vegetation_hook_impl(IntPtr m,int x,int y,eMappers p){TreeFixture.EditorCalls++;TreeFixture.Edit?.Invoke();return 9001;}
        public static long c_game_editor_brush_set_tiletype_hook_impl(IntPtr m,int b,int id,int y,int u,int p,int t,byte o) { TileRefreshProviderFixture.BrushCalls++;TileRefreshProviderFixture.BrushAction?.Invoke(y,id);return 0; }
        public static long c_game_editor_brush_set_tiletype_to_none_hook_impl(IntPtr m,int id,int y,int b)=>0;
        public static long c_game_editor_brush_set_height_to_preset_hook_impl(IntPtr m,int id,int y,int b,int v)=>0;
        public static long c_game_editor_brush_raise_tileheight_hook_impl(IntPtr m,int id,int y,int b,int v)=>0;
        public static long c_game_editor_brush_set_height_to_number_hook_impl(IntPtr m,int id,int y,int b,short v)=>0;
        public static long c_game_editor_brush_even_height_hook_impl(IntPtr m,int id,int y,int b)=>0;
    }
    public static class BulkVegetationDetours { public static long c_game_vegetation_growth_handler_hook_impl(NativePointer<GameVegetationManager> m,int id,int u){TreeFixture.GrowthCalls++;TreeFixture.Growth?.Invoke();return 8001;} }
}
namespace LandscapeThemes {
    internal sealed class ThemeButton {
      internal static bool InEditor=true;
      internal ThemeButton(BepInEx.Logging.ManualLogSource l,ThemeState s,ThemeArt a,PlacementPalettes p){Probe.LegacyButtonConstructors++;}
      internal void Update(){Probe.LegacyButtonUpdates++;}
    }
    internal class TerrainPlacementObserver:IDisposable {
      private bool closed;
      internal void Activate() { }
      internal TerrainPlacementObserver(BepInEx.Logging.ManualLogSource log,PlacementPalettes p,SHCDESE.API.LowLevel.CrusaderLibraryLoadContext c){Probe.Hit("observer");Probe.Observers++;}
      public void Dispose(){if(closed)return;Probe.Trace.Add("observer");if(Probe.ObserverDisposeFailure)throw Probe.CleanupError;closed=true;Probe.Observers--;}
    }
    internal static class RuntimeDiagnostics {
      internal static readonly Dictionary<string,long> Counts=new();internal static void Count(string key,long amount=1){Counts.TryGetValue(key,out long n);Counts[key]=n+amount;}
      internal static void Event(string s,string st,string d=""){Probe.Hit("event:"+s+":"+st);}
      internal static void Configure(BepInEx.Logging.ManualLogSource l,bool b){}
      internal static void Tick(string s,int a,int b,int c,bool d,bool e){}
    }

}
internal static class TreeFixture {
    internal static readonly Dictionary<string,Delegate> Hooks=new();internal static Action Edit,Growth;internal static int EditorCalls,GrowthCalls;
    internal static long Place()=> (long)Hooks["c_game_editor_place_vegetation_hook_impl"].DynamicInvoke(IntPtr.Zero,120,140,eMappers.Tree);
    internal static long Grow(int id)=> (long)Hooks["c_game_vegetation_growth_handler_hook_impl"].DynamicInvoke(default(NativePointer<GameVegetationManager>),id,0);
}

namespace UnityEngine {
    public class Sprite { public string name;public Sprite(string n){name=n;} }
    public class SpriteRenderer { public Sprite sprite;public object sharedMaterial;public Color color=new(1,1,1,1); }
    public struct Color { public float r,g,b,a;public Color(float r,float g,float b,float a){this.r=r;this.g=g;this.b=b;this.a=a;} }
    public static class Mathf {public static float Clamp01(float x)=>Math.Min(1,Math.Max(0,x));}
    public static class Time {public static float unscaledTime=>0;}
}
namespace Enums {public enum Dircs {North,East,South,West} }
public class GameSprite {public SpriteRenderer sprRenderer=new();public int mapX,mapY,objectID,transparency,type,state,colour;}
public class Pixie:GameSprite{} public class Fly:GameSprite{} public class Org:GameSprite{}
public class GameMapTile {public int gameMapX,gameMapY;public UnityEngine.Sprite tileImage;}
public class GameMap {
    public static GameMap instance;public Enums.Dircs Rotation;public GameMapTile Tile;
    private readonly Dictionary<int,Pixie> pixies=new();private readonly Dictionary<int,Fly> flies=new();private readonly Dictionary<int,Org> orgs=new();
    public Enums.Dircs CurrentRotation()=>Rotation;
    public GameMapTile getMapTile(int x,int y)=>Tile;
    public Pixie Pixie(int id)=>pixies[id];public Fly Fly(int id)=>flies[id];
    public void addUpdatePixie(int id,int x,int y,int tx,int ty,float h,int file,int image,bool hi,int transparency,int delay,int colour){
        TreeRenderFixture.NativeDraws++;if(!pixies.TryGetValue(id,out var p))pixies[id]=p=new Pixie();Set(p,id,x,y,file,image,colour,transparency);
    }
    public void addUpdateFly(int id,int x,int y,int tx,int ty,float h,int file,int image,int colour,int transparency,int delay,int kind,int info,int data){
        TreeRenderFixture.NativeDraws++;if(!flies.TryGetValue(id,out var p))flies[id]=p=new Fly();Set(p,id,x,y,file,image,colour,transparency);
    }
    public void addUpdateOrg(int id,int x,int y,float h,int file,int image,int colour,int transparency){
        TreeRenderFixture.NativeDraws++;if(!orgs.TryGetValue(id,out var p))orgs[id]=p=new Org();Set(p,id,x,y,file,image,colour,transparency);
    }
    private static void Set(GameSprite p,int id,int x,int y,int file,int image,int colour,int transparency){
        p.mapX=x;p.mapY=y;p.objectID=id;p.type=file;p.state=image;p.colour=colour;p.transparency=transparency;
        if(TreeFixture.Hooks.TryGetValue("SetBodySprite",out var replacement))replacement.DynamicInvoke(p.sprRenderer,file,image,colour,false,0,transparency);else SpriteMapping.SetBodySprite(p.sprRenderer,file,image,colour,false,0,transparency);
    }
}
public static class SpriteMapping {
    public static void setGenericBuildingTileGraphic(GameMapTile t,int f,int i,int l){Probe.NativeTiles++;if(t!=null)t.tileImage=new UnityEngine.Sprite("native");}
    public static UnityEngine.Sprite getChevronImage(GameMapTile t,int f,int i){Probe.NativeChevrons++;return new UnityEngine.Sprite("native-chevron");}
    public static Sprite getBodyImage(int file,int image)=>new("native:"+file+":"+image);
    public static void SetBodySprite(SpriteRenderer r,int file,int image,int colour,bool alt,int chopFeet,int transparency){
        TreeRenderFixture.NativeBodyDraws++;r.sprite=getBodyImage(file,image);r.sharedMaterial="native";r.color=new(1,1,1,(32-transparency)/32f);
    }
}
namespace SHCDESE.API {
    public class GameTimeManagerAPI {public static readonly GameTimeManagerAPI Instance=new();public Provider GetFrameProvider()=>new();public class Provider {public long CurrentGameTick=>0;public bool IsPaused=>false;} }
    public class GamePlayerManagerAPI {public static readonly GamePlayerManagerAPI Instance=new();public bool IsLocalPaused()=>false;}
}
namespace LandscapeThemes {
    internal class TreeArt {
        internal bool Loaded=true;internal object Material="private-tree";internal TreeArt(){}internal TreeArt(BepInEx.Logging.ManualLogSource l,string p){Probe.Hit("tree-art");}
        internal readonly List<(int,int,int,int,Enums.Dircs)> Calls=new();
        internal static bool IsTreeGroup(int gm)=>gm==29||gm==30||gm==70;
        internal bool TryLoad()=>Loaded;
        internal Sprite Get(int gm,int image,int x,int y,Enums.Dircs rotation){Calls.Add((gm,image,x,y,rotation));return Loaded?new Sprite("byzantine:"+gm+":"+image+":"+rotation):null;}
        internal Sprite GetFall(int image,int x,int y,Enums.Dircs rotation)=>Loaded?new Sprite("byzantine-fall:"+image):null;
    }
    internal class OliveArt {internal OliveArt(){}internal OliveArt(BepInEx.Logging.ManualLogSource l,string p){Probe.Hit("olive-art");}internal bool Loaded=true;internal bool TryLoad()=>Loaded;internal Sprite Get(int image)=>new("olive:"+image);}
    internal class ThemeArt {
      internal string Name="byzantine",ArtKind="fixture";internal int FrameCount=>0;internal bool Loaded=>false;
      internal ThemeArt(BepInEx.Logging.ManualLogSource l,string n,string p){Probe.Hit("theme-art");Name=n;}
      internal bool TryLoad()=>true;internal readonly Dictionary<Sprite,Sprite> GroundForward=new(),BuildingForward=new(),Reverse=new();
    }
    internal class ThemeApplier {internal ThemeApplier(BepInEx.Logging.ManualLogSource l,ThemeState s,ThemeArt a,PlacementPalettes p){Probe.Hit("applier");}internal void Update(){Probe.ApplierUpdates++;}}
}
internal static class TreeRenderFixture {
    internal static int NativeDraws,NativeBodyDraws;
    internal static void Draw(GameMap m,int image=1)=>TreeFixture.Hooks["addUpdatePixie"].DynamicInvoke(m,42,40,41,40,41,0f,70,image,false,0,0,0);
    internal static LandscapeThemes.TreeSwap Setup(int x,int y,out GameMap m,out LandscapeThemes.TreeArt art){
        NativeDraws=NativeBodyDraws=0;m=new GameMap{Tile=new GameMapTile{gameMapX=x,gameMapY=y}};GameMap.instance=m;art=new();
        return new LandscapeThemes.TreeSwap(new BepInEx.Logging.ManualLogSource(),new LandscapeThemes.ThemeState(new BepInEx.Logging.ManualLogSource(),"byzantine"),art,new LandscapeThemes.OliveArt(),new LandscapeThemes.ThemeArt(new BepInEx.Logging.ManualLogSource(),"byzantine","fixture"));
    }
}


namespace BepInEx {
 [AttributeUsage(AttributeTargets.Class)]public sealed class BepInPlugin:Attribute{public BepInPlugin(string a,string b,string c){}}
 [AttributeUsage(AttributeTargets.Class,AllowMultiple=true)]public sealed class BepInDependency:Attribute{public enum DependencyFlags{SoftDependency}public BepInDependency(string a,string b){}public BepInDependency(string a,DependencyFlags b){}}
 public class BaseUnityPlugin:UnityEngine.MonoBehaviour {public BepInEx.Logging.ManualLogSource Logger=new();public BepInEx.Configuration.ConfigFile Config=new();public PluginInfo Info=new();}
 public class PluginInfo{public string Location="fixture";public BaseUnityPlugin Instance { get;set; }}
}
namespace BepInEx.Configuration {public sealed class ConfigEntry<T>{public T Value;}public sealed class ConfigFile{public ConfigEntry<T> Bind<T>(string a,string b,T c,string d)=>new(){Value=c};}}
namespace UnityEngine {
 public enum HideFlags{HideAndDontSave}
 public class Object {public static void DontDestroyOnLoad(GameObject o){Probe.Hit("dont-destroy");} public static void Destroy(GameObject o){Probe.Trace.Add("driver");if(Probe.DestroyFailure)throw Probe.CleanupError;if(!o.Destroyed){o.Destroyed=true;Probe.Hosts--;}}}
 public class MonoBehaviour:Object{public GameObject gameObject;}
 public sealed class GameObject:Object {public HideFlags hideFlags;public bool Destroyed;public GameObject(string s){Probe.Hit("host");Probe.Hosts++;}public T AddComponent<T>() where T:new(){Probe.Hit("component");var value=new T();if(value is MonoBehaviour component){component.gameObject=this;Probe.LastDriver=component;}return value;}}
}
public static class EngineInterface {
 public struct LoadMapReturnData {public int errorCode;}
 public static LoadMapReturnData LoadMapFile(string p,bool e)=>Probe.MapOriginal("LoadMapFile",new object[]{p,e});
 public static LoadMapReturnData LoadSaveFile(string p)=>Probe.MapOriginal("LoadSaveFile",new object[]{p});
 private static LoadMapReturnData loadMap(int c,string p,bool d,bool m,int t,int id,bool b)=>Probe.MapOriginal("loadMap",new object[]{c,p,d,m,t,id,b});
 public static LoadMapReturnData newMapEditor(int s,int t,bool b,bool m)=>Probe.MapOriginal("newMapEditor",new object[]{s,t,b,m});
}
