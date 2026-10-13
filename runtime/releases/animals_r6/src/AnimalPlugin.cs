using BepInEx;
using BepInEx.Logging;
using SHCDESE.API.LowLevel;
using System;
using System.IO;
using UnityEngine;

namespace LandscapeAnimals
{
    [BepInPlugin("LandscapeAnimals", "Landscape animal palettes", "0.2.4")]
    [BepInDependency("000shcdese", "2.14.1")]
    [BepInDependency("LandscapeThemes", "0.4.2")]
    public sealed class AnimalPlugin : BaseUnityPlugin
    {
        // SHCDE destroys the plugin's Unity shell during startup. All later state
        // belongs to the independent DontDestroyOnLoad driver, not that shell.
        private static AnimalRuntime runtime;
        private static ManualLogSource log;
        private static string directory;
        private static IntPtr module;
        private static string evidenceMode;
        private static volatile bool nativeReady, stopping;
        private static bool initialized, trace, failed, balanceFault, waitingLogged, driverLogged, nativeWaitLogged;
        private static GameObject host;
        private static CrusaderLibrary.OnLibraryLoadedDelegate loaded;
        private static LandscapeBridge bridge;

        private void Awake()
        {
            if (initialized || stopping) return;
            log = Logger;
            if (!Config.Bind("General", "Enabled", true, "Replace future Byzantine animal placements with the approved Greek animals.").Value)
            { log.LogInfo("ANIMALS_DISABLED native animals retained"); return; }
            try
            {
                if (!AnimalDependencies.IsReviewedBinary())
                { log.LogError("ANIMALS_REFUSED unreviewed SE binary; native animal behavior retained"); return; }
                trace = Config.Bind("Diagnostics", "TraceFrames", false, "Bounded native animal-frame audit (up to4096 unique tuples per map); no art certification.").Value;
                evidenceMode=Config.Bind("Diagnostics","StatEvidence","PerUnit","Summary, PerUnit or Trace: bounded identity, applied-stat, draw and pack evidence.").Value;
                directory = Path.Combine(Path.GetDirectoryName(Info.Location), "animals");
                initialized = true;
                host = new GameObject("LandscapeAnimals.Driver") { hideFlags = HideFlags.HideAndDontSave };
                DontDestroyOnLoad(host); host.AddComponent<AnimalDriver>();
                loaded = context =>
                {
                    if (stopping || nativeReady) return;
                    module=context.ModuleHandle;
                    nativeReady = true;
                    log.LogInfo("ANIMALS_LIBRARY_READY version=0.2.4; Unity driver will initialize hooks");
                };
                CrusaderLibrary.Instance.LibraryLoaded += loaded;
                log.LogInfo("ANIMALS_SUBSCRIBED version=0.2.4; persistent main-thread driver active");
            }
            catch (Exception ex)
            {
                log.LogError("ANIMALS_STARTUP_FAILED native animals retained: " + ex);
                Shutdown("startup-failure");
                if (host != null) Destroy(host);
            }
        }

        internal static void Tick()
        {
            if (stopping || failed || runtime != null) return;
            if (!nativeReady)
            {
                if (!nativeWaitLogged) { nativeWaitLogged = true; log.LogInfo("ANIMALS_WAIT native library pending"); }
                return;
            }
            try
            {
                if (bridge == null) bridge = new LandscapeBridge();
                if (!bridge.Ready) { if (!waitingLogged) { waitingLogged = true; log.LogInfo("ANIMALS_WAIT palette startup pending"); } return; }
                runtime = new AnimalRuntime(log, bridge, directory, trace,module,evidenceMode);
                log.LogInfo("ANIMALS_DRIVER_READY version=0.2.4; runtime constructed; output observations pending");
            }
            catch (Exception ex) { failed = true; log.LogError("Animal extension could not start; existing landscape/native animals retained. " + ex); }
        }

        internal static void UpdateAnimals()
        {
            if (!initialized || stopping) return;
            if (!driverLogged) { driverLogged = true; log.LogInfo("ANIMALS_DRIVER_TICK version=0.2.4; persistent owner alive"); }
            Tick();
            if (balanceFault || runtime == null) return;
            try { runtime.Tick(); }
            catch (Exception ex) { balanceFault = true; log.LogError("Animal balance scan disabled after failure; placement art remains active. " + ex); }
        }

        private void OnDestroy()
        {
            // This is NOT process shutdown. Never detach hooks/subscriptions here.
            if (initialized && !stopping) log.LogInfo("ANIMALS_SHELL_DESTROYED persistent driver retained");
        }

        internal static void Shutdown(string reason)
        {
            if (stopping) return;
            stopping = true;
            if (loaded != null) { CrusaderLibrary.Instance.LibraryLoaded -= loaded; loaded = null; }
            nativeReady = false;
            AnimalRuntime previous = runtime; runtime = null;
            try { previous?.Dispose(); }
            catch (Exception ex) { log?.LogError("ANIMALS_CLEANUP_FAILED " + ex); }
            log?.LogInfo("ANIMALS_SHUTDOWN reason=" + reason);
        }
    }

    public sealed class AnimalDriver : MonoBehaviour
    {
        private void Update() => AnimalPlugin.UpdateAnimals();
        private void OnApplicationQuit() => AnimalPlugin.Shutdown("application-quit");
        private void OnDestroy() => AnimalPlugin.Shutdown("persistent-driver-destroyed");
    }
}
