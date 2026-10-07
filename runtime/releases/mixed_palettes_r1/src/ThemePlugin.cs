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
    /// Landscape theme switch: a Map Editor button flips the ground between stock Desert and a
    /// themed tile set. Cosmetic only (Unity-side sprite swap); the choice is saved in the map.
    /// </summary>
    [BepInPlugin(Guid, Name, Version)]
    [BepInDependency(ScriptExtenderGuid, "2.0.0")]
    [BepInDependency("StrongholdStaticPreview", BepInDependency.DependencyFlags.SoftDependency)]
    public sealed class ThemePlugin : BaseUnityPlugin
    {
        public const string Guid = "LandscapeThemes";
        public const string Name = "Landscape themes";
        public const string Version = "0.3.0";
        private const string ScriptExtenderGuid = "000shcdese";

        // The game destroys the plugin's own object during startup, so everything the plugin
        // needs later is held in static fields for the whole process.
        private static ManualLogSource log;
        private static string themesDirectory;
        private static bool subscribed;

        private void Awake()
        {
            log = Logger;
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
            CrusaderLibrary.Instance.LibraryLoaded += _ => Start(log);
            log.LogInfo($"{Name} {Version} waiting for the Script Extender; themes folder: {themesDirectory}");
        }

        private static void Start(ManualLogSource logSource)
        {
            try
            {
                var theme = new ThemeArt(logSource, "byzantine", Path.Combine(themesDirectory, "byzantine"));
                var state = new ThemeState(logSource, theme.Name);
                state.Install();
                var palettes = new PlacementPalettes(logSource, state);
                TileSwap.Install(logSource);
                var button = new ThemeButton(logSource, state, theme, palettes);
                var applier = new ThemeApplier(logSource, state, theme);
                TreeSwap trees = null;
                try { trees = new TreeSwap(logSource, state, new TreeArt(logSource, Path.Combine(themesDirectory, "byzantine", "trees")),
                    new OliveArt(logSource, Path.Combine(themesDirectory, "byzantine", "terrain", "olive_atlas.png"))); }
                catch (Exception ex) { logSource.LogError("Trees could not start; ground themes remain available. " + ex); }
                var audit = TreeHeadlessAudit.FromCommandLine(logSource);
                var terrainAudit = TerrainHeadlessAudit.FromCommandLine(logSource);
                ThemeDriver.Run(() =>
                {
                    button.Update();
                    applier.Update();
                    trees?.Update();
                    audit?.Update(state, trees, theme);
                    terrainAudit?.Update(state, trees, theme);
                });
                logSource.LogInfo($"{Name} {Version} ready: Map Editor button, per-map save key '{ThemeState.SaveKey}', " +
                    $"theme '{theme.Name}' ({theme.FrameCount} frames listed, art: {theme.ArtKind}).");
            }
            catch (Exception ex)
            {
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

        internal static void Run(Action perFrame)
        {
            tick = perFrame;
            if (host != null) return;
            host = new GameObject("LandscapeThemes.Driver") { hideFlags = HideFlags.HideAndDontSave };
            DontDestroyOnLoad(host);
            host.AddComponent<ThemeDriver>();
        }

        private void Update() => tick?.Invoke();
    }
}
