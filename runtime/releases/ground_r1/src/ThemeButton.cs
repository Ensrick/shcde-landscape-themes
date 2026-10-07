using BepInEx.Logging;
using CrusaderDE;
using Noesis;
using System;
using System.Reflection;

namespace LandscapeThemes
{
    /// <summary>
    /// "Theme: Desert" / "Theme: Byzantine" toggle, a code-built Noesis button added to
    /// HUD_Main.LayoutRoot while the Map Editor HUD is up (the ByzantinePreview EditorButtons
    /// pattern; no XAML patch). Unity thread.
    /// </summary>
    internal sealed class ThemeButton
    {
        private const float Left = 360, Top = 44, ButtonWidth = 150, ButtonHeight = 27;
        // MainViewModel.Instance creates the view model when it does not exist yet; only the
        // game's own one is read, through its backing field.
        private static readonly FieldInfo viewModelField =
            typeof(MainViewModel).GetField("instance", BindingFlags.Static | BindingFlags.NonPublic);
        private readonly ManualLogSource log;
        private readonly ThemeState state;
        private readonly ThemeArt art;
        private HUD_Main attached;
        private Grid root;
        private Button button;
        private string shownLabel;
        private string lastTab;
        private bool failed;

        internal ThemeButton(ManualLogSource log, ThemeState state, ThemeArt art)
        {
            this.log = log ?? throw new ArgumentNullException(nameof(log));
            this.state = state ?? throw new ArgumentNullException(nameof(state));
            this.art = art ?? throw new ArgumentNullException(nameof(art));
        }

        internal void Update()
        {
            if (failed) return;
            try
            {
                if (viewModelField == null) throw new MissingFieldException(nameof(MainViewModel), "instance");
                MainViewModel vm = viewModelField.GetValue(null) as MainViewModel;
                if (vm == null) return;
                if (vm.HUDmain != null && !ReferenceEquals(vm.HUDmain, attached)) Attach(vm.HUDmain);
                if (button == null) return;
                bool show = vm.IsMapEditorMode && vm.Show_HUD_Main;
                if (show)
                {
                    // Which editor tab is which is not mapped yet; log each change so the button
                    // can later be limited to the landscape tab.
                    string tab = $"MEMode={vm.MEMode} SubMode={vm.SubMode} buildScreenID={vm.buildScreenID}";
                    if (tab != lastTab) { lastTab = tab; log.LogInfo("Map Editor tab: " + tab); }
                }
                button.Visibility = show ? Visibility.Visible : Visibility.Hidden;
                string label = !art.Available ? "Theme: no art" : state.Themed ? "Theme: " + Title(art.Name) : "Theme: Desert";
                if (label != shownLabel) { shownLabel = label; button.Content = label; }
            }
            catch (Exception ex)
            {
                failed = true;
                log.LogError("Theme button failed and was removed; saved map themes still apply. " + ex);
                try { Detach(); } catch (Exception) { }
            }
        }

        private void Attach(HUD_Main hud)
        {
            Detach();
            attached = hud;
            root = hud.FindName("LayoutRoot") as Grid ?? throw new InvalidOperationException("HUD_Main.LayoutRoot was not found.");
            button = new Button
            {
                Content = "Theme: Desert", Width = ButtonWidth, Height = ButtonHeight, FontSize = 14,
                Padding = new Thickness(3, 1, 3, 1),
                Margin = new Thickness(Left, Top, 0, 0),
                HorizontalAlignment = HorizontalAlignment.Left, VerticalAlignment = VerticalAlignment.Top,
                Background = new SolidColorBrush(Color.FromArgb(255, 79, 91, 48)),
                Foreground = new SolidColorBrush(Color.FromArgb(255, 255, 242, 202)),
                Visibility = Visibility.Hidden
            };
            shownLabel = null;
            button.Click += delegate { Toggle(); };
            Panel.SetZIndex(button, 100);
            root.Children.Add(button);
            log.LogInfo("Map Editor theme button ready.");
        }

        private void Toggle()
        {
            try
            {
                MainViewModel vm = viewModelField.GetValue(null) as MainViewModel;
                if (vm == null || !vm.IsMapEditorMode) return;
                if (!art.Available)
                {
                    log.LogWarning($"Theme button: theme '{art.Name}' has no usable art installed; Desert stays.");
                    return;
                }
                state.Set(!state.Themed, "Map Editor button");
            }
            catch (Exception ex)
            {
                log.LogError("Theme button click failed. " + ex);
            }
        }

        private void Detach()
        {
            if (root != null && button != null) root.Children.Remove(button);
            root = null;
            button = null;
            attached = null;
        }

        private static string Title(string name) =>
            name.Length == 0 ? name : char.ToUpperInvariant(name[0]) + name.Substring(1);
    }
}
