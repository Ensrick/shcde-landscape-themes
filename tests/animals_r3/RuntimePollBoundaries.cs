using System;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.InteropServices;
// NONDEPLOYABLE controlled boundaries for the actual AnimalRuntime poll body.
namespace UnityEngine {
 public static class Time { public static float Now; public static int Reads; public static bool Throw; public static float unscaledTime {get {Reads++;if(Throw)throw new InvalidOperationException("time fault");return Now;}} }
 public sealed class Material {} public sealed class Sprite {}
 public struct Color {public float r,g,b,a;public Color(float r,float g,float b,float a){this.r=r;this.g=g;this.b=b;this.a=a;}}
 public sealed class SpriteRenderer {public Sprite sprite;public Material sharedMaterial;public Color color;public int GetInstanceID()=>1;}
}
namespace BepInEx.Logging {public sealed class ManualLogSource {public readonly List<string> Lines=new();public void LogInfo(object x)=>Lines.Add(x.ToString());public void LogWarning(object x)=>Lines.Add(x.ToString());public void LogError(object x)=>Lines.Add(x.ToString());}}
namespace RedBird.Core.Memory {public readonly struct NativePointer<T> where T:unmanaged {}}
namespace MonoMod.RuntimeDetour {
 public sealed class Hook:IDisposable {private readonly MethodInfo method;public static int Active;public Hook(MethodInfo m,Delegate d){method=m;Active++;}public T GenerateTrampoline<T>() where T:Delegate=>(T)Delegate.CreateDelegate(typeof(T),method);public void Dispose(){Active--;}}
}
namespace R3 {public sealed class BoundaryMarker {}}
namespace SHCDESE.Interop.Enums {public enum AliveState:ushort {None,Alive}public enum ProjectileType:ushort {ArcherArrow=1,CrossbowBolt=7}public enum eMappers {MAPPER_DEER,MAPPER_HYENA,MAPPER_LION}}
namespace SHCDESE.Interop {
 [StructLayout(LayoutKind.Explicit,Size=0x490)] public struct GameUnit {
  [FieldOffset(0x50)] public ushort r_Direction;
  [FieldOffset(0x88)] public Enums.AliveState r_AliveState;
  [FieldOffset(0x8A)] public eChimps r_UnitChimp;
  [FieldOffset(0x94)] public uint r_GlobalId;
  [FieldOffset(0x100)] public ushort r_SpriteAnimationGroup;
  [FieldOffset(0x102)] public ushort r_CurrentSpriteAnimationFrame;
  [FieldOffset(0x2BC)] public ushort r_AIState;
  [FieldOffset(0x200)] public int r_TribeLeaderUnitId;
  [FieldOffset(0x3C4)] public uint r_CurrentHealth;
  [FieldOffset(0x3C8)] public uint r_MaxHealth;
 }
 public struct GameTribeManager {} public struct GameProjectile {public Enums.ProjectileType r_ProjectileType;}
}
namespace SHCDESE.EventAPI {public enum EventHookPhase {Pre,Post}}
namespace SHCDESE.EventAPI.Units {
 public sealed class UnitCreateEventArgs {public SHCDESE.EventAPI.EventHookPhase Phase;public long ReturnValue;public SHCDESE.Interop.eChimps UnitType;}
 public sealed class UnitDeleteEventArgs {public SHCDESE.EventAPI.EventHookPhase Phase;public uint UnitId;}
 public sealed class UnitTakeDamageByProjectileExEventArgs {public SHCDESE.EventAPI.EventHookPhase Phase;public int Damage,AttackedUnitId,ProjectileId;}
 public sealed class Chimp {public UnityEngine.SpriteRenderer sprRenderer;}
 public sealed class UnitUnityVisualSpawnEventArgs {public UnityEngine.SpriteRenderer SpriteRenderer;public int UnitId;}
 public sealed class UnitUnityVisualRemoveEventArgs {public Chimp Chimp;}
}
namespace SHCDESE.EventAPI {
 public sealed class Stream<T> {public readonly Stream<T> Observable;private readonly List<Action<T>> handlers=new();public static int Active;public Stream(){Observable=this;}public IDisposable Subscribe(Action<T> a){handlers.Add(a);Active++;return new Subscription(()=>{handlers.Remove(a);Active--;});}public void Emit(T e){foreach(var h in handlers.ToArray())h(e);}private sealed class Subscription(Action x):IDisposable{public void Dispose()=>x();}}
 public static class UnitR3EventHooks {
  public static readonly Stream<Units.UnitCreateEventArgs> OnUnitCreate=new();
  public static readonly Stream<Units.UnitDeleteEventArgs> OnUnitDelete=new();
  public static readonly Stream<Units.UnitTakeDamageByProjectileExEventArgs> OnUnitTakeProjectileDamageEx=new();
  public static readonly Stream<Units.UnitUnityVisualSpawnEventArgs> OnUnitUnityVisualSpawn=new();
  public static readonly Stream<Units.UnitUnityVisualRemoveEventArgs> OnUnitUnityVisualRemove=new();
 }
}
namespace SHCDESE.API {
 using SHCDESE.Interop;
 public sealed unsafe class GameUnitManagerAPI:IDisposable {
  public static readonly GameUnitManagerAPI Instance=new();public const int Slots=9999;
  public readonly GameUnit* Units;public readonly int[] Melee=new int[90];public readonly ushort[] Speeds=new ushort[Slots+1];
  public uint DefaultHealth;public int Spans,IdentityReads,ValidChecks,DefaultReads,DefaultWrites,MeleeReads,MeleeWrites,SpeedReads,SpeedWrites,MaxWrites,CurrentWrites;public bool ThrowMelee;
  private GameUnitManagerAPI(){Units=(GameUnit*)Marshal.AllocHGlobal(Slots*sizeof(GameUnit));Reset();}
  public void Reset(){new Span<byte>(Units,Slots*sizeof(GameUnit)).Clear();Array.Clear(Melee);Array.Clear(Speeds);DefaultHealth=12000;ThrowMelee=false;ClearCounts();}
  public void ClearCounts(){Spans=IdentityReads=ValidChecks=DefaultReads=DefaultWrites=MeleeReads=MeleeWrites=SpeedReads=SpeedWrites=MaxWrites=CurrentWrites=0;}
  public Span<GameUnit> GetUnitsAsSpan(){Spans++;return new Span<GameUnit>(Units,Slots);}
  public bool IsValidId(int id){ValidChecks++;return id>0&&id<=Slots;}
  public bool TryGetUnitById(int id,out GameUnit* unit){IdentityReads++;unit=id>0&&id<=Slots?Units+id-1:null;return unit!=null;}
  public uint GetDefaultHealth(eChimps type){DefaultReads++;return DefaultHealth;}
  public void SetDefaultHealth(eChimps type,uint hp){DefaultWrites++;DefaultHealth=hp;}
  public int GetMeleeDamageFromTo(eChimps source,eChimps target){MeleeReads++;if(ThrowMelee)throw new InvalidOperationException("matrix fault");return Melee[(int)target];}
  public void SetMeleeDamageFromTo(eChimps source,eChimps target,int value){MeleeWrites++;Melee[(int)target]=value;}
  public ushort GetSpeed(int id){SpeedReads++;return Speeds[id];}
  public void SetSpeed(int id,ushort speed){SpeedWrites++;Speeds[id]=speed;}
  public void SetMaxHealth(int id,int hp){MaxWrites++;Units[id-1].r_MaxHealth=(uint)hp;}
  public void SetCurrentHealth(int id,int hp){CurrentWrites++;Units[id-1].r_CurrentHealth=(uint)hp;}
  public void Dispose()=>Marshal.FreeHGlobal((IntPtr)Units);
 }
 public sealed unsafe class GameProjectileManagerAPI {public static readonly GameProjectileManagerAPI Instance=new();public bool TryGetProjectileById(int id,out GameProjectile* p){p=null;return false;}}
 public sealed class ModSaveDataAPI {public static readonly ModSaveDataAPI Instance=new();public bool RegisterModDataHandler(string key,Func<object,byte[]> save,Action<byte[],object> load,Action reset)=>true;public void UnregisterModDataHandler(string key){}}
}
public static class EngineInterface {
 public struct LoadMapReturnData {}
 public static LoadMapReturnData LoadMapFile(string path,bool editor)=>default;
 public static LoadMapReturnData LoadSaveFile(string path)=>default;
 public static LoadMapReturnData loadMap(int c,string path,bool d,bool mp,int t,int id,bool b)=>default;
 public static LoadMapReturnData newMapEditor(int size,int type,bool siege,bool mp)=>default;
}
public static class SpriteMapping {public static void SetBodySprite(UnityEngine.SpriteRenderer r,int gm,int image,int color,bool alt,int chop,int transparency){}}
namespace SHCDESE.Detours {public static class BulkMapEditorDetours {public static long c_game_editor_place_animal_hook_impl(RedBird.Core.Memory.NativePointer<SHCDESE.Interop.GameTribeManager> manager,SHCDESE.Interop.Enums.eMappers mapper,int x,int y,ushort height)=>0;}}
namespace LandscapeAnimals {
 internal sealed class LandscapeBridge {internal static bool Available=true,Throw;internal static int Reads;internal bool Ready {get{Reads++;if(Throw)throw new InvalidOperationException("palette fault");return Available;}}internal bool TryPlacement(out bool greek){greek=false;return false;}}
 internal sealed class AnimalArt:IDisposable {internal AnimalArt(string dir){}internal int Count=>1;internal UnityEngine.Material Material=>null;internal UnityEngine.Sprite Get(int type,int gm,int image,bool alt,int variant)=>null;public void Dispose(){}}
}
namespace SHCDESE.Interop { public enum eChimps:ushort {
CHIMP_TYPE_NULL,
CHIMP_TYPE_PEASANT,
CHIMP_TYPE_BURNING_MAN,
CHIMP_TYPE_WOODCUTTER,
CHIMP_TYPE_FLETCHER,
CHIMP_TYPE_TUNNELER,
CHIMP_TYPE_HUNTER,
CHIMP_TYPE_QUARRY_MASON,
CHIMP_TYPE_QUARRY_GRUNT,
CHIMP_TYPE_QUARRY_OX,
CHIMP_TYPE_PITCHMAN,
CHIMP_TYPE_FARMER_WHEAT,
CHIMP_TYPE_FARMER_HOPS,
CHIMP_TYPE_FARMER_APPLE,
CHIMP_TYPE_FARMER_CATTLE,
CHIMP_TYPE_MILLER,
CHIMP_TYPE_BAKER,
CHIMP_TYPE_BREWER,
CHIMP_TYPE_POLETURNER,
CHIMP_TYPE_BLACKSMITH,
CHIMP_TYPE_ARMOURER,
CHIMP_TYPE_TANNER,
CHIMP_TYPE_ARCHER,
CHIMP_TYPE_XBOWMAN,
CHIMP_TYPE_SPEARMAN,
CHIMP_TYPE_PIKEMAN,
CHIMP_TYPE_MACEMAN,
CHIMP_TYPE_SWORDSMAN,
CHIMP_TYPE_KNIGHT,
CHIMP_TYPE_LADDERMAN,
CHIMP_TYPE_ENGINEER,
CHIMP_TYPE_MINER1,
CHIMP_TYPE_MINER2,
CHIMP_TYPE_PRIEST,
CHIMP_TYPE_HEALER,
CHIMP_TYPE_DRUNKARD,
CHIMP_TYPE_INNKEEPER,
CHIMP_TYPE_MONK,
CHIMP_TYPE_ARCHER_debug,
CHIMP_TYPE_CATAPULT,
CHIMP_TYPE_TREBUCHET,
CHIMP_TYPE_MANGONEL,
CHIMP_TYPE_TRADER,
CHIMP_TYPE_TRADER_HORSE,
CHIMP_TYPE_DEER,
CHIMP_TYPE_LION,
CHIMP_TYPE_RABBIT,
CHIMP_TYPE_CAMEL,
CHIMP_TYPE_CROW,
CHIMP_TYPE_SEAGULL,
CHIMP_SIEGE_TENT,
CHIMP_TYPE_COW,
CHIMP_TYPE_DOG,
CHIMP_TYPE_FIREMAN,
CHIMP_TYPE_GHOST,
CHIMP_TYPE_LORD,
CHIMP_TYPE_LADY,
CHIMP_TYPE_JESTER,
CHIMP_TYPE_SIEGE_TOWER,
CHIMP_TYPE_BATTERING_RAM,
CHIMP_TYPE_PORTABLE_SHIELD,
CHIMP_TYPE_BALLISTA,
CHIMP_TYPE_CHICKEN,
CHIMP_TYPE_MOTHER,
CHIMP_TYPE_CHILD,
CHIMP_TYPE_JUGGLER,
CHIMP_TYPE_FIREEATER,
CHIMP_TYPE_WAR_DOG,
CHIMP_TYPE_BURNING_ANIMAL_BIG,
CHIMP_TYPE_BURNING_ANIMAL_SMALL,
CHIMP_TYPE_ARAB_BOW,
CHIMP_TYPE_ARAB_SLAVE,
CHIMP_TYPE_ARAB_SLINGER,
CHIMP_TYPE_ARAB_ASSASIN,
CHIMP_TYPE_ARAB_HORSEMAN,
CHIMP_TYPE_ARAB_SWORDSMAN,
CHIMP_TYPE_ARAB_GRENADIER,
CHIMP_TYPE_ARAB_BALLISTA,
CHIMP_TYPE_BEDOUIN_CAMEL_LANCER,
CHIMP_TYPE_BEDOUIN_HEALER,
CHIMP_TYPE_BEDOUIN_EUNUCH,
CHIMP_TYPE_BEDOUIN_AMBUSHER,
CHIMP_TYPE_BEDOUIN_SKIRMISHER,
CHIMP_TYPE_BEDOUIN_HEAVY_CAMEL,
CHIMP_TYPE_BEDOUIN_SAPPER,
CHIMP_TYPE_BEDOUIN_DEMOLISHER,
CHIMP_TYPE_GOAT,
CHIMP_TYPE_HYENA,
CHIMP_TYPE_CROCODILE,
CHIMP_NUM_TYPES
} }
