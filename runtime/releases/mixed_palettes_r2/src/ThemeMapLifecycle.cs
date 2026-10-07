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
    internal sealed class ThemeMapLifecycle
    {
        private delegate EngineInterface.LoadMapReturnData EditorLoad(string path, bool editor);
        private delegate EngineInterface.LoadMapReturnData SaveLoad(string path);
        private delegate EngineInterface.LoadMapReturnData PlayLoad(int campaign, string path, bool dummy, bool multiplayer, int trailType, int trailId, bool classicBedouins);
        private delegate EngineInterface.LoadMapReturnData NewEditor(int size, int type, bool siege, bool multiplayer);
        private readonly List<Hook> hooks = new List<Hook>();
        private readonly ThemeState state;
        private readonly ManualLogSource log;
        private EditorLoad editorLoad;
        private SaveLoad saveLoad;
        private PlayLoad playLoad;
        private NewEditor newEditor;

        internal ThemeMapLifecycle(ManualLogSource log, ThemeState state)
        {
            this.log = log; this.state = state;
            editorLoad = Install("LoadMapFile", (EditorLoad)LoadEditor);
            saveLoad = Install("LoadSaveFile", (SaveLoad)LoadSave);
            playLoad = Install("loadMap", (PlayLoad)LoadPlay);
            newEditor = Install("newMapEditor", (NewEditor)CreateEditor);
        }
        private T Install<T>(string name, T replacement) where T : Delegate
        {
            MethodInfo method = typeof(EngineInterface).GetMethod(name, BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic)
                ?? throw new MissingMethodException("EngineInterface", name);
            var hook = new Hook(method, replacement); hooks.Add(hook);
            return hook.GenerateTrampoline<T>();
        }
        private void Begin(string reason)
        {
            state.Set(false, reason);
            PlacementPalettes.Current?.BeginMap();
            // Native map drawing can happen before the next Unity Update.
            TileSwap.SetActive(null);
            log.LogInfo("THEME_MAP_BEGIN: " + reason + "; default Desert until this map's metadata loads.");
        }
        private EngineInterface.LoadMapReturnData LoadEditor(string path, bool editor)
        { Begin("load map " + path); return editorLoad(path, editor); }
        private EngineInterface.LoadMapReturnData LoadSave(string path)
        { Begin("load save " + path); return saveLoad(path); }
        private EngineInterface.LoadMapReturnData LoadPlay(int campaign, string path, bool dummy, bool multiplayer, int trailType, int trailId, bool classicBedouins)
        { Begin("load map for play " + path); return playLoad(campaign, path, dummy, multiplayer, trailType, trailId, classicBedouins); }
        private EngineInterface.LoadMapReturnData CreateEditor(int size, int type, bool siege, bool multiplayer)
        { Begin("new editor map"); return newEditor(size, type, siege, multiplayer); }
    }
}
