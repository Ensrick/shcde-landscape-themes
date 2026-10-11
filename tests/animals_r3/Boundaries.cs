using System;
using System.Collections.Generic;
using System.Reflection;

namespace UnityEngine
{
    public enum HideFlags { HideAndDontSave }
    public class MonoBehaviour
    {
        protected static void DontDestroyOnLoad(GameObject go) { go.Persistent = true; }
        protected static void Destroy(GameObject go) { go.Destroy(); }
    }
    public class GameObject
    {
        public static readonly List<GameObject> All = new List<GameObject>();
        public static bool FailAdd;
        public bool Persistent, Destroyed;
        public HideFlags hideFlags;
        public object Component;
        public GameObject(string name) { All.Add(this); }
        public T AddComponent<T>() where T : new()
        { if (FailAdd) throw new Exception("injected component failure"); var t = new T(); Component = t; return t; }
        public void Destroy()
        {
            if (Destroyed) return; Destroyed = true;
            Component?.GetType().GetMethod("OnDestroy", BindingFlags.NonPublic | BindingFlags.Instance)?.Invoke(Component, null);
        }
        public void Update()
        { if (!Destroyed) Component?.GetType().GetMethod("Update", BindingFlags.NonPublic | BindingFlags.Instance)?.Invoke(Component, null); }
    }
}
namespace BepInEx.Logging
{
    public class ManualLogSource
    {
        public readonly List<string> Lines = new List<string>();
        public void LogInfo(object s) { Lines.Add(s.ToString()); }
        public void LogError(object s) { Lines.Add(s.ToString()); }
    }
}
namespace BepInEx
{
    [AttributeUsage(AttributeTargets.Class)] public class BepInPlugin : Attribute { public BepInPlugin(string a, string b, string c) {} }
    [AttributeUsage(AttributeTargets.Class, AllowMultiple=true)] public class BepInDependency : Attribute { public BepInDependency(string a, string b) {} }
    public class ConfigFile
    {
        public bool Enabled = true;
        public Entry<T> Bind<T>(string a, string key, T def, string help)
        { return new Entry<T> { Value = key == "Enabled" ? (T)(object)Enabled : def }; }
    }
    public class Entry<T> { public T Value; }
    public class PluginInfo { public string Location = "fixture/LandscapeAnimals.dll"; }
    public class BaseUnityPlugin : UnityEngine.MonoBehaviour
    {
        public readonly Logging.ManualLogSource Logger = new Logging.ManualLogSource();
        public readonly ConfigFile Config = new ConfigFile();
        public readonly PluginInfo Info = new PluginInfo();
    }
}
namespace SHCDESE.API { public class GameUnitManagerAPI {} }
namespace SHCDESE.API.LowLevel
{
    public class CrusaderLibrary
    {
        public static readonly CrusaderLibrary Instance = new CrusaderLibrary();
        public delegate void OnLibraryLoadedDelegate(object context);
        private OnLibraryLoadedDelegate handlers;
        public bool Ready;
        public int Subscribers => handlers?.GetInvocationList().Length ?? 0;
        public event OnLibraryLoadedDelegate LibraryLoaded
        {
            add { if (Ready) value(new object()); else handlers += value; }
            remove { handlers -= value; }
        }
        public void Notify() { Ready = true; var h = handlers; handlers = null; h?.Invoke(new object()); }
        public void Reset() { handlers = null; Ready = false; }
    }
}
namespace LandscapeAnimals
{
    internal static class AnimalDependencies
    { internal static bool Reviewed = true; internal static bool IsReviewedBinary() => Reviewed; }
    internal class LandscapeBridge
    {
        internal static bool PaletteReady, Fail;
        internal LandscapeBridge() { if (Fail) throw new Exception("injected dependency missing"); }
        internal bool Ready => PaletteReady;
    }
    internal class AnimalRuntime : IDisposable
    {
        internal static int Constructed, Ticks, Disposed, Attempts;
        internal static bool FailConstructor, FailTick;
        internal AnimalRuntime(BepInEx.Logging.ManualLogSource log, LandscapeBridge b, string dir, bool trace)
        { Attempts++; if (FailConstructor) throw new Exception("injected art/hook failure"); Constructed++; }
        internal void Tick() { Ticks++; if (FailTick) throw new Exception("injected balance failure"); }
        public void Dispose() { Disposed++; }
    }
}
