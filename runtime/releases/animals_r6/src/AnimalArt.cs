using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace LandscapeAnimals
{
    internal sealed class AnimalArt : IDisposable
    {
        private readonly string directory;
        private readonly AnimalFrameTable table = new AnimalFrameTable();
        private readonly Dictionary<string, Texture2D> atlases = new Dictionary<string, Texture2D>(StringComparer.Ordinal);
        private readonly Dictionary<string, Sprite> sprites = new Dictionary<string, Sprite>(StringComparer.Ordinal);
        internal Material Material { get; private set; }
        internal int Count => table.Count;
        internal bool BoarCoverage()
        {
            // 944 primary native frame keys plus 256 alternate movement keys.
            for(int image=1;image<=944;image++)if(!table.TryGet(87,222,image,false,2,out _))return false;
            for(int image=1;image<=256;image++)if(!table.TryGet(87,222,image,true,2,out _))return false;
            // Realize both atlas pages on the main thread before enabling placement.
            return Get(87,222,1,false,2)!=null && Get(87,222,944,false,2)!=null;
        }
        internal AnimalArt(string directory)
        {
            this.directory = directory;
            // No art file means diagnostic tracking only. Never substitute a static idle.
            string file = Path.Combine(directory, "frames.tsv");
            if (!File.Exists(file)) return;
            table.Load(File.ReadAllText(file));
            Shader shader = Shader.Find("Sprites/Default") ?? throw new InvalidOperationException("Sprite shader unavailable");
            Material = new Material(shader) { name = "LandscapeAnimals.RGB" };
        }
        internal Sprite Get(int type, int gm, int image, bool alt, int variant)
        {
            if (!table.TryGet(type, gm, image, alt, variant, out var frame)) return null;
            string key = type + ":" + gm + ":" + image + ":" + alt + ":" + variant;
            if (sprites.TryGetValue(key, out var found)) return found;
            if (!atlases.TryGetValue(frame.Atlas, out var texture))
            {
                byte[] bytes = File.ReadAllBytes(Path.Combine(directory, frame.Atlas));
                if (bytes.Length > 128 * 1024 * 1024) throw new InvalidDataException("Animal atlas size");
                texture = new Texture2D(2, 2, TextureFormat.RGBA32, false);
                if (!ImageConversion.LoadImage(texture, bytes, true)) { UnityEngine.Object.Destroy(texture); throw new InvalidDataException("Animal atlas PNG"); }
                texture.filterMode = FilterMode.Point; texture.wrapMode = TextureWrapMode.Clamp;
                atlases.Add(frame.Atlas, texture);
            }
            if (frame.X + frame.Width > texture.width || frame.Y + frame.Height > texture.height) throw new InvalidDataException("Animal atlas rectangle");
            // Metadata rectangles have top-left image origin; Unity has bottom-left origin.
            var sprite = Sprite.Create(texture, new Rect(frame.X, texture.height - frame.Y - frame.Height, frame.Width, frame.Height),
                new Vector2(frame.PivotX, frame.PivotY), 80, 0, SpriteMeshType.FullRect);
            sprites.Add(key, sprite); return sprite;
        }
        public void Dispose()
        {
            foreach (var sprite in sprites.Values) UnityEngine.Object.Destroy(sprite);
            foreach (var texture in atlases.Values) UnityEngine.Object.Destroy(texture);
            if (Material != null) UnityEngine.Object.Destroy(Material);
            sprites.Clear(); atlases.Clear();
        }
    }
}
