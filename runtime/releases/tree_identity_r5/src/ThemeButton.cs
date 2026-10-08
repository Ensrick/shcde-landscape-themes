using BepInEx.Logging;
using CrusaderDE;
using Noesis;
using System;
using System.Reflection;
namespace LandscapeThemes
{
    // A single placement selector. Never writes the legacy map default.
    internal sealed class ThemeButton
    {
        private static readonly FieldInfo viewModelField = typeof(MainViewModel).GetField("instance", BindingFlags.Static | BindingFlags.NonPublic);
        private readonly ManualLogSource log;
        private readonly PlacementPalettes palettes;
        private HUD_Main attached;
        private Grid root;
        private ComboBox selector;
        private bool failed, settingSelection;
        internal ThemeButton(ManualLogSource log, ThemeState state, ThemeArt art, PlacementPalettes palettes)
        { this.log = log; this.palettes = palettes; }
        internal static bool InEditor
        { get { var vm = viewModelField?.GetValue(null) as MainViewModel; return vm != null && vm.IsMapEditorMode && vm.Show_HUD_Main; } }
        internal void Update()
        {
            if (failed) return;
            try
            {
                var vm = viewModelField?.GetValue(null) as MainViewModel;
                if (vm == null) return;
                if (vm.HUDmain != null && !ReferenceEquals(vm.HUDmain, attached)) Attach(vm.HUDmain);
                if (selector == null) return;
                selector.Visibility = InEditor ? Visibility.Visible : Visibility.Hidden;
                selector.IsHitTestVisible = InEditor;
                selector.IsEnabled = palettes.Ready;
                int desired = palettes.Map.Selected == PaletteMap.Byzantine ? 1 : 0;
                if (selector.SelectedIndex != desired)
                { settingSelection = true; try { selector.SelectedIndex = desired; } finally { settingSelection = false; } }
            }
            catch (Exception ex) { failed = true; log.LogError("Landscape placement menu failed; saved appearances remain. " + ex); Detach(); }
        }
        private void Attach(HUD_Main hud)
        {
            Detach(); attached = hud; root = hud.FindName("LayoutRoot") as Grid ?? throw new InvalidOperationException("HUD_Main.LayoutRoot missing");
            selector = new ComboBox
            {
                Width = 230, Height = 27, FontSize = 14, Padding = new Thickness(3, 1, 3, 1), Margin = new Thickness(360, 44, 0, 0),
                HorizontalAlignment = HorizontalAlignment.Left, VerticalAlignment = VerticalAlignment.Top,
                Background = new SolidColorBrush(Color.FromArgb(255, 79, 91, 48)), Foreground = new SolidColorBrush(Color.FromArgb(255, 255, 242, 202)),
                ToolTip = "Landscape and object appearance for new placements. Existing placements keep their appearance.",
                Visibility = Visibility.Hidden
            };
            selector.Items.Add(new ComboBoxItem { Content = "Landscape: Desert" });
            selector.Items.Add(new ComboBoxItem { Content = "Landscape: Byzantine" });
            selector.SelectionChanged += delegate
            {
                if (settingSelection || !InEditor || !palettes.Ready || selector.SelectedIndex < 0) return;
                RuntimeDiagnostics.Count("selection");
                palettes.Map.Select(selector.SelectedIndex == 1 ? PaletteMap.Byzantine : PaletteMap.Desert);
                log.LogInfo("Next placement landscape: " + palettes.Map.Selected + "; existing map unchanged.");
            };
            RuntimeDiagnostics.Event("menu", "attached");
            Panel.SetZIndex(selector, 100); root.Children.Add(selector);
        }
        private void Detach()
        { if (root != null && selector != null) root.Children.Remove(selector); root = null; selector = null; attached = null; }
    }
}
