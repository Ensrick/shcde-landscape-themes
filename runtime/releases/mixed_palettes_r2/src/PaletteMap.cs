using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;

namespace LandscapeThemes
{
    // Independent of Unity/native pointers so persistence can be exercised offline.
    // A coordinate + semantic type is persistent; pooled draw IDs are never saved.
    internal sealed class PaletteMap
    {
        internal const string Desert = "desert", Byzantine = "byzantine";
        internal const string Header = "LandscapePalettes/1\n";
        private readonly object gate = new object();
        private readonly Dictionary<string, string> entries = new Dictionary<string, string>(StringComparer.Ordinal);
        private string selected = Desert;
        private int revision;
        internal string Selected { get { lock (gate) return selected; } }
        internal int Revision { get { lock (gate) return revision; } }
        internal int Count { get { lock (gate) return entries.Count; } }
        internal static bool Known(string palette) => palette == Desert || palette == Byzantine;
        internal void Select(string palette)
        {
            if (!Known(palette)) throw new ArgumentException("Unknown editor palette", nameof(palette));
            lock (gate) selected = palette; // Selecting never changes placed appearance or revision.
        }
        private static string Key(char family, int x, int y, int type)
        {
            if (x < 0 || x > 4095 || y < 0 || y > 4095 || type < 0 || type > 65535) throw new ArgumentOutOfRangeException();
            if (family != 'T' && family != 'G' && family != 'B') throw new ArgumentException("Unknown appearance family");
            return family + ":" + x + ":" + y + ":" + type;
        }
        internal void Place(char family, int x, int y, int type, string palette)
        {
            if (string.IsNullOrEmpty(palette) || palette.Length > 80 || palette.IndexOf('\0') >= 0) throw new ArgumentException("Invalid palette");
            string key = Key(family, x, y, type);
            lock (gate) { if (!entries.TryGetValue(key, out string old) || old != palette) { entries[key] = palette; revision++; } }
        }
        internal string Resolve(char family, int x, int y, int type, string legacyDefault)
        {
            lock (gate)
            {
                if (!entries.TryGetValue(Key(family, x, y, type), out string palette)) return Known(legacyDefault) ? legacyDefault : Desert;
                // Preserve unknown catalogue IDs in metadata but render native as fallback.
                return Known(palette) ? palette : Desert;
            }
        }
        internal void CaptureDefault(char family, int x, int y, int type, string palette)
        {
            if (!Known(palette)) throw new ArgumentException("Unknown legacy palette");
            lock (gate)
            {
                string key = Key(family, x, y, type);
                if (!entries.ContainsKey(key)) { entries[key] = palette; revision++; }
            }
        }
        internal void Remove(char family, int x, int y)
        {
            string prefix = family + ":" + x + ":" + y + ":";
            lock (gate) { foreach (string key in entries.Keys.Where(k => k.StartsWith(prefix, StringComparison.Ordinal)).ToArray()) entries.Remove(key); revision++; }
        }
        internal void Clear()
        { lock (gate) { entries.Clear(); selected = Desert; revision++; } }
        internal byte[] Save()
        {
            lock (gate)
            {
                using (var buffer = new MemoryStream())
                using (var writer = new BinaryWriter(buffer, Encoding.UTF8))
                {
                    writer.Write(Encoding.ASCII.GetBytes(Header)); writer.Write(entries.Count);
                    foreach (var entry in entries.OrderBy(e => e.Key, StringComparer.Ordinal)) { writer.Write(entry.Key); writer.Write(entry.Value); }
                    writer.Flush(); return buffer.ToArray();
                }
            }
        }
        internal void Load(byte[] bytes)
        {
            // Parse transactionally; corrupt bytes cannot leave half a map loaded.
            if (bytes == null || bytes.Length > 16 * 1024 * 1024) throw new InvalidDataException("Palette metadata size");
            var pending = new Dictionary<string, string>(StringComparer.Ordinal);
            using (var buffer = new MemoryStream(bytes, false))
            using (var reader = new BinaryReader(buffer, Encoding.UTF8))
            {
                if (Encoding.ASCII.GetString(reader.ReadBytes(Header.Length)) != Header) throw new InvalidDataException("Unknown palette schema");
                int count = reader.ReadInt32(); if (count < 0 || count > 1000000) throw new InvalidDataException("Palette entry count");
                for (int i = 0; i < count; i++)
                {
                    string key = reader.ReadString(), value = reader.ReadString(); string[] parts = key.Split(':');
                    if (parts.Length != 4 || parts[0].Length != 1 || !int.TryParse(parts[1], out int x) || !int.TryParse(parts[2], out int y) || !int.TryParse(parts[3], out int type) || Key(parts[0][0], x, y, type) != key || value.Length == 0 || value.Length > 80 || value.IndexOf('\0') >= 0 || pending.ContainsKey(key)) throw new InvalidDataException("Invalid palette record");
                    pending.Add(key, value);
                }
                if (buffer.Position != buffer.Length) throw new InvalidDataException("Trailing palette data");
            }
            lock (gate) { entries.Clear(); foreach (var pair in pending) entries.Add(pair.Key, pair.Value); selected = Desert; revision++; }
        }
    }
}
