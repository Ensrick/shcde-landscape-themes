using BepInEx.Logging;
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

namespace LandscapeThemes
{
    // Private theme assets: never register a global GM override or change gmSprites.
    internal sealed class TreeArt
    {
        internal sealed class Variant
        {
            internal string Name;
            internal int GM;
            internal readonly Sprite[] Frames = new Sprite[4 * 148];
            internal readonly Sprite[] FallFrames = new Sprite[4 * 196];
        }
        private readonly ManualLogSource log;
        private readonly string directory;
        private readonly Dictionary<int, List<Variant>> groups = new Dictionary<int, List<Variant>>();
        private readonly List<UnityEngine.Object> owned = new List<UnityEngine.Object>();
        private bool failed;
        internal bool Loaded { get; private set; }
        internal Material Material { get; private set; }
        internal int FrameCount { get; private set; }
        internal int ExtraFallFrameCount { get; private set; }
        internal IEnumerable<Variant> Variants
        {
            get { foreach (var group in groups.Values) foreach (var variant in group) yield return variant; }
        }
        internal TreeArt(ManualLogSource log, string directory) { this.log = log; this.directory = directory; }
        internal static bool IsTreeGroup(int gm) => gm == 29 || gm == 30 || gm == 70;
        private static int Int(string s) => int.Parse(s, CultureInfo.InvariantCulture);
        private static float Float(string s) => float.Parse(s, CultureInfo.InvariantCulture);
        internal bool TryLoad()
        {
            if (Loaded) return true;
            if (failed) return false;
            var loader = spriteLoader.instance;
            if (loader == null || !loader.spritesLoaded || loader.plainMaterials[0] == null) return false;
            try
            {
                var textures = new Dictionary<string, Texture2D>(StringComparer.Ordinal);
                var variants = new Dictionary<string, Variant>(StringComparer.Ordinal);
                string root = Path.GetFullPath(directory).TrimEnd(Path.DirectorySeparatorChar) + Path.DirectorySeparatorChar;
                foreach (string line in File.ReadAllLines(Path.Combine(directory, "trees.tsv")))
                {
                    if (string.IsNullOrWhiteSpace(line) || line.StartsWith("#", StringComparison.Ordinal)) continue;
                    string[] c = line.Split('\t');
                    if (c.Length != 13) throw new FormatException("Tree table requires 13 columns.");
                    string name = c[0]; int gm = Int(c[1]), id = Int(c[2]);
                    if (!IsTreeGroup(gm) || id < 0 || id >= 148) throw new FormatException("Invalid tree group/frame.");
                    int angle = Int(c[12]);
                    if (angle != 45 && angle != 135 && angle != 225 && angle != 315) throw new FormatException("Invalid tree view.");
                    int slot = (angle - 45) / 90 * 148 + id;
                    if (!variants.TryGetValue(name, out Variant variant))
                    {
                        variant = new Variant { Name = name, GM = gm }; variants.Add(name, variant);
                    }
                    if (variant.GM != gm || variant.Frames[slot] != null) throw new FormatException("Duplicate/mixed tree frame.");
                    if (!textures.TryGetValue(c[3], out Texture2D texture))
                    {
                        string path = Path.GetFullPath(Path.Combine(directory, c[3]));
                        if (!path.StartsWith(root, StringComparison.OrdinalIgnoreCase)) throw new FormatException("Atlas outside theme directory.");
                        texture = new Texture2D(2, 2, TextureFormat.RGBA32, false) { name = "LandscapeThemes.TreeAtlas." + name };
                        Keep(texture);
                        if (!ImageConversion.LoadImage(texture, File.ReadAllBytes(path), true)) throw new IOException("Invalid tree PNG: " + path);
                        texture.wrapMode = TextureWrapMode.Clamp; texture.filterMode = FilterMode.Bilinear;
                        textures.Add(c[3], texture);
                    }
                    var rect = new Rect(Int(c[4]), Int(c[5]), Int(c[6]), Int(c[7]));
                    var pivot = new Vector2(Float(c[8]), Float(c[9])); float ppu = Float(c[10]);
                    if (rect.x < 0 || rect.y < 0 || rect.width <= 0 || rect.height <= 0 || rect.xMax > texture.width || rect.yMax > texture.height ||
                        pivot.x < 0 || pivot.x > 1 || pivot.y < 0 || pivot.y > 1 || ppu != 64 || c[11] != "Plain")
                        throw new FormatException("Invalid tree rectangle, root pivot or material.");
                    Sprite sprite = Sprite.Create(texture, rect, pivot, ppu, 0, SpriteMeshType.FullRect);
                    sprite.name = "LandscapeThemes." + name + ".view" + angle + "." + id; Keep(sprite); variant.Frames[slot] = sprite;
                }
                foreach (Variant variant in variants.Values)
                {
                    foreach (Sprite frame in variant.Frames) if (frame == null) throw new FormatException("Incomplete lifecycle: " + variant.Name);
                    if (!groups.TryGetValue(variant.GM, out List<Variant> list)) groups[variant.GM] = list = new List<Variant>();
                    list.Add(variant);
                }
                if (groups.Count != 3 || !groups.ContainsKey(29) || !groups.ContainsKey(30) || !groups.ContainsKey(70) || groups[29].Count != 3 || groups[30].Count != 3 || groups[70].Count != 1)
                    throw new FormatException("Expected three pines, three cypresses and one oak.");
                LoadFalls(root, variants, textures);
                ExtraFallFrameCount = 784;
                foreach (var list in groups.Values) list.Sort((a, b) => string.CompareOrdinal(a.Name, b.Name));
                Material = loader.plainMaterials[0]; FrameCount = variants.Count * 4 * 148; Loaded = true;
                log.LogInfo($"TREE_ART_READY: {variants.Count} shapes, {FrameCount} frames, private theme atlases; stock GM arrays untouched.");
                return true;
            }
            catch (Exception ex)
            {
                failed = true; groups.Clear();
                foreach (var asset in owned) if (asset != null) UnityEngine.Object.Destroy(asset);
                owned.Clear();
                log.LogError("Tree art unavailable; stock trees retained. " + ex); return false;
            }
        }
        private void LoadFalls(string root, Dictionary<string, Variant> variants, Dictionary<string, Texture2D> textures)
        {
            foreach (string line in File.ReadAllLines(Path.Combine(directory, "falls.tsv")))
            {
                if (string.IsNullOrWhiteSpace(line) || line.StartsWith("#", StringComparison.Ordinal)) continue;
                string[] c = line.Split('\t');
                if (c.Length != 13 || Int(c[1]) != 70 || !variants.TryGetValue(c[0], out Variant v)) throw new FormatException("Invalid fall variant.");
                int frame = Int(c[2]), angle = Int(c[12]);
                if (frame < 0 || frame >= 196 || angle < 45 || angle > 315 || (angle - 45) % 90 != 0) throw new FormatException("Invalid fall index/view.");
                int slot = (angle - 45) / 90 * 196 + frame;
                if (v.FallFrames[slot] != null) throw new FormatException("Duplicate fall frame.");
                if (!textures.TryGetValue(c[3], out Texture2D texture))
                {
                    string path = Path.GetFullPath(Path.Combine(directory, c[3]));
                    if (!path.StartsWith(root, StringComparison.OrdinalIgnoreCase)) throw new FormatException("Fall atlas outside root.");
                    texture = new Texture2D(2, 2, TextureFormat.RGBA32, false) { name = "LandscapeThemes.OakFall" }; Keep(texture);
                    if (!ImageConversion.LoadImage(texture, File.ReadAllBytes(path), true)) throw new IOException("Invalid fall atlas.");
                    texture.wrapMode = TextureWrapMode.Clamp; texture.filterMode = FilterMode.Bilinear; textures.Add(c[3], texture);
                }
                var rect = new Rect(Int(c[4]), Int(c[5]), Int(c[6]), Int(c[7]));
                var pivot = new Vector2(Float(c[8]), Float(c[9]));
                if (rect.x < 0 || rect.y < 0 || rect.width <= 0 || rect.height <= 0 || rect.xMax > texture.width || rect.yMax > texture.height || pivot.x < 0 || pivot.x > 1 || pivot.y < 0 || pivot.y > 1 || Float(c[10]) != 64 || c[11] != "Plain") throw new FormatException("Invalid fall crop/pivot.");
                Sprite sprite = Sprite.Create(texture, rect, pivot, 64, 0, SpriteMeshType.FullRect); Keep(sprite);
                sprite.name = "LandscapeThemes." + v.Name + ".fall." + angle + "." + frame; v.FallFrames[slot] = sprite;
            }
            foreach (Variant v in groups[70]) foreach (Sprite sprite in v.FallFrames) if (sprite == null) throw new FormatException("Incomplete dense oak fall.");
        }
        internal Sprite GetFall(int index, int gameX, int gameY, global::Enums.Dircs rotation)
        {
            if (!Loaded || index < 0 || index >= 196 || !groups.TryGetValue(70, out List<Variant> list)) return null;
            return list[Pick(70, gameX, gameY, list.Count)].FallFrames[ViewIndex(rotation) * 196 + index];
        }
        private void Keep(UnityEngine.Object obj) { obj.hideFlags = HideFlags.HideAndDontSave; owned.Add(obj); }
        // Logical map coordinates survive scrolling, camera changes, save/load and
        // sprite-pool reuse. No recruitment counter or animation-frame-dependent pick.
        internal static int Pick(int gm, int gameX, int gameY, int count)
        {
            unchecked
            {
                uint v = (uint)gameX * 0x9e3779b9u ^ (uint)gameY * 0x85ebca6bu ^ (uint)gm * 0xc2b2ae35u;
                v ^= v >> 16; v *= 0x7feb352du; v ^= v >> 15; v *= 0x846ca68bu; v ^= v >> 16;
                return (int)(v % (uint)count);
            }
        }
        internal static int ViewIndex(global::Enums.Dircs rotation)
        {
            switch (rotation)
            {
                case global::Enums.Dircs.East: return 1;
                case global::Enums.Dircs.South: return 2;
                case global::Enums.Dircs.West: return 3;
                default: return 0;
            }
        }
        internal Sprite Get(int gm, int image, int gameX, int gameY, global::Enums.Dircs rotation)
        {
            if (!Loaded || image < 1 || image > 148 || !groups.TryGetValue(gm, out List<Variant> list)) return null;
            return list[Pick(gm, gameX, gameY, list.Count)].Frames[ViewIndex(rotation) * 148 + image - 1];
        }
    }
}
