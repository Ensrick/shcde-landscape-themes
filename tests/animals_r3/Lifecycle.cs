using System;
using System.Reflection;
using LandscapeAnimals;
using SHCDESE.API.LowLevel;
using UnityEngine;

class Lifecycle
{
    static int checks;
    static readonly BindingFlags Fields = BindingFlags.NonPublic | BindingFlags.Static | BindingFlags.Instance;
    static void Check(bool ok, string name) { if (!ok) throw new Exception(name); checks++; }
    static void Call(object target, string name)
    { target.GetType().GetMethod(name, BindingFlags.NonPublic | BindingFlags.Instance)?.Invoke(target, null); }
    static void Reset()
    {
        foreach (var f in typeof(AnimalPlugin).GetFields(Fields))
            if (f.IsStatic) f.SetValue(null, f.FieldType.IsValueType ? Activator.CreateInstance(f.FieldType) : null);
        GameObject.All.Clear(); GameObject.FailAdd = false; CrusaderLibrary.Instance.Reset();
        AnimalDependencies.Reviewed = true; LandscapeBridge.PaletteReady = false; LandscapeBridge.Fail = false;
        AnimalRuntime.Constructed = AnimalRuntime.Attempts = AnimalRuntime.Disposed = AnimalRuntime.Ticks = 0;
        AnimalRuntime.FailConstructor = AnimalRuntime.FailTick = false;
    }
    static void Seed(object plugin, string name, object value)
    { var f = typeof(AnimalPlugin).GetField(name, Fields); f.SetValue(f.IsStatic ? null : plugin, value); }
    static void SeedSubscribed(AnimalPlugin p)
    {
        // Replay the original post-Awake state, leaving the old exact binary
        // gate intact. Same actual OnDestroy/Update methods in both releases.
        Seed(p, "log", p.Logger); Seed(p, "directory", "fixture/animals");
        var go = new GameObject("LandscapeAnimals.Driver") { Persistent = true }; go.AddComponent<AnimalDriver>(); Seed(p, "host", go);
        CrusaderLibrary.OnLibraryLoadedDelegate handler = c => Seed(p, "nativeReady", true);
        Seed(p, "loaded", handler); CrusaderLibrary.Instance.LibraryLoaded += handler;
        var init = typeof(AnimalPlugin).GetField("initialized", Fields); init?.SetValue(null, true);
    }
    static void ShellRegression()
    {
        Reset(); var p = new AnimalPlugin(); SeedSubscribed(p);
        Call(p, "OnDestroy");
        Check(!GameObject.All[0].Destroyed, "TRANSIENT_SHELL_DESTROYED_PERSISTENT_DRIVER");
        Check(CrusaderLibrary.Instance.Subscribers == 1, "subscription must survive shell");
        CrusaderLibrary.Instance.Notify(); GameObject.All[0].Update();
        Check(AnimalRuntime.Constructed == 0, "delayed palette waits");
        LandscapeBridge.PaletteReady = true; GameObject.All[0].Update(); GameObject.All[0].Update();
        Check(AnimalRuntime.Constructed == 1 && AnimalRuntime.Ticks == 2, "driver must initialize once after shell loss");
        Call(p, "OnDestroy"); Check(AnimalRuntime.Disposed == 0, "later shell loss must preserve active runtime");
    }
    static AnimalPlugin Start() { var p = new AnimalPlugin(); Call(p, "Awake"); return p; }
    static void Candidate()
    {
        Reset(); var p = Start();
        Check(GameObject.All.Count == 1 && GameObject.All[0].Persistent, "Awake owns independent persistent object");
        Check(CrusaderLibrary.Instance.Subscribers == 1, "actual Awake subscribes");
        GameObject.All[0].Update(); GameObject.All[0].Update();
        Check(p.Logger.Lines.FindAll(x => x.Contains("native library pending")).Count == 1, "native wait bounded");
        Call(p,"OnDestroy"); Start(); Check(GameObject.All.Count == 1, "duplicate Awake cannot add owner");
        CrusaderLibrary.Instance.Notify(); GameObject.All[0].Update(); GameObject.All[0].Update();
        Check(p.Logger.Lines.FindAll(x => x.Contains("palette startup pending")).Count == 1, "palette wait bounded");
        LandscapeBridge.PaletteReady = true; GameObject.All[0].Update();
        Check(AnimalRuntime.Constructed == 1 && AnimalRuntime.Ticks == 1, "full production Awake-shell-Update route active");
        Call(GameObject.All[0].Component,"OnApplicationQuit"); GameObject.All[0].Destroy(); GameObject.All[0].Update();
        Check(AnimalRuntime.Disposed == 1 && CrusaderLibrary.Instance.Subscribers == 0, "persistent-owner quit cleanup once");
        Start(); Check(GameObject.All.Count == 1, "no respawn while quitting");
        Reset(); CrusaderLibrary.Instance.Notify(); LandscapeBridge.PaletteReady = true; p = Start(); Call(p,"OnDestroy");
        GameObject.All[0].Update(); Check(AnimalRuntime.Constructed == 1, "already loaded native callback replay");
        GameObject.All[0].Destroy(); Check(AnimalRuntime.Disposed == 1, "unexpected owner loss cleans up");
        Reset(); p = new AnimalPlugin(); p.Config.Enabled = false; Call(p,"Awake"); Call(p,"OnDestroy");
        Check(GameObject.All.Count == 0 && CrusaderLibrary.Instance.Subscribers == 0, "disabled allocates nothing");
        Reset(); AnimalDependencies.Reviewed = false; p = Start(); Call(p,"OnDestroy");
        Check(GameObject.All.Count == 0 && CrusaderLibrary.Instance.Subscribers == 0, "unreviewed binary allocates nothing");
        Reset(); GameObject.FailAdd = true; p = Start();
        Check(GameObject.All[0].Destroyed && CrusaderLibrary.Instance.Subscribers == 0, "partial startup releases failed host");
        Reset(); CrusaderLibrary.Instance.Notify(); LandscapeBridge.PaletteReady = true; AnimalRuntime.FailConstructor = true; p=Start();
        GameObject.All[0].Update(); GameObject.All[0].Update();
        Check(AnimalRuntime.Attempts == 1 && AnimalRuntime.Constructed == 0, "failed art/hooks construction no retries");
        Reset(); CrusaderLibrary.Instance.Notify(); LandscapeBridge.Fail=true; p=Start();
        GameObject.All[0].Update(); GameObject.All[0].Update();
        Check(AnimalRuntime.Attempts == 0 && p.Logger.Lines.FindAll(x=>x.Contains("could not start")).Count == 1, "missing palette dependency fails bounded");
        Reset(); CrusaderLibrary.Instance.Notify(); LandscapeBridge.PaletteReady=true; AnimalRuntime.FailTick=true; p=Start();
        GameObject.All[0].Update(); GameObject.All[0].Update();
        Check(AnimalRuntime.Constructed == 1 && AnimalRuntime.Ticks == 1, "balance failure isolated without repetitive scan");
    }
    static int Main()
    {
        try
        {
            ShellRegression();
#if !BASELINE
            Candidate();
#endif
            Console.WriteLine("ANIMAL_LIFECYCLE_OK " + checks); return 0;
        }
        catch(Exception ex) { Console.WriteLine("ANIMAL_LIFECYCLE_FAILED " + ex.GetBaseException().Message); return 42; }
    }
}
