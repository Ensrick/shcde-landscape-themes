using BepInEx.Bootstrap;
using System;
using System.Reflection;

namespace LandscapeAnimals
{
    // Read-only inter-plugin contract. Offline Cecil tests pin the installed member types.
    // Never writes the existing palette, map records or the existing GUI.
    internal sealed class LandscapeBridge
    {
        private readonly PropertyInfo current, ready, loading, selected, inEditor;
        private readonly FieldInfo map;
        internal LandscapeBridge()
        {
            if (!Chainloader.PluginInfos.TryGetValue("LandscapeThemes", out var plugin)) throw new InvalidOperationException("LandscapeThemes dependency missing");
            Assembly asm = plugin.Instance.GetType().Assembly;
            Type p = asm.GetType("LandscapeThemes.PlacementPalettes", true), m = asm.GetType("LandscapeThemes.PaletteMap", true), b = asm.GetType("LandscapeThemes.ThemeButton", true);
            current = Property(p, "Current", p, true);
            ready = Property(p, "Ready", typeof(bool), false); loading = Property(p, "Loading", typeof(bool), false);
            selected = Property(m, "Selected", typeof(string), false); inEditor = Property(b, "InEditor", typeof(bool), true);
            map = p.GetField("Map", BindingFlags.NonPublic | BindingFlags.Instance) ?? throw new MissingFieldException(p.FullName, "Map");
            if (map.FieldType != m || !map.IsInitOnly) throw new InvalidOperationException("LandscapeThemes.Map contract changed");
        }
        private static PropertyInfo Property(Type type, string name, Type returns, bool isStatic)
        {
            var p = type.GetProperty(name, BindingFlags.NonPublic | BindingFlags.Static | BindingFlags.Instance);
            MethodInfo get = p?.GetGetMethod(true);
            if (p == null || p.PropertyType != returns || get == null || get.IsStatic != isStatic || get.GetParameters().Length != 0)
                throw new MissingMemberException(type.FullName, name);
            return p;
        }
        internal bool Ready { get { object p = current.GetValue(null); return p != null && (bool)ready.GetValue(p); } }
        internal bool TryPlacement(out bool greek)
        {
            greek = false; object p = current.GetValue(null);
            if (p == null || !(bool)ready.GetValue(p) || (bool)loading.GetValue(p) || !(bool)inEditor.GetValue(null)) return false;
            string style = (string)selected.GetValue(map.GetValue(p));
            if (style != "desert" && style != "byzantine") return false;
            greek = style == "byzantine"; return true;
        }
    }
}
