using BepInEx.Logging;
using System;
using System.IO;
using UnityEngine;

namespace LandscapeThemes
{
    // Batch-only regression: new map, legacy map without metadata, explicit Desert,
    // and Byzantine files, including the native map-to-play route used outside editor.
    internal sealed class ThemePersistenceProbe
    {
        private readonly ManualLogSource log;
        private readonly string byzantine, desert, legacy;
        private int stage;
        private float next;
        internal ThemePersistenceProbe(ManualLogSource log, string themedMap)
        {
            this.log = log; byzantine = themedMap;
            desert = Path.Combine(Path.GetDirectoryName(themedMap), "Desert-Forest-QA.map");
            legacy = Path.Combine(Application.streamingAssetsPath, "Maps", "A Friend Indeed.map");
            Check(File.Exists(legacy), "Legacy stock test map unavailable");
            Check(!File.Exists(desert), "Refusing to overwrite Desert fixture");
        }
        private static void Check(bool value, string message)
        { if (!value) throw new InvalidOperationException(message); }
        internal bool Update(ThemeState state, ThemeArt ground)
        {
            if (Time.realtimeSinceStartup < next) return false;
            next = Time.realtimeSinceStartup + 2;
            switch (stage++)
            {
                case 0:
                    Check(state.Themed, "Byzantine fixture must be active first");
                    EditorDirector.instance.stopGameSim();
                    EditorDirector.instance.createNewMap(160, global::Enums.GameModes.BUILD, false, false);
                    break;
                case 1:
                    Check(!state.Themed, "Previous theme leaked into a fresh editor map");
                    TreeHeadlessAudit.ValidateGround(GameMap.instance, ground, false);
                    EditorDirector.instance.SaveSaveGameOrMap(desert, "Desert Forest QA", mapSave: true);
                    Check(File.Exists(desert), "Desert fixture save failed");
                    state.Set(true, "audit forces previous-map Byzantine state");
                    EditorDirector.instance.stopGameSim();
                    Check(EditorDirector.instance.loadMapIntoEditor(legacy, "Legacy stock QA"), "Legacy stock load failed");
                    break;
                case 2:
                    Check(!state.Themed, "Missing metadata inherited previous map's theme");
                    TreeHeadlessAudit.ValidateGround(GameMap.instance, ground, false);
                    log.LogInfo("THEME_PERSISTENCE: fresh map and legacy unmarked map default to Desert.");
                    EditorDirector.instance.stopGameSim();
                    Check(EditorDirector.instance.loadMapIntoEditor(byzantine, "Byzantine QA"), "Byzantine fixture reload failed");
                    break;
                case 3:
                    Check(state.Themed, "Byzantine metadata lost after legacy map");
                    TreeHeadlessAudit.ValidateGround(GameMap.instance, ground, true);
                    EditorDirector.instance.stopGameSim();
                    Check(EditorDirector.instance.loadMapIntoEditor(desert, "Desert QA"), "Desert fixture reload failed");
                    break;
                case 4:
                    Check(!state.Themed, "Explicit Desert metadata ignored");
                    TreeHeadlessAudit.ValidateGround(GameMap.instance, ground, false);
                    EditorDirector.instance.stopGameSim();
                    LoadForPlay(byzantine);
                    Check(state.Themed, "Byzantine metadata missing from native map-to-play load");
                    log.LogInfo("THEME_PERSISTENCE: native map-to-play loads Byzantine metadata outside editor loader.");
                    break;
                case 5:
                    LoadForPlay(desert);
                    Check(!state.Themed, "Explicit Desert map-to-play inherited Byzantine");
                    state.Set(true, "audit previous theme before legacy map-to-play");
                    LoadForPlay(legacy);
                    Check(!state.Themed, "Legacy map-to-play inherited Byzantine");
                    log.LogInfo("THEME_PERSISTENCE: explicit Desert and legacy map-to-play remain Desert.");
                    break;
                case 6:
                    // Same native file loader used by saves; no game-start state reset.
                    Check(EngineInterface.LoadSaveFile(byzantine).errorCode == 1, "Save-file entry point failed");
                    Check(state.Themed, "Save-file entry point lost embedded theme");
                    Check(EngineInterface.LoadSaveFile(desert).errorCode == 1, "Desert save-file entry point failed");
                    Check(!state.Themed, "Save-file entry point inherited previous theme");
                    log.LogInfo("THEME_PERSISTENCE: save-file loader respects both embedded theme values.");
                    return true;
            }
            return false;
        }
        private static void LoadForPlay(string path)
        {
            var data = EngineInterface.loadJustBuildMap(path, false, 0, 0, 0, 0, 0, 0, 0, 0, 0, false, false, false, false, new byte[0]);
            Check(data.errorCode == 1, "Native map-to-play failed: " + path);
        }
    }
}
