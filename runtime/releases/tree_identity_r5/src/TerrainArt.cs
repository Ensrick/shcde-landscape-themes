using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

namespace LandscapeThemes
{
    // Private per-map references/imports. No global sprite array or source texture is changed.
    internal sealed class TerrainArt
    {
        internal sealed class Frame
        {
            internal int GM, Id, SourceGM, SourceId, Width, Height;
            internal string File;
            internal Vector2 Pivot;
            internal float PPU;
        }
        internal readonly List<Frame> Frames = new List<Frame>();
        private readonly string directory;
        private readonly List<UnityEngine.Object> retained = new List<UnityEngine.Object>();
        internal void Release() { foreach (var asset in retained) UnityEngine.Object.Destroy(asset); retained.Clear(); }
        internal TerrainArt(string directory, bool buildings = false)
        {
            this.directory = directory;
            string table = Path.Combine(directory, "frames.tsv");
            if (!System.IO.File.Exists(table)) return;
            var keys = new HashSet<string>();
            foreach (string raw in System.IO.File.ReadAllLines(table))
            {
                if (raw.Length == 0 || raw.StartsWith("#", StringComparison.Ordinal)) continue;
                string[] c = raw.Split('\t');
                if (c.Length != 10) throw new InvalidDataException("Terrain table requires 10 columns");
                int I(int n) => int.Parse(c[n], CultureInfo.InvariantCulture);
                float F(int n) => float.Parse(c[n], CultureInfo.InvariantCulture);
                var f = new Frame { GM = I(0), Id = I(1), SourceGM = I(2), SourceId = I(3), File = c[4],
                    Width = I(5), Height = I(6), Pivot = new Vector2(F(7), F(8)), PPU = F(9) };
                bool supported = buildings ? f.GM == 7 && IsHovel(f.Id) :
                    f.GM == 55 || f.GM == 56 || f.GM == 9 || f.GM == 2 || f.GM == 3 || (f.GM == 5 && IsSandyBank(f.Id));
                if (!supported || !keys.Add(f.GM + "/" + f.Id))
                    throw new InvalidDataException("Unsupported or duplicate terrain target " + raw);
                Frames.Add(f);
            }
        }
        // Only the thirteen reviewed sandy-bank frames; all other water art stays native.
        private static bool IsSandyBank(int id) =>
            (id >= 237 && id <= 240) || (id >= 269 && id <= 272) ||
            (id >= 301 && id <= 304) || id == 333;
        private static bool IsHovel(int id)
        {
            foreach (int first in new[] { 765, 781, 797, 813, 1192, 1208, 1224 })
                if (id >= first && id < first + 16) return true;
            return false;
        }
        internal void Append(spriteLoader loader, Dictionary<Sprite, Sprite> forward, Dictionary<Sprite, Sprite> reverse)
        {
            if (Frames.Count == 0) return;
            var stocks = new List<Sprite>();
            var textures = new List<Texture2D>();
            var pngFrames = new List<Frame>();
            var pending = new Dictionary<Sprite, Sprite>();
            var owned = new List<UnityEngine.Object>();
            try
            {
                foreach (Frame f in Frames)
                {
                    Sprite stock = loader.GetGMSprite((global::Enums.GM)f.GM, f.Id);
                    if (stock == null) throw new InvalidDataException("Missing native terrain " + f.GM + "/" + f.Id);
                    if (f.SourceGM != 0)
                    {
                        Sprite source = loader.GetGMSprite((global::Enums.GM)f.SourceGM, f.SourceId);
                        if (source == null || source.rect.width != f.Width || source.rect.height != f.Height ||
                            (source.pivot - Vector2.Scale(f.Pivot, source.rect.size)).sqrMagnitude > .01f || source.pixelsPerUnit != f.PPU)
                            throw new InvalidDataException("Native source geometry changed for " + f.SourceGM + "/" + f.SourceId);
                        Sprite made = Sprite.Create(source.texture, source.rect, f.Pivot, f.PPU, 0, SpriteMeshType.FullRect);
                        made.name = stock.name; made.hideFlags = HideFlags.HideAndDontSave;
                        owned.Add(made); pending.Add(stock, made);
                    }
                    else
                    {
                        string path = Path.GetFullPath(Path.Combine(directory, f.File));
                        if (!path.StartsWith(Path.GetFullPath(directory) + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase))
                            throw new InvalidDataException("Terrain path outside package");
                        var tex = new Texture2D(2, 2, TextureFormat.RGBA32, false); owned.Add(tex);
                        if (!ImageConversion.LoadImage(tex, System.IO.File.ReadAllBytes(path), false) || tex.width != f.Width || tex.height != f.Height)
                            throw new InvalidDataException("Bad terrain PNG " + f.File);
                        textures.Add(tex); stocks.Add(stock); pngFrames.Add(f);
                    }
                }
                if (textures.Count > 0)
                {
                    var atlas = new Texture2D(8, 8, TextureFormat.RGBA32, false) { name = "LandscapeThemes.selected-terrain", hideFlags = HideFlags.HideAndDontSave };
                    owned.Add(atlas);
                    Rect[] uv = atlas.PackTextures(textures.ToArray(), 2, 8192, false);
                    if (uv == null || uv.Length != textures.Count) throw new InvalidDataException("Terrain atlas packing failed");
                    for (int i = 0; i < textures.Count; i++)
                        if (Mathf.RoundToInt(uv[i].width * atlas.width) != textures[i].width || Mathf.RoundToInt(uv[i].height * atlas.height) != textures[i].height)
                            throw new InvalidDataException("Terrain atlas would rescale frame " + pngFrames[i].File);
                    atlas.filterMode = stocks[0].texture.filterMode; atlas.wrapMode = TextureWrapMode.Clamp;
                    atlas.Apply(false, true);
                    for (int i = 0; i < textures.Count; i++)
                    {
                        Frame f = pngFrames[i];
                        var rect = new Rect(Mathf.Round(uv[i].x * atlas.width), Mathf.Round(uv[i].y * atlas.height), f.Width, f.Height);
                        Sprite made = Sprite.Create(atlas, rect, f.Pivot, f.PPU, 0, SpriteMeshType.FullRect);
                        made.name = stocks[i].name; made.hideFlags = HideFlags.HideAndDontSave;
                        owned.Add(made); pending.Add(stocks[i], made);
                    }
                }
                foreach (var pair in pending)
                {
                    if (forward.TryGetValue(pair.Key, out Sprite old)) { reverse.Remove(old); UnityEngine.Object.Destroy(old); }
                    forward[pair.Key] = pair.Value; reverse[pair.Value] = pair.Key;
                }
            }
            catch
            {
                foreach (var asset in owned) UnityEngine.Object.Destroy(asset);
                throw;
            }
            retained.AddRange(owned);
            foreach (var texture in textures) UnityEngine.Object.Destroy(texture);
        }
    }
}
