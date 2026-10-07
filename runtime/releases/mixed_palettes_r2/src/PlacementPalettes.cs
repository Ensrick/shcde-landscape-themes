using BepInEx.Logging;
using MonoMod.RuntimeDetour;
using R3;
using RedBird.Core.Memory;
using SHCDESE.API;
using SHCDESE.API.LowLevel;
using SHCDESE.EventAPI;
using SHCDESE.Interop;
using SHCDESE.Interop.Enums;
using System;
using System.Collections.Generic;
using System.Reflection;

namespace LandscapeThemes
{
    internal sealed class PlacementPalettes
    {
        internal static PlacementPalettes Current { get; private set; }
        internal readonly PaletteMap Map = new PaletteMap();
        private readonly ThemeState legacy;
        private readonly ManualLogSource log;
        private readonly List<IDisposable> subscriptions = new List<IDisposable>();
        private readonly List<Hook> hooks = new List<Hook>();
        [ThreadStatic] private static int editorDepth;
        [ThreadStatic] private static string parentPalette;
        private delegate long EditorPlace(IntPtr manager, int x, int y, eMappers mapper);
        private delegate long Growth(NativePointer<GameVegetationManager> manager, int id, int unknown);
        private EditorPlace originalEditor;
        private Growth originalGrowth;
        internal int Revision => Map.Revision;
        internal PlacementPalettes(ManualLogSource log, ThemeState legacy)
        {
            this.log = log; this.legacy = legacy; Current = this;
            if (!ModSaveDataAPI.Instance.RegisterModDataHandler("LandscapeThemes.Palettes", context => Map.Save(),
                (bytes, context) => { try { Map.Load(bytes); } catch (Exception ex) { Map.Clear(); log.LogError("Palette data invalid; legacy appearance retained. " + ex.Message); } }, () => Map.Clear()))
                throw new InvalidOperationException("Palette save handler already registered");
            Type editor = typeof(GameVegetationManagerAPI).Assembly.GetType("SHCDESE.Detours.BulkMapEditorDetours", true);
            originalEditor = Install(editor, "c_game_editor_place_vegetation_hook_impl", (EditorPlace)PlaceEditor);
            Type vegetation = typeof(GameVegetationManagerAPI).Assembly.GetType("SHCDESE.Detours.BulkVegetationDetours", true);
            originalGrowth = Install(vegetation, "c_game_vegetation_growth_handler_hook_impl", (Growth)Grow);
            subscriptions.Add(VegetationR3EventHooks.OnVegetationCreate.Observable.Subscribe(e =>
            {
                if (e.Phase != EventHookPhase.Post || e.ReturnValue <= 0) return;
                unsafe
                {
                    if (!GameVegetationManagerAPI.Instance.TryGetVegetationById(checked((int)e.ReturnValue), out GameVegetation* v) || v->r_TilePositionX != e.TileX || v->r_TilePositionY != e.TileY || v->r_VegetationType != e.VegetationType) return;
                    string palette = editorDepth > 0 ? Map.Selected : parentPalette;
                    // Ordinary scripted/gameplay births keep the map's legacy default;
                    // a growth spawn inherits its actual parent's recorded appearance.
                    if (palette == null) palette = DefaultTree((int)e.VegetationType);
                    Map.Remove('T', e.TileX, e.TileY);
                    Map.Place('T', e.TileX, e.TileY, (int)e.VegetationType, palette);
                }
            }));
            subscriptions.Add(VegetationR3EventHooks.OnVegetationDelete.Observable.Subscribe(e =>
            {
                if (e.Phase != EventHookPhase.Pre) return;
                unsafe { if (GameVegetationManagerAPI.Instance.TryGetVegetationById(e.VegetationId, out GameVegetation* v)) Map.Remove('T', v->r_TilePositionX, v->r_TilePositionY); }
            }));
            log.LogInfo("LANDSCAPE_PALETTES: persistent tree styles; selection changes new placements only.");
        }
        private T Install<T>(Type type, string name, T replacement) where T : Delegate
        {
            MethodInfo method = type.GetMethod(name, BindingFlags.Public | BindingFlags.Static) ?? throw new MissingMethodException(type.FullName, name);
            var hook = new Hook(method, replacement); hooks.Add(hook); return hook.GenerateTrampoline<T>();
        }
        private long PlaceEditor(IntPtr manager, int x, int y, eMappers mapper)
        { editorDepth++; try { return originalEditor(manager, x, y, mapper); } finally { editorDepth--; } }
        private long Grow(NativePointer<GameVegetationManager> manager, int id, int unknown)
        {
            string old = parentPalette;
            try
            {
                unsafe { if (GameVegetationManagerAPI.Instance.TryGetVegetationById(id, out GameVegetation* v)) parentPalette = Map.Resolve('T', v->r_TilePositionX, v->r_TilePositionY, (int)v->r_VegetationType, DefaultTree((int)v->r_VegetationType)); }
                return originalGrowth(manager, id, unknown);
            }
            finally { parentPalette = old; }
        }
        internal void BeginMap() => Map.Clear();
        internal unsafe void PreserveExistingTrees()
        {
            foreach (var v in GameVegetationManagerAPI.Instance.GetVegetationAsSpan())
                if (v.r_GlobalId != 0 && v.r_AliveState == AliveState.IsAlive && (int)v.r_VegetationType >= 1 && (int)v.r_VegetationType <= 4)
                    Map.CaptureDefault('T', v.r_TilePositionX, v.r_TilePositionY, (int)v.r_VegetationType, DefaultTree((int)v.r_VegetationType));
        }
        // Old Byzantine maps never replaced date palms. Preserve that appearance.
        private string DefaultTree(int type) => type == 2 ? PaletteMap.Desert : legacy.CurrentName;
        internal bool ThemedTree(int x, int y, int gm)
        {
            int type = gm == 70 ? 2 : gm == 29 ? 4 : gm == 30 ? 3 : gm == 31 ? 1 : 0;
            return Map.Resolve('T', x, y, type, DefaultTree(type)) == PaletteMap.Byzantine;
        }
        internal bool ThemedGhost => ThemeButton.InEditor && Map.Selected == PaletteMap.Byzantine;
    }
}
