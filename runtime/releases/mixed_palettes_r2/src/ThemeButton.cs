using BepInEx.Logging;
using CrusaderDE;
using Noesis;
using System;
using System.Reflection;

namespace LandscapeThemes
{
    // Editor-only placement menu. No map default or existing record is changed.
    internal sealed class ThemeButton
    {
        private static readonly FieldInfo viewModelField = typeof(MainViewModel).GetField("instance", BindingFlags.Static | BindingFlags.NonPublic);
        private readonly ManualLogSource log;
        private readonly PlacementPalettes palettes;
        private readonly ThemeState state;
        private Button terrain;
        private HUD_Main attached;
        private Grid root;
        private ComboBox selector;
        private bool failed, settingSelection;
        internal ThemeButton(ManualLogSource log, ThemeState state, ThemeArt art, PlacementPalettes palettes)
        { this.log = log; this.palettes = palettes; this.state = state; }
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
                terrain.Visibility = selector.Visibility;
                terrain.Content = state.Themed ? "Ground: Greek" : "Ground: Desert";
                int desired = palettes.Map.Selected == PaletteMap.Byzantine ? 1 : 0;
                if (selector.SelectedIndex != desired) { settingSelection = true; try { selector.SelectedIndex = desired; } finally { settingSelection = false; } }
            }
            catch (Exception ex) { failed = true; log.LogError("Placement palette menu failed; saved appearances remain. " + ex); Detach(); }
        }
        private void Attach(HUD_Main hud)
        {
            Detach(); attached = hud; root = hud.FindName("LayoutRoot") as Grid ?? throw new InvalidOperationException("HUD_Main.LayoutRoot missing");
            selector = new ComboBox
            {
                Width = 190, Height = 27, FontSize = 14, Padding = new Thickness(3, 1, 3, 1), Margin = new Thickness(516, 44, 0, 0),
                HorizontalAlignment = HorizontalAlignment.Left, VerticalAlignment = VerticalAlignment.Top,
                Background = new SolidColorBrush(Color.FromArgb(255, 79, 91, 48)), Foreground = new SolidColorBrush(Color.FromArgb(255, 255, 242, 202)),
                Visibility = Visibility.Hidden
            };
            selector.Items.Add(new ComboBoxItem { Content = "Trees: Desert" });
            selector.Items.Add(new ComboBoxItem { Content = "Trees: Greek" });
            selector.SelectionChanged += delegate
            {
                if (settingSelection || !InEditor || selector.SelectedIndex < 0) return;
                palettes.Map.Select(selector.SelectedIndex == 1 ? PaletteMap.Byzantine : PaletteMap.Desert);
                log.LogInfo("Editor placement palette: " + palettes.Map.Selected + "; existing objects unchanged.");
            };
            terrain = new Button
            {
                Content = "Ground: Desert", Width = 150, Height = 27, FontSize = 14,
                Padding = new Thickness(3, 1, 3, 1), Margin = new Thickness(360, 44, 0, 0),
                HorizontalAlignment = HorizontalAlignment.Left, VerticalAlignment = VerticalAlignment.Top,
                Background = selector.Background, Foreground = selector.Foreground, Visibility = Visibility.Hidden
            };
            terrain.Click += delegate
            {
                if (!InEditor) return;
                palettes.PreserveExistingTrees();
                state.Set(!state.Themed, "legacy ground selector");
            };
            Panel.SetZIndex(terrain, 100); root.Children.Add(terrain);
            Panel.SetZIndex(selector, 100); root.Children.Add(selector);
        }
        private void Detach() { if (root != null && selector != null) root.Children.Remove(selector); if (root != null && terrain != null) root.Children.Remove(terrain); root = null; terrain = null; selector = null; attached = null; }
    }
}
