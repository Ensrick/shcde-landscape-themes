using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using LandscapeThemes;
using MonoMod.RuntimeDetour;

public static class Probe
{
    public static string Failure,FailUnregister;
    public static bool DestroyFailure,ObserverDisposeFailure;
    public static int HookDisposeFailure,SubscriptionDisposeFailure,SubscribeCalls,Subscriptions,Observers,Hosts,NativeTiles,NativeChevrons,NativeLoads,LegacyButtonConstructors,LegacyButtonUpdates,ApplierUpdates;
    public static Action<Hook> OnApply;
    public static UnityEngine.MonoBehaviour LastDriver;
    public static readonly List<string> Errors=new(),Trace=new();
    public static readonly Exception StartupError=new InvalidOperationException("controlled-startup-original");
    public static readonly Exception CleanupError=new InvalidOperationException("controlled-cleanup-original");
    public static void Hit(string point){if(point==Failure)throw StartupError;}
    private static readonly BindingFlags Flags=BindingFlags.Static|BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic;
    private static Type Runtime=>typeof(ThemePlugin).Assembly.GetType("LandscapeThemes.ThemeRuntime");
    private static object RuntimeOwner=>typeof(ThemePlugin).GetField("runtime",Flags)?.GetValue(null);
    private static object DriverHost=>typeof(ThemeDriver).GetField("host",Flags).GetValue(null);
    private static Action DriverTick=>(Action)typeof(ThemeDriver).GetField("tick",Flags).GetValue(null);
    private static IList FaultRoots=>(IList)Runtime?.GetField("failedParts",Flags).GetValue(null);
    private static int HandlerCount=>SHCDESE.API.ModSaveDataAPI.Instance.Handlers.Count;
    private static void Reset()
    {
        // Test boundaries only: each case starts with a new simulated engine lifetime.
        Failure=FailUnregister=null;DestroyFailure=ObserverDisposeFailure=false;HookDisposeFailure=SubscriptionDisposeFailure=0;
        SubscribeCalls=Subscriptions=Observers=Hosts=NativeTiles=NativeChevrons=NativeLoads=LegacyButtonConstructors=LegacyButtonUpdates=ApplierUpdates=0;
        OnApply=null;Errors.Clear();Trace.Clear();Hook.Created.Clear();Hook.Calls=0;TreeFixture.Hooks.Clear();TreeFixture.EditorCalls=TreeFixture.GrowthCalls=0;TreeFixture.Edit=TreeFixture.Growth=null;
        SHCDESE.API.ModSaveDataAPI.Instance.Handlers.Clear();SHCDESE.API.ModSaveDataAPI.Instance.Calls=0;
        SHCDESE.EventAPI.VegetationR3EventHooks.OnVegetationCreate.Clear();SHCDESE.EventAPI.VegetationR3EventHooks.OnVegetationDelete.Clear();SHCDESE.EventAPI.BuildingR3EventHooks.OnBuildingSpawn.Clear();SHCDESE.EventAPI.BuildingR3EventHooks.OnBuildingDelete.Clear();
        foreach(var tuple in new[]{(typeof(ThemePlugin),"runtime"),(typeof(ThemeDriver),"host"),(typeof(ThemeDriver),"tick"),(typeof(PlacementPalettes),"<Current>k__BackingField"),(typeof(TileSwap),"owner"),(typeof(TileSwap),"hook"),(typeof(TileSwap),"chevronHook"),(typeof(TileSwap),"original"),(typeof(TileSwap),"originalChevron"),(typeof(TileSwap),"art"),(typeof(TileSwap),"palettes")})
            tuple.Item1.GetField(tuple.Item2,Flags)?.SetValue(null,null);
        FaultRoots?.Clear();
        typeof(ThemePlugin).GetField("themesDirectory",Flags).SetValue(null,"fixture-themes");
    }
    private static void Start()=>typeof(ThemePlugin).GetMethod("Start",Flags).Invoke(null,new object[]{new BepInEx.Logging.ManualLogSource(),new SHCDESE.API.LowLevel.CrusaderLibraryLoadContext()});
    private static bool Empty=>Hook.Active==0&&HandlerCount==0&&Subscriptions==0&&Observers==0&&Hosts==0&&PlacementPalettes.Current==null&&DriverHost==null&&DriverTick==null;
    private static bool Active(int hooks)=>Hook.Active==hooks&&HandlerCount==2&&Subscriptions==4&&Observers==1&&Hosts==1&&PlacementPalettes.Current?.Ready==true&&DriverHost!=null&&DriverTick!=null;
    private static bool OriginalVisible=>Errors.Exists(s=>s.Contains(StartupError.Message));
    private static bool CleanupVisible=>Errors.Exists(s=>s.Contains(CleanupError.Message));
    private static bool Contains(Exception e,Exception wanted){if(Object.ReferenceEquals(e,wanted))return true;if(e is AggregateException a)foreach(var inner in a.InnerExceptions)if(Contains(inner,wanted))return true;return e.InnerException!=null&&Contains(e.InnerException,wanted);}
    private static void DisposeOwner(){((IDisposable)RuntimeOwner)?.Dispose();}
    public sealed class Row {public string Name,Detail;public bool Passed;public int ActiveHooks,Handlers,Subscriptions,Observers,Hosts,RetainedFaultRoots;}
    public sealed class Result {public bool Passed;public bool NativeHooksExecuted=false,GameExecuted=false,WholeL20ReleaseQualified=false;public string Scope="Actual frozen startup/placement/tile/tree/map/state source with controlled API/hook/Unity/art boundaries; no GPU or native detours.";public List<Row> Rows=new();}
    private static Result result;
    private static void Check(string name,bool passed,string detail="")=>result.Rows.Add(new(){Name=name,Passed=passed,Detail=detail,ActiveHooks=Hook.Active,Handlers=HandlerCount,Subscriptions=Subscriptions,Observers=Observers,Hosts=Hosts,RetainedFaultRoots=FaultRoots?.Count??0});
    public static Result Run()
    {
        result=new();
        foreach(string phase in new[]{"hook","trampoline","apply"})for(int n=1;n<=18;n++)
        {
            Reset();Failure=phase+n;Start();
            bool optional=n>=15;
            Check(phase+" failure "+n+" "+(optional?"rolls back optional trees and keeps ground":"rolls back whole startup"),
                optional?Active(14)&&OriginalVisible&&RuntimeOwner!=null:Empty&&OriginalVisible&&RuntimeOwner==null,
                "optional tree continuation is allowed only after complete rollback");
        }
        foreach(string point in new[]{"theme-art","registration1","registration2","observer","subscription1","subscription2","subscription3","subscription4","applier","host","dont-destroy","component","event:startup:hooks_installed"})
        {Reset();Failure=point;Start();Check(point+" failure leaves no owned resources/publications",Empty&&OriginalVisible&&RuntimeOwner==null);}
        foreach(string point in new[]{"tree-art","olive-art"})
        {Reset();Failure=point;Start();Check(point+" optional failure keeps completed ground startup",Active(14)&&OriginalVisible&&RuntimeOwner!=null);}
        Reset();object foreign=new object();SHCDESE.API.ModSaveDataAPI.Instance.Handlers.Add("LandscapeThemes.Palettes",foreign);Start();
        Check("duplicate palette key preserves prior owner and removes only our earlier state registration",Hook.Active==0&&HandlerCount==1&&Object.ReferenceEquals(SHCDESE.API.ModSaveDataAPI.Instance.Handlers["LandscapeThemes.Palettes"],foreign)&&PlacementPalettes.Current==null&&Hosts==0);
        Reset();bool allOriginalsReady=true;OnApply=h=>
        {
            var t=h.Replacement.Target?.GetType()??typeof(TileSwap);
            string[] names=t==typeof(ThemeMapLifecycle)?new[]{"editorLoad","saveLoad","playLoad","newEditor"}:t==typeof(PlacementPalettes)?new[]{"originalEditor","originalGrowth","originalPaint","originalClear","originalPreset","originalRaise","originalEven","originalNumber"}:t==typeof(TreeSwap)?new[]{"originalPixie","originalBody","originalFly","originalOrg"}:new[]{"original","originalChevron"};
            foreach(string name in names)allOriginalsReady&=t.GetField(name,Flags)?.GetValue(h.Replacement.Target)!=null;
        };Start();Check("every native trampoline is assigned before the first Apply of its component",allOriginalsReady&&Active(18));
        Check("successful Start does not recreate retired ThemeButton",LegacyButtonConstructors==0&&LegacyButtonUpdates==0&&Active(18));
        var previous=PlacementPalettes.Current;int calls=Hook.Calls;Start();Check("repeated Start keeps the same complete runtime and keys",RuntimeOwner!=null&&Object.ReferenceEquals(previous,PlacementPalettes.Current)&&Hook.Calls==calls&&HandlerCount==2);
        int before=TreeFixture.EditorCalls;long returned=TreeFixture.Place();Check("placement replacement forwards original exactly once and preserves return",returned==9001&&TreeFixture.EditorCalls==before+1);
        NativeLoads=0;var load=(EngineInterface.LoadMapReturnData)TreeFixture.Hooks["LoadMapFile"].DynamicInvoke("fixture",true);Check("map lifecycle replacement forwards once and preserves original result",NativeLoads==1&&load.errorCode==17);
        var tile=new GameMapTile();TreeFixture.Hooks["setGenericBuildingTileGraphic"].DynamicInvoke(tile,1,1,0);var chevron=(UnityEngine.Sprite)TreeFixture.Hooks["getChevronImage"].DynamicInvoke(tile,1,1);
        Check("tile and chevron replacements forward native calls exactly once",NativeTiles==1&&NativeChevrons==1&&chevron!=null);
        TreeRenderFixture.NativeDraws=TreeRenderFixture.NativeBodyDraws=0;var map=new GameMap();TreeFixture.Hooks["addUpdatePixie"].DynamicInvoke(map,1,1,1,1,1,0f,99,1,false,0,0,0);
        Check("tree replacement forwards native draw/body once",TreeRenderFixture.NativeDraws==1&&TreeRenderFixture.NativeBodyDraws==1);
        Trace.Clear();DisposeOwner();string closed=String.Join(",",Trace);Check("complete owner disposes in exact reverse resource order",Empty&&closed=="driver,hook18,hook17,hook16,hook15,hook14,hook13,subscription4,subscription3,subscription2,subscription1,hook12,hook11,hook10,hook9,hook8,hook7,hook6,hook5,observer,unregister:LandscapeThemes.Palettes,hook4,hook3,hook2,hook1,unregister:LandscapeThemes",closed);
        int events=Trace.Count;DisposeOwner();Check("complete owner disposal is idempotent",Empty&&Trace.Count==events);
        foreach(int n in new[]{1,5,13,15})
        {
            Reset();Failure="component";HookDisposeFailure=n;Start();
            Check("failed detach "+n+" retains its root and reports original plus cleanup errors",Hook.Active==1&&HandlerCount==0&&Subscriptions==0&&Observers==0&&PlacementPalettes.Current==null&&DriverTick==null&&OriginalVisible&&CleanupVisible&&(FaultRoots?.Count??0)>0,"One injected active hook is deliberately retained; this is not zero-residue cleanup.");
            NativeLoads=NativeTiles=TreeFixture.EditorCalls=0;TreeRenderFixture.NativeDraws=TreeRenderFixture.NativeBodyDraws=0;
            if(n==1)TreeFixture.Hooks["LoadMapFile"].DynamicInvoke("fixture",true);
            if(n==5)TreeFixture.Place();
            if(n==13)TreeFixture.Hooks["setGenericBuildingTileGraphic"].DynamicInvoke(new GameMapTile(),1,1,0);
            if(n==15)TreeFixture.Hooks["addUpdatePixie"].DynamicInvoke(new GameMap(),1,1,1,1,1,0f,70,1,false,0,0,0);
            Check("retained failed hook "+n+" remains native-forwarding without owned callbacks",NativeLoads+NativeTiles+TreeFixture.EditorCalls+TreeRenderFixture.NativeDraws==1&&PlacementPalettes.Current==null&&DriverTick==null);
            int prior=Hook.Calls;Failure=null;Start();Check("unresolved detach "+n+" blocks another startup without losing roots",Hook.Calls==prior&&(FaultRoots?.Count??0)>0&&Hook.Active==1);
        }
        Reset();Failure="component";SubscriptionDisposeFailure=2;Start();
        Check("subscription detach failure is explicit and retains disabled owner",Hook.Active==0&&Subscriptions==1&&PlacementPalettes.Current==null&&DriverTick==null&&OriginalVisible&&CleanupVisible&&(FaultRoots?.Count??0)>0);
        int counts=LandscapeThemes.RuntimeDiagnostics.Counts.Count;SHCDESE.EventAPI.VegetationR3EventHooks.OnVegetationDelete.Raise(new(){Phase=SHCDESE.EventAPI.EventHookPhase.Pre,VegetationId=1});
        Check("retained palette subscription is inert after startup fault",LandscapeThemes.RuntimeDiagnostics.Counts.Count==counts);
        Reset();Failure="apply18";HookDisposeFailure=16;Start();Check("optional tree rollback failure aborts parent runtime and retains native roots",RuntimeOwner==null&&Hosts==0&&DriverTick==null&&PlacementPalettes.Current==null&&Hook.Active==1&&OriginalVisible&&CleanupVisible&&(FaultRoots?.Count??0)>0);
        Reset();Failure="component";DestroyFailure=true;Start();Check("driver destruction failure retains host root with no frame callback",DriverTick==null&&Hosts==1&&DriverHost!=null&&Hook.Active==0&&HandlerCount==0&&OriginalVisible&&CleanupVisible&&(FaultRoots?.Count??0)>0);
        Reset();Start();var owner=RuntimeOwner;FailUnregister="LandscapeThemes.Palettes";Exception cleanup=null;try{DisposeOwner();}catch(Exception e){cleanup=e;}
        Check("registration cleanup failure retains only pending ownership and remains visible",cleanup!=null&&HandlerCount==1&&Hook.Active==0&&Subscriptions==0&&Observers==0&&Hosts==0&&(FaultRoots?.Count??0)>0);
        FailUnregister=null;if(owner is IDisposable token)token.Dispose();Check("explicit retry closes pending registration without repeating successful releases",Empty&&(FaultRoots?.Count??0)==0);
        Reset();int oldTicks=0,newTicks=0;var run=typeof(ThemeDriver).GetMethod("Run",Flags);var first=run.Invoke(null,new object[]{(Action)(()=>oldTicks++)});var oldDriver=LastDriver;
        if(first is IDisposable lease)lease.Dispose();
        var second=run.Invoke(null,new object[]{(Action)(()=>newTicks++)});var newDriver=LastDriver;
        // The old component is still a callable managed object, as during Unity's deferred Destroy window.
        typeof(ThemeDriver).GetMethod("Update",Flags).Invoke(oldDriver,null);typeof(ThemeDriver).GetMethod("Update",Flags).Invoke(newDriver,null);
        Check("old driver cannot invoke a new owner's callback during deferred destruction",first is IDisposable&&second is IDisposable&&oldTicks==0&&newTicks==1&&!Object.ReferenceEquals(oldDriver,newDriver));
        foreach(bool failCleanup in new[]{false,true})
        {
            Reset();Failure="component";if(failCleanup)HookDisposeFailure=5;Exception actual=null;
            try { Runtime?.GetMethod("Create",Flags).Invoke(null,new object[]{new BepInEx.Logging.ManualLogSource(),"fixture",new SHCDESE.API.LowLevel.CrusaderLibraryLoadContext()}); } catch(Exception e){actual=e;}
            Check("direct startup preserves thrown original exception identity"+(failCleanup?" plus cleanup identity":""),actual!=null&&Contains(actual,StartupError)&&(!failCleanup||Contains(actual,CleanupError)));
        }
        result.Passed=true;foreach(var row in result.Rows)result.Passed&=row.Passed;
        Reset();return result;
    }
}
