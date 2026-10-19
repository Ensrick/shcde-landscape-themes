using BepInEx.Logging;
using CrusaderDE;
using System.Reflection;

namespace LandscapeThemes
{
    // Historical type name retained for editor/placement compatibility only.
    // Framework owns the landscape selector. This type cannot attach a selector.
    internal sealed class ThemeButton
    {
        private static readonly FieldInfo viewModelField = typeof(MainViewModel).GetField("instance", BindingFlags.Static | BindingFlags.NonPublic);
        internal static bool InEditor
        { get { var vm = viewModelField?.GetValue(null) as MainViewModel; return vm != null && vm.IsMapEditorMode && vm.Show_HUD_Main; } }
        internal ThemeButton(ManualLogSource log, ThemeState state, ThemeArt art, PlacementPalettes palettes)
        { log.LogInfo("LANDSCAPE_LEGACY_MENU_RETIRED owner=Ensrick.LandscapeFramework existing_rendering=preserved migration=pending"); }
        internal void Update() { }
        private void Attach(HUD_Main hud) { }
    }
}
