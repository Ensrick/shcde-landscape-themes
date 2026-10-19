using BepInEx.Logging;
using MonoMod.RuntimeDetour;
using System;
using System.Collections.Generic;
using System.Reflection;

namespace LandscapeThemes
{
    // Reset BEFORE the native load (and before SE reads embedded mod data).
    // A missing archive entry must mean Desert, not the previous map's choice.
    // Do not reset at game-start/postLoading: those happen after metadata loads.
    internal sealed class ThemeMapLifecycle : IDisposable
    {
        private delegate EngineInterface.LoadMapReturnData EditorLoad(string path, bool editor);
        private delegate EngineInterface.LoadMapReturnData SaveLoad(string path);
        private delegate EngineInterface.LoadMapReturnData PlayLoad(int campaign, string path, bool dummy, bool multiplayer, int trailType, int trailId, bool classicBedouins);
        private delegate EngineInterface.LoadMapReturnData NewEditor(int size, int type, bool siege, bool multiplayer);
        private readonly List<Hook> hooks = new List<Hook>();
        private readonly ThemeState state;
        private readonly ManualLogSource log;
        private bool faulted;
        private EditorLoad editorLoad;
        private SaveLoad saveLoad;
        private PlayLoad playLoad;
        private NewEditor newEditor;

        internal ThemeMapLifecycle(ManualLogSource log, ThemeState state)
        {
            this.log = log; this.state = state;
            try
            {
                editorLoad = Install("LoadMapFile", (EditorLoad)LoadEditor);
                saveLoad = Install("LoadSaveFile", (SaveLoad)LoadSave);
                playLoad = Install("loadMap", (PlayLoad)LoadPlay);
                newEditor = Install("newMapEditor", (NewEditor)CreateEditor);
                foreach (Hook hook in hooks) hook.Apply();
            }
            catch (Exception startup)
            {
                try { Dispose(); }
                catch (Exception cleanup)
                { ThemeRuntime.RetainFailedPart(this); throw new ThemeCleanupFailure("Map lifecycle startup and rollback failed.", startup, cleanup); }
                throw;
            }
        }
        private T Install<T>(string name, T replacement) where T : Delegate
        {
            MethodInfo method = typeof(EngineInterface).GetMethod(name, BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic)
                ?? throw new MissingMethodException("EngineInterface", name);
            var hook = new Hook(method, replacement, new HookConfig { ManualApply = true }); hooks.Add(hook);
            return hook.GenerateTrampoline<T>();
        }
        public void Dispose()
        {
            // Keep originals and delegates rooted if a detach fails; callbacks then forward only.
            faulted = true;
            List<Exception> failures = null;
            for (int i = hooks.Count - 1; i >= 0; --i)
            {
                try { hooks[i].Dispose(); hooks.RemoveAt(i); }
                catch (Exception failure)
                { (failures ??= new List<Exception>()).Add(failure); }
            }
            if (failures != null) { ThemeRuntime.RetainFailedPart(this); throw new AggregateException("Map lifecycle hook cleanup failed.", failures); }
            ThemeRuntime.ForgetFailedPart(this);
        }
        private void Begin(string reason)
        {
            if (faulted) return;
            state.Set(false, reason);
            PlacementPalettes.Current?.BeginMap();
            // Native map drawing can happen before the next Unity Update.
            // Per-placement resolver remains configured; no global sprite table is active.
            log.LogInfo("THEME_MAP_BEGIN: " + reason + "; default Desert until this map's metadata loads.");
        }
        private EngineInterface.LoadMapReturnData LoadEditor(string path, bool editor)
        { Begin("load map " + path); try { return editorLoad(path, editor); } finally { if (!faulted) PlacementPalettes.Current?.EndMap(); } }
        private EngineInterface.LoadMapReturnData LoadSave(string path)
        { Begin("load save " + path); try { return saveLoad(path); } finally { if (!faulted) PlacementPalettes.Current?.EndMap(); } }
        private EngineInterface.LoadMapReturnData LoadPlay(int campaign, string path, bool dummy, bool multiplayer, int trailType, int trailId, bool classicBedouins)
        { Begin("load map for play " + path); try { return playLoad(campaign, path, dummy, multiplayer, trailType, trailId, classicBedouins); } finally { if (!faulted) PlacementPalettes.Current?.EndMap(); } }
        private EngineInterface.LoadMapReturnData CreateEditor(int size, int type, bool siege, bool multiplayer)
        { Begin("new editor map"); try { return newEditor(size, type, siege, multiplayer); } finally { if (!faulted) PlacementPalettes.Current?.EndMap(); } }
    }
}
