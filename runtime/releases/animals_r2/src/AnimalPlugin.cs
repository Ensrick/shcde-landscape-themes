using BepInEx;
using BepInEx.Logging;
using SHCDESE.API.LowLevel;
using System;
using System.IO;
using System.Security.Cryptography;
using SHCDESE.API;
using UnityEngine;

namespace LandscapeAnimals
{
    [BepInPlugin("LandscapeAnimals", "Landscape animal palettes", "0.2.0")]
    [BepInDependency("000shcdese", "2.14.1")]
    [BepInDependency("LandscapeThemes", "0.4.2")]
    public sealed class AnimalPlugin : BaseUnityPlugin
    {
        private static AnimalRuntime runtime;
        private static ManualLogSource log;
        private static string directory;
        private static volatile bool nativeReady;
        private static bool trace, failed, balanceFault, waitingLogged;
        private GameObject host;
        private CrusaderLibrary.OnLibraryLoadedDelegate loaded;
        private static LandscapeBridge bridge;
        private void Awake()
        {
            log = Logger;
            if (!Config.Bind("General", "Enabled", true, "Replace future Byzantine animal placements with the approved Greek animals.").Value) return;
            var se=typeof(GameUnitManagerAPI).Assembly;
            using (var stream=File.OpenRead(se.Location))
            using (var hash=SHA256.Create())
            {
                string digest=BitConverter.ToString(hash.ComputeHash(stream)).Replace("-", "").ToLowerInvariant();
                if (se.GetName().Version != new Version("2.14.1.0") || digest != "b170f163e69f7e8f64bda5874d282f4eb5ae5d9d1852e985ed6bef194c80d780")
                { log.LogError("ANIMALS_REFUSED unreviewed SE binary; native animal behavior retained"); return; }
            }
            trace = Config.Bind("Diagnostics", "TraceFrames", false, "Bounded native animal-frame audit (up to4096 unique tuples per map); no art certification.").Value;
            directory = Path.Combine(Path.GetDirectoryName(Info.Location), "animals");
            host = new GameObject("LandscapeAnimals.Driver") { hideFlags = HideFlags.HideAndDontSave };
            DontDestroyOnLoad(host); host.AddComponent<AnimalDriver>();
            loaded = context => { nativeReady = true; };
            CrusaderLibrary.Instance.LibraryLoaded += loaded;
            log.LogInfo("ANIMALS_SUBSCRIBED version=0.2.0; main-thread driver active; waiting for native library/palette readiness");
        }
        internal static void Tick()
        {
            if (!nativeReady || failed || runtime != null) return;
            try
            {
                if (bridge == null) bridge = new LandscapeBridge();
                if (!bridge.Ready) { if (!waitingLogged) { waitingLogged = true; log.LogInfo("ANIMALS_WAIT palette startup pending"); } return; }
                runtime = new AnimalRuntime(log, bridge, directory, trace);
            }
            catch (Exception ex) { failed = true; log.LogError("Animal extension could not start; existing landscape/native animals retained. " + ex); }
        }
        internal static void UpdateAnimals()
        {
            Tick();
            if (balanceFault || runtime == null) return;
            try { runtime.Tick(); }
            catch (Exception ex) { balanceFault = true; log.LogError("Animal balance scan disabled after failure; placement art remains active. " + ex); }
        }
        private void OnDestroy()
        {
            if (loaded != null) CrusaderLibrary.Instance.LibraryLoaded -= loaded;
            runtime?.Dispose(); runtime = null; nativeReady = false;
            if (host != null) Destroy(host);
        }
    }
    public sealed class AnimalDriver : MonoBehaviour { private void Update() => AnimalPlugin.UpdateAnimals(); }
}
