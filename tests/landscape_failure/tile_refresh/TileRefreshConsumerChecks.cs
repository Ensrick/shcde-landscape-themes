using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using LandscapeThemes;
using MonoMod.RuntimeDetour;
using SHCDESE.API;

// Actual consumer acquisition, brush wrappers, activation and cleanup are source-linked.
// Only public provider delivery and existing hook/engine/API/art leaves are controlled.
// These cases do not execute a broker, native guard, native hook, game, or renderer.
public static class TileRefreshConsumerChecks
{
    public sealed class Row { public string Name,Failure;public bool Passed; }
    public sealed class Result { public bool Passed;public List<Row> Rows=new(); }
    private const BindingFlags F=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Static;
    private static IList Roots => (IList)typeof(ThemeRuntime).GetField("failedParts",F).GetValue(null);
    private static void ResetHarness()
    {
        typeof(Probe).GetMethod("Reset",F).Invoke(null,null);
        TileRefreshProviderFixture.Reset();
        NativeObserverFixture.Active=NativeObserverFixture.DisposeCalls=NativeObserverFixture.RefreshCalls=0;
        NativeObserverFixture.DetourAdds=NativeObserverFixture.ZeroAdds=0;
        NativeObserverFixture.FailDispose=false;NativeObserverFixture.Callback=null;NativeObserverFixture.BeforeNativeRefresh=null;
    }
    private static void Start() => typeof(Probe).GetMethod("Start",F).Invoke(null,null);
    private static void Retire() => typeof(Probe).GetMethod("DisposeOwner",F).Invoke(null,null);
    private static bool Contains(Exception error,Exception wanted)
    {
        if(ReferenceEquals(error,wanted))return true;
        if(error is AggregateException aggregate && aggregate.InnerExceptions.Any(e=>Contains(e,wanted)))return true;
        return error?.InnerException!=null && Contains(error.InnerException,wanted);
    }
    private static void Need(bool value,string message) { if(!value)throw new InvalidOperationException(message); }
    private static Exception Error(Action action) { try { action();return null; } catch(Exception error) { return error; } }
    private static long Paint(int x,int y) => (long)TreeFixture.Hooks["c_game_editor_brush_set_tiletype_hook_impl"]
        .DynamicInvoke(IntPtr.Zero,1,y*800+x,y,0,1,0,(byte)0);
    private static PlacementPalettes Started()
    {
        Start();var p=PlacementPalettes.Current;
        Need(p?.Ready==true,"actual parent runtime did not publish ready palettes: "+string.Join(";",Probe.Errors));
        p.Map.Select(PaletteMap.Byzantine);return p;
    }
    private static bool Empty() => PlacementPalettes.Current==null && Hook.Active==0 && Probe.Subscriptions==0 &&
        Probe.Hosts==0 && ModSaveDataAPI.Instance.Handlers.Count==0 && NativeObserverFixture.Active==0;
    private static void Case(Result result,string name,Action body)
    {
        ResetHarness();var row=new Row{Name=name};
        try { body();row.Passed=true; } catch(Exception error) { row.Failure=error.ToString(); }
        finally
        {
            // Fault injection ends before explicit cleanup retries. All these resources are
            // managed fixture leaves; no OS process/hook lifetime is being emulated or claimed.
            Probe.Failure=null;Probe.HookDisposeFailure=Probe.SubscriptionDisposeFailure=0;
            Probe.FailUnregister=null;Probe.DestroyFailure=false;
            NativeObserverFixture.FailDispose=false;
            TileRefreshProviderFixture.FailEnable=TileRefreshProviderFixture.FailDisable=TileRefreshProviderFixture.FailDispose=false;
            try
            {
                Retire();foreach(var part in Roots.Cast<IDisposable>().ToArray())part.Dispose();
                if(!Empty() || Roots.Count!=0)throw new InvalidOperationException("controlled owner cleanup incomplete");
            }
            catch(Exception cleanup) { row.Passed=false;row.Failure=(row.Failure??string.Empty)+"\ncleanup: "+cleanup; }
        }
        result.Rows.Add(row);
    }
    public static Result Run()
    {
        var result=new Result();
        Case(result,"missing provider retains the complete legacy refresh and zero-paint pair",()=>
        {
            var p=Started();bool stampBeforeOriginal=false;NativeObserverFixture.BeforeNativeRefresh=()=>stampBeforeOriginal=p.Map.Count==1;Need(NativeObserverFixture.DetourAdds==1 && NativeObserverFixture.ZeroAdds==1 &&
                NativeObserverFixture.Active==2 && TileRefreshProviderFixture.RegisterCalls==0,"legacy pair changed");
            TileRefreshProviderFixture.BrushAction=(y,id)=>NativeObserverFixture.Callback.DynamicInvoke(IntPtr.Zero,y,id);
            Need(Paint(20,21)==0 && NativeObserverFixture.RefreshCalls==1 && p.Map.Count==1 && stampBeforeOriginal,
                "ordinary native original/brush result or legacy observation changed");
        });
        Case(result,"provider predating all three feature types retains the legacy pair",()=>
        {
            TileRefreshProviderFixture.UseSurfaceAbsent(false);Started();
            Need(NativeObserverFixture.DetourAdds==1 && NativeObserverFixture.ZeroAdds==1 &&
                TileRefreshProviderFixture.RegisterCalls==0,"old provider must use only legacy ownership");
        });
        Case(result,"partial feature surface refuses without acquiring the legacy refresh site",()=>
        {
            TileRefreshProviderFixture.UseSurfaceAbsent(true);Start();
            Need(Empty() && NativeObserverFixture.DetourAdds==0 && Probe.Errors.Count>0,
                "malformed new feature silently selected a competing fallback");
        });
        Case(result,"registration refusal rolls back the actual parent without legacy fallback",()=>
        {
            TileRefreshProviderFixture.UseCurrent();TileRefreshProviderFixture.Refuse=true;Start();
            Need(Empty() && NativeObserverFixture.DetourAdds==0 && NativeObserverFixture.DisposeCalls==1 &&
                TileRefreshProviderFixture.RegisterCalls==1 && Probe.Errors.Any(e=>e.Contains("refus")),"refusal cleanup changed");
        });
        Case(result,"registration throw preserves the controlled cause",()=>
        {
            TileRefreshProviderFixture.ThrowRegister=true;
            var error=Error(()=>SharedTileRefresh.TryPrepare(typeof(APIShared.Pathfinding.TileRefreshBroker).Assembly,(y,id)=>{}));
            Need(error!=null && Contains(error,Probe.StartupError) && TileRefreshProviderFixture.Last==null,
                "registration failure cause or ownership changed");
        });
        Case(result,"accepted registration with no handle fails closed",()=>
        {
            TileRefreshProviderFixture.AcceptWithoutHandle=true;
            Need(Error(()=>SharedTileRefresh.TryPrepare(typeof(APIShared.Pathfinding.TileRefreshBroker).Assembly,(y,id)=>{}))!=null &&
                TileRefreshProviderFixture.DisposeCalls==0,"missing ownership handle was accepted");
        });
        Case(result,"prepared shared registration remains disabled until explicit enable",()=>
        {
            int called=0,seenY=-1,seenId=-1;
            using(var prepared=SharedTileRefresh.TryPrepare(typeof(APIShared.Pathfinding.TileRefreshBroker).Assembly,
                (y,id)=>{called++;seenY=y;seenId=id;}))
            {
                Need(prepared!=null && TileRefreshProviderFixture.Owner==ThemePlugin.Guid &&
                    TileRefreshProviderFixture.Id=="terrain-palettes" && TileRefreshProviderFixture.Order==0 &&
                    !TileRefreshProviderFixture.Last.Enabled,"wrong owner/key/order or early enable");
                TileRefreshProviderFixture.DeliverPost(7,5608);Need(called==0,"disabled registration received normal delivery");
                prepared.Enable();TileRefreshProviderFixture.DeliverPost(7,5608);
                Need(called==1 && seenY==7 && seenId==5608,"callback arguments changed");
            }
            Need(TileRefreshProviderFixture.Last.Closed && TileRefreshProviderFixture.DisposeCalls==1,"owned registration not closed once");
        });
        Case(result,"actual brush delivers shared Post after its original and stamps only the center",()=>
        {
            TileRefreshProviderFixture.UseCurrent();var p=Started();bool originalSawNoRecord=false;
            TileRefreshProviderFixture.BrushAction=(y,id)=>
            { originalSawNoRecord=p.Map.Count==0;TileRefreshProviderFixture.DeliverPost(y,id); };
            Need(Paint(20,21)==0 && originalSawNoRecord && TileRefreshProviderFixture.BrushCalls==1,
                "real brush original/result or Post order changed");
            Need(p.Map.Count==1 && p.Map.Resolve('G',20,21,0,PaletteMap.Desert)==PaletteMap.Byzantine,
                "accepted center was not recorded by actual palettes");
            var dirty=new HashSet<long>(p.DrainGroundChanges());
            Need(dirty.Count==9 && dirty.Contains(((long)20<<32)|21U) &&
                p.Map.Resolve('G',19,20,0,PaletteMap.Desert)==PaletteMap.Desert,"neighbours were stamped instead of queued");
            Need(NativeObserverFixture.DetourAdds==0 && NativeObserverFixture.ZeroAdds==1 && NativeObserverFixture.Active==1,
                "shared mode acquired D90D0 or lost the independent zero-paint hook");
        });
        Case(result,"nested real brush restores the enclosing palette and then clears its scope",()=>
        {
            TileRefreshProviderFixture.UseCurrent();var p=Started();int depth=0;
            TileRefreshProviderFixture.BrushAction=(y,id)=>
            {
                if(depth++==0){p.Map.Select(PaletteMap.Desert);Paint(30,31);}
                TileRefreshProviderFixture.DeliverPost(y,id);depth--;
            };
            Paint(20,21);
            Need(p.Map.Count==2 && p.Map.Resolve('G',20,21,0,PaletteMap.Desert)==PaletteMap.Byzantine &&
                p.Map.Resolve('G',30,31,0,PaletteMap.Byzantine)==PaletteMap.Desert,"nested brush palette restoration failed");
            byte[] before=p.Map.Save();TileRefreshProviderFixture.RawSnapshot(22,22*800+23);
            Need(before.SequenceEqual(p.Map.Save()),"outer brush left a palette scope active");
        });
        Case(result,"throwing real brush preserves cause and finally clears the scope",()=>
        {
            TileRefreshProviderFixture.UseCurrent();var p=Started();TileRefreshProviderFixture.BrushAction=(y,id)=>throw Probe.StartupError;
            Need(Contains(Error(()=>Paint(20,21)),Probe.StartupError),"brush exception identity changed");
            TileRefreshProviderFixture.RawSnapshot(21,21*800+20);
            Need(p.Map.Count==0,"failed brush retained palette scope");
        });
        Case(result,"registration-time callback is gated until parent publication and activation",()=>
        {
            TileRefreshProviderFixture.UseCurrent();bool noCurrent=false,readyAtEnable=false;
            TileRefreshProviderFixture.OnRegister=()=>
            { noCurrent=PlacementPalettes.Current==null;TileRefreshProviderFixture.RawSnapshot(21,21*800+20); };
            TileRefreshProviderFixture.OnEnable=()=>readyAtEnable=PlacementPalettes.Current?.Ready==true;
            var p=Started();Need(noCurrent && readyAtEnable && p.Map.Count==0 && TileRefreshProviderFixture.Last.Enabled,
                "callback-before-ready or enable-before-publication changed");
        });
        Case(result,"loading and invalid Post coordinates cannot record ground",()=>
        {
            TileRefreshProviderFixture.UseCurrent();var p=Started();p.BeginMap();
            TileRefreshProviderFixture.BrushAction=(y,id)=>TileRefreshProviderFixture.DeliverPost(y,id);Paint(20,21);
            Need(p.Loading && p.Map.Count==0,"loading event stamped a palette");p.EndMap();
            TileRefreshProviderFixture.BrushAction=(y,id)=>TileRefreshProviderFixture.DeliverPost(-1,id);Paint(20,21);
            Need(!p.Loading && p.Map.Count==0,"invalid coordinate event stamped a palette");
        });
        Case(result,"captured retired callback cannot stamp a successor during its real brush",()=>
        {
            TileRefreshProviderFixture.UseCurrent();var old=Started();var captured=TileRefreshProviderFixture.RawSnapshot;
            Retire();Need(!old.Ready && TileRefreshProviderFixture.Last.Closed,"old owner not retired");
            ResetHarness();TileRefreshProviderFixture.UseCurrent();var next=Started();
            TileRefreshProviderFixture.BrushAction=(y,id)=>captured(y,id);Paint(20,21);
            Need(next.Map.Count==0,"stale callback rebound to PlacementPalettes.Current");
            TileRefreshProviderFixture.BrushAction=(y,id)=>TileRefreshProviderFixture.DeliverPost(y,id);Paint(20,21);
            Need(next.Map.Count==1,"successor's own callback was not live");
        });
        Case(result,"enable failure rolls back native and shared acquisitions and parent publication",()=>
        {
            TileRefreshProviderFixture.UseCurrent();TileRefreshProviderFixture.FailEnable=true;Start();
            Need(Empty() && NativeObserverFixture.DetourAdds==0 && NativeObserverFixture.DisposeCalls==1 &&
                TileRefreshProviderFixture.Last?.Closed==true && Probe.Errors.Count>0,"activation failure leaked ownership/publication");
        });
        Case(result,"native and shared retirement failures are independent and explicitly retryable",()=>
        {
            TileRefreshProviderFixture.UseCurrent();var observer=new TerrainPlacementObserver(new(),null,new());observer.Activate();
            NativeObserverFixture.FailDispose=TileRefreshProviderFixture.FailDispose=true;
            var failure=Error(observer.Dispose);
            Need(failure is AggregateException && Contains(failure,Probe.CleanupError) && NativeObserverFixture.DisposeCalls==1 &&
                TileRefreshProviderFixture.DisposeCalls==1 && Roots.Contains(observer),"independent failed ownership not retained");
            long observations=RuntimeDiagnostics.Counts.TryGetValue("native_refresh",out long count)?count:0;
            TileRefreshProviderFixture.RawSnapshot(21,21*800+20);
            Need((RuntimeDiagnostics.Counts.TryGetValue("native_refresh",out count)?count:0)==observations,
                "faulted retained callback still performs theme observation");
            NativeObserverFixture.FailDispose=TileRefreshProviderFixture.FailDispose=false;observer.Dispose();
            Need(Roots.Count==0 && NativeObserverFixture.Active==0 && TileRefreshProviderFixture.Last.Closed,
                "explicit retry did not release retained native/shared ownership");
        });
        Case(result,"disable failure cannot skip shared disposal or lose retained owner",()=>
        {
            TileRefreshProviderFixture.UseCurrent();var observer=new TerrainPlacementObserver(new(),null,new());observer.Activate();
            TileRefreshProviderFixture.FailDisable=true;
            Need(Error(observer.Dispose)!=null && TileRefreshProviderFixture.DisposeCalls==1 && TileRefreshProviderFixture.Last.Closed &&
                Roots.Contains(observer),"failed disable skipped disposal or hid the failure");
            TileRefreshProviderFixture.FailDisable=false;observer.Dispose();Need(Roots.Count==0,"completed retirement did not forget its root");
        });
        Case(result,"foreign refusal with an owned handle retains failed cleanup until explicit success",()=>
        {
            // Genuine APIShared refuses with a null handle. This deliberately malformed
            // foreign boundary checks only ownership after a handle is actually returned.
            TileRefreshProviderFixture.Refuse=TileRefreshProviderFixture.RefusedHandle=TileRefreshProviderFixture.FailDispose=true;
            var failure=Error(()=>SharedTileRefresh.TryPrepare(typeof(APIShared.Pathfinding.TileRefreshBroker).Assembly,(y,id)=>{}));
            Need(failure is AggregateException && Contains(failure,Probe.CleanupError) && Roots.Count==1 &&
                TileRefreshProviderFixture.Last!=null && !TileRefreshProviderFixture.Last.Closed,"failed prepare ownership lost");
            TileRefreshProviderFixture.FailDispose=false;((IDisposable)Roots[0]).Dispose();
            Need(Roots.Count==0 && TileRefreshProviderFixture.Last.Closed,"successful retry retained the completed wrapper");
        });
        result.Passed=result.Rows.All(row=>row.Passed);return result;
    }
}
