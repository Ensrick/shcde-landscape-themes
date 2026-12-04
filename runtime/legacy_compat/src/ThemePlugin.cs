using BepInEx;
using BepInEx.Configuration;
using BepInEx.Logging;
using SHCDESE.API.LowLevel;
using System;
using System.IO;
using UnityEngine;

namespace LandscapeThemes
{
    /// <summary>
    /// Landscape placement palette: one editor selector chooses the appearance of new
    /// themed tile set. Cosmetic only (Unity-side sprite swap); the choice is saved in the map.
    /// </summary>
    [BepInPlugin(Guid, Name, Version)]
    [BepInDependency(ScriptExtenderGuid, "2.0.0")]
    [BepInDependency("StrongholdStaticPreview", BepInDependency.DependencyFlags.SoftDependency)]
    // Shared observation binds after APIShared; older entry owners must install first.
    [BepInDependency("APIShared_Serp", BepInDependency.DependencyFlags.SoftDependency)]
    [BepInDependency("Pathfinding_Serp", BepInDependency.DependencyFlags.SoftDependency)]
    [BepInDependency("BugfixesAndQoL_Serp", BepInDependency.DependencyFlags.SoftDependency)]
    public sealed class ThemePlugin : BaseUnityPlugin
    {
        public const string Guid = "LandscapeThemes";
        public const string Name = "Landscape themes";
        public const string Version = "0.4.2.3";
        private const string ScriptExtenderGuid = "000shcdese";

        // The game destroys the plugin's own object during startup, so everything the plugin
        // needs later is held in static fields for the whole process.
        private static ManualLogSource log;
        private static string themesDirectory;
        private static bool subscribed;
        private static ThemeRuntime runtime;

        private void Awake()
        {
            log = Logger;
            RuntimeDiagnostics.Configure(log, Config.Bind("Diagnostics", "Enabled", true,
                "Bounded aggregate placement/load/render evidence in BepInEx log; no per-frame logging or disk writes.").Value);
            RuntimeDiagnostics.Event("startup", "subscribed", "version="+Version);
            themesDirectory = Path.Combine(Path.GetDirectoryName(Info.Location), "themes");
            ConfigEntry<bool> enabled = Config.Bind("General", "Enabled", true,
                "Master switch. false = no button, every map keeps the stock Desert ground. Takes effect at the next game start.");
            if (!enabled.Value)
            {
                log.LogInfo("Switched off in the config; every map keeps the stock Desert ground.");
                return;
            }
            if (subscribed) return;
            subscribed = true;
            // No game API before the Script Extender says the library is loaded (native AV otherwise).
            CrusaderLibrary.Instance.LibraryLoaded += context => Start(log, context);
            log.LogInfo($"{Name} {Version} waiting for the Script Extender; themes folder: {themesDirectory}");
        }

        private static void Start(ManualLogSource logSource, CrusaderLibraryLoadContext context)
        {
            try
            {
                if (runtime!=null) return;
                runtime=ThemeRuntime.Create(logSource,themesDirectory,context);
            }
            catch (Exception ex)
            {
                RuntimeDiagnostics.Event("startup", "failed", "reason="+ex.GetType().Name);
                logSource.LogError($"{Name} could not start; every map keeps the stock Desert ground. " + ex);
            }
        }
    }

    /// <summary>
    /// Calls Tick once per frame from a hidden GameObject that survives scene loads (the game
    /// destroys the plugin's own object during startup). Unity thread.
    /// </summary>
    public sealed class ThemeDriver : MonoBehaviour
    {
        private static Action tick;
        private static GameObject host;

        internal static IDisposable Run(Action perFrame)
        {
            if(perFrame==null)throw new ArgumentNullException(nameof(perFrame));
            if(host!=null || tick!=null)throw new InvalidOperationException("Theme driver already active.");
            GameObject pending=null;
            try
            {
                pending=new GameObject("LandscapeThemes.Driver") { hideFlags = HideFlags.HideAndDontSave };
                DontDestroyOnLoad(pending);
                pending.AddComponent<ThemeDriver>();
                host=pending;tick=perFrame;
                return new DriverLease(pending);
            }
            catch(Exception startup)
            {
                if(pending!=null)try { Destroy(pending); } catch(Exception cleanup) { host=pending;ThemeRuntime.RetainFailedPart(new DriverLease(pending));throw new ThemeCleanupFailure("Driver startup and rollback failed.",startup,cleanup); }
                throw;
            }
        }

        private sealed class DriverLease : IDisposable
        {
            private GameObject owned;
            internal DriverLease(GameObject value) { owned=value; }
            public void Dispose()
            {
                if(ReferenceEquals(owned,null))return;
                if(ReferenceEquals(host,owned))tick=null;
                try { Destroy(owned); }
                catch { ThemeRuntime.RetainFailedPart(this); throw; }
                if(ReferenceEquals(host,owned))host=null;
                owned=null;ThemeRuntime.ForgetFailedPart(this);
            }
        }
        private void Update() { if (ReferenceEquals(gameObject,host)) tick?.Invoke(); }
    }
}
