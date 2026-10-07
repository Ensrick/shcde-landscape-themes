using BepInEx.Logging;
using System;
using System.IO;
using UnityEngine;

namespace LandscapeThemes
{
    // Same atlas dimensions/UVs as native treeSprites: its foliage mask stays aligned.
    internal sealed class OliveArt
    {
        private readonly ManualLogSource log;
        private readonly string file;
        private readonly Sprite[] frames = new Sprite[148];
        private bool failed;
        internal bool Loaded { get; private set; }
        internal OliveArt(ManualLogSource log, string file) { this.log = log; this.file = file; }
        internal Sprite Get(int image) => Loaded && image >= 1 && image <= frames.Length ? frames[image - 1] : null;
        internal bool TryLoad()
        {
            if (Loaded) return true;
            if (failed || spriteLoader.instance == null || !spriteLoader.instance.spritesLoaded) return false;
            Texture2D atlas = null;
            try
            {
                Sprite first = SpriteMapping.getBodyImage(31, 1);
                atlas = new Texture2D(2, 2, TextureFormat.RGBA32, false) { name = "LandscapeThemes.olive-darker", hideFlags = HideFlags.HideAndDontSave };
                if (!ImageConversion.LoadImage(atlas, File.ReadAllBytes(file), false) || atlas.width != first.texture.width || atlas.height != first.texture.height)
                    throw new InvalidDataException("Olive atlas no longer matches native foliage UVs");
                atlas.filterMode = first.texture.filterMode; atlas.wrapMode = first.texture.wrapMode;
                for (int i = 0; i < frames.Length; i++)
                {
                    Sprite source = SpriteMapping.getBodyImage(31, i + 1);
                    if (source.texture != first.texture) throw new InvalidDataException("Olives no longer share one native atlas");
                    frames[i] = Sprite.Create(atlas, source.rect,
                        new Vector2(source.pivot.x / source.rect.width, source.pivot.y / source.rect.height), source.pixelsPerUnit, 0, SpriteMeshType.FullRect);
                    frames[i].name = source.name; frames[i].hideFlags = HideFlags.HideAndDontSave;
                }
                atlas.Apply(false, true); Loaded = true;
                log.LogInfo("OLIVE_THEME: 148 darker native frames ready; original foliage UVs, alpha and palettes preserved.");
                return true;
            }
            catch (Exception ex)
            {
                failed = true;
                foreach (Sprite frame in frames) if (frame != null) UnityEngine.Object.Destroy(frame);
                if (atlas != null) UnityEngine.Object.Destroy(atlas);
                log.LogError("Olive art failed; native olives retained. " + ex);
                return false;
            }
        }
    }
}
