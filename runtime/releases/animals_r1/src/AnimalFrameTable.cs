using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;

namespace LandscapeAnimals
{
    // Exact 1-based native sprite image + alt flag; no modulo/idle fallback.
    internal sealed class AnimalFrameTable
    {
        internal const string Header = "AnimalSprites/1";
        internal readonly struct Frame
        {
            internal readonly string Atlas;
            internal readonly int X, Y, Width, Height;
            internal readonly float PivotX, PivotY;
            internal Frame(string atlas, int x, int y, int width, int height, float pivotX, float pivotY)
            { Atlas = atlas; X = x; Y = y; Width = width; Height = height; PivotX = pivotX; PivotY = pivotY; }
        }
        private readonly Dictionary<string, Frame> frames = new Dictionary<string, Frame>(StringComparer.Ordinal);
        private static string Key(int type, int gm, int image, bool alt, int variant) => type + ":" + gm + ":" + image + ":" + alt + ":" + variant;
        internal int Count => frames.Count;
        internal bool TryGet(int type, int gm, int image, bool alt, int variant, out Frame frame) => frames.TryGetValue(Key(type, gm, image, alt, variant), out frame);
        internal void Load(string text)
        {
            var pending = new Dictionary<string, Frame>(StringComparer.Ordinal);
            using (var reader = new StringReader(text ?? ""))
            {
                if (reader.ReadLine() != Header) throw new InvalidDataException("Animal frame schema");
                string line;
                while ((line = reader.ReadLine()) != null)
                {
                    if (line.Length == 0 || line.StartsWith("#", StringComparison.Ordinal)) continue;
                    string[] p = line.Split('\t'); if (p.Length != 12) throw new InvalidDataException("Animal frame columns");
                    int type = Number(p[0]), gm = Number(p[1]), image = Number(p[2]), alt = Number(p[3]), variant = Number(p[4]);
                    string atlas = p[5]; int x = Number(p[6]), y = Number(p[7]), w = Number(p[8]), h = Number(p[9]);
                    float px = Float(p[10]), py = Float(p[11]);
                    if (type < 0 || type > 65535 || gm < 0 || gm > 65535 || image <= 0 || image > 65535 ||
                        alt < 0 || alt > 1 || variant < 0 || variant > 1 ||
                        !atlas.EndsWith(".png", StringComparison.Ordinal) || atlas.Length > 80 ||
                        atlas.IndexOfAny(Path.GetInvalidFileNameChars()) >= 0 || atlas.Contains("/") || atlas.Contains("\\") || atlas.Contains("..") ||
                        x < 0 || y < 0 || x > 16384 || y > 16384 || w <= 0 || h <= 0 || w > 2048 || h > 2048 || px < 0 || px > 1 || py < 0 || py > 1)
                        throw new InvalidDataException("Invalid animal frame");
                    string key = Key(type, gm, image, alt != 0, variant);
                    if (pending.ContainsKey(key)) throw new InvalidDataException("Duplicate native animal frame");
                    pending.Add(key, new Frame(atlas, x, y, w, h, px, py));
                }
            }
            frames.Clear(); foreach (var pair in pending) frames.Add(pair.Key, pair.Value);
        }
        private static int Number(string s)
        { if (!int.TryParse(s, NumberStyles.None, CultureInfo.InvariantCulture, out int v)) throw new InvalidDataException("Animal frame integer"); return v; }
        private static float Float(string s)
        { if (!float.TryParse(s, NumberStyles.AllowDecimalPoint, CultureInfo.InvariantCulture, out float v) || float.IsNaN(v) || float.IsInfinity(v)) throw new InvalidDataException("Animal frame pivot"); return v; }
    }
}
