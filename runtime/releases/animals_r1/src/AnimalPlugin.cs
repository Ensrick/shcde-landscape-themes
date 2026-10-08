using BepInEx;
using BepInEx.Logging;
using SHCDESE.API.LowLevel;
using System;
using System.IO;
using UnityEngine;

namespace LandscapeAnimals
{
    [BepInPlugin("LandscapeAnimals", "Landscape animal palettes", "0.1.0")]
    [BepInDependency("000shcdese", "2.14.1")]
    [BepInDependency("LandscapeThemes", "0.4.2")]
    public sealed class AnimalPlugin : BaseUnityPlugin
    {
        private static AnimalRuntime runtime;
        private static ManualLogSource log;
        private static string directory;
        private static bool nativeReady, trace, failed;
        private static LandscapeBridge bridge;
        private void Awake()
        {
            log = Logger;
            if (!Config.Bind("General", "Enabled", false, "Experimental animal placement tracking; source review and live QA still pending.").Value) return;
            trace = Config.Bind("Diagnostics", "TraceFrames", false, "Bounded native animal-frame audit (up to4096 unique tuples per map); no art certification.").Value;
            directory = Path.Combine(Path.GetDirectoryName(Info.Location), "animals");
            CrusaderLibrary.Instance.LibraryLoaded += context =>
            {
                nativeReady = true;
                var host = new GameObject("LandscapeAnimals.Driver") { hideFlags = HideFlags.HideAndDontSave };
                DontDestroyOnLoad(host); host.AddComponent<AnimalDriver>();
            };
        }
        internal static void Tick()
        {
            if (!nativeReady || failed || runtime != null) return;
            try
            {
                if (bridge == null) bridge = new LandscapeBridge();
                if (!bridge.Ready) return;
                runtime = new AnimalRuntime(log, bridge, directory, trace);
            }
            catch (Exception ex) { failed = true; log.LogError("Animal extension could not start; existing landscape/native animals retained. " + ex); }
        }
    }
    public sealed class AnimalDriver : MonoBehaviour { private void Update() => AnimalPlugin.Tick(); }
}
