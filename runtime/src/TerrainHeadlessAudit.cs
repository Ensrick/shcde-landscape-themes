using BepInEx.Logging;
using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace LandscapeThemes
{
    // Exercises the real managed draw hooks without requiring native tree packets or a desktop.
    internal sealed class TerrainHeadlessAudit
    {
        private readonly ManualLogSource log;
        private readonly string output;
        private readonly float deadline;
        private bool done;
        private TerrainHeadlessAudit(ManualLogSource log, string output)
        { this.log = log; this.output = output; deadline = Time.realtimeSinceStartup + 300; }
        internal static TerrainHeadlessAudit FromCommandLine(ManualLogSource log)
        {
            if (!Application.isBatchMode) return null;
            string[] args = Environment.GetCommandLineArgs();
            for (int i = 0; i + 1 < args.Length; i++)
                if (args[i] == "-landscape-art-audit") return new TerrainHeadlessAudit(log, args[i + 1]);
            return null;
        }
        private static void Check(bool value, string message)
        { if (!value) throw new InvalidOperationException(message); }
        internal void Update(ThemeState state, TreeSwap trees, ThemeArt ground)
        {
            if (done) return;
            try
            {
                Check(Time.realtimeSinceStartup < deadline, "Sprite loader timed out");
                var loader = spriteLoader.instance;
                if (loader == null || !loader.spritesLoaded) return;
                Check(ground.TryLoad(), "Selected terrain failed to load");
                Check(ground.Terrain.Frames.Count == 2404 && ground.Buildings.Frames.Count == 112 && ground.Forward.Count == 2820 && ground.Reverse.Count == 2820,
                    "Incomplete or non-reversible terrain table: " + ground.Forward.Count);
                Check(trees != null && trees.Olives.TryLoad() && trees.Art.TryLoad(), "Tree art did not load");
                Check(trees.Art.FrameCount == 3552, "Forest package changed frame count");
                var drawFrames = new List<TerrainArt.Frame>(ground.Terrain.Frames);
                drawFrames.AddRange(ground.Buildings.Frames);
                TileSwap.SetActive(ground.Forward);
                foreach (TerrainArt.Frame f in drawFrames)
                {
                    Sprite stock = loader.GetGMSprite((global::Enums.GM)f.GM, f.Id);
                    Check(ground.Forward.TryGetValue(stock, out Sprite themed), "Missing target " + f.GM + "/" + f.Id);
                    Check(themed.rect.width == f.Width && themed.rect.height == f.Height && themed.pixelsPerUnit == f.PPU &&
                        (themed.pivot - Vector2.Scale(f.Pivot, themed.rect.size)).sqrMagnitude < .01f, "Source geometry changed " + f.GM + "/" + f.Id);
                    var tile = new GameMapTile();
                    Sprite drawn;
                    if (f.GM == 9 || f.GM == 3) drawn = SpriteMapping.getChevronImage(tile, f.GM, f.Id);
                    else { SpriteMapping.setGenericBuildingTileGraphic(tile, f.GM, f.Id, 0); drawn = tile.tileImage; }
                    Check(drawn == themed && ground.Reverse[themed] == stock, "Hook or reverse mapping failed " + f.GM + "/" + f.Id);
                    Check(loader.GetGMSprite((global::Enums.GM)f.GM, f.Id) == stock, "Global source sprite mutated");
                }
                TileSwap.SetActive(null);
                foreach (TerrainArt.Frame f in drawFrames)
                {
                    var tile = new GameMapTile();
                    Sprite stock = loader.GetGMSprite((global::Enums.GM)f.GM, f.Id);
                    Sprite drawn;
                    if (f.GM == 9 || f.GM == 3) drawn = SpriteMapping.getChevronImage(tile, f.GM, f.Id);
                    else { SpriteMapping.setGenericBuildingTileGraphic(tile, f.GM, f.Id, 0); drawn = tile.tileImage; }
                    Check(drawn == stock, "Desert restoration failed " + f.GM + "/" + f.Id);
                }
                var unrelated = new GameMapTile();
                TileSwap.SetActive(ground.Forward);
                SpriteMapping.setGenericBuildingTileGraphic(unrelated, 7, 1, 0);
                Check(unrelated.tileImage == loader.GetGMSprite((global::Enums.GM)7, 1), "Unrelated GM7 building changed");
                TileSwap.SetActive(null);
                var host = new GameObject("LandscapeThemes.OliveAudit") { hideFlags = HideFlags.HideAndDontSave };
                try
                {
                    var renderer = host.AddComponent<SpriteRenderer>();
                    for (int frame = 1; frame <= 148; frame++)
                    {
                        state.Set(false, "olive audit native");
                        SpriteMapping.SetBodySprite(renderer, 31, frame, 0, false, 0, 8);
                        Sprite stock = renderer.sprite; Material material = renderer.sharedMaterial; Color color = renderer.color;
                        state.Set(true, "olive audit themed");
                        SpriteMapping.SetBodySprite(renderer, 31, frame, 0, false, 0, 8);
                        Sprite themed = trees.Olives.Get(frame);
                        Check(renderer.sprite == themed && themed != stock, "Olive routing failed " + frame);
                        Check(themed.rect == stock.rect && themed.pivot == stock.pivot && themed.pixelsPerUnit == stock.pixelsPerUnit &&
                            themed.texture.width == stock.texture.width && themed.texture.height == stock.texture.height, "Olive geometry/UV changed");
                        Check(renderer.sharedMaterial == material && renderer.color == color, "Olive palette, shadow or transparency changed");
                        state.Set(false, "olive audit restore");
                        SpriteMapping.SetBodySprite(renderer, 31, frame, 0, false, 0, 8);
                        Check(renderer.sprite == stock && SpriteMapping.getBodyImage(31, frame) == stock, "Olive global sprite or restoration failed");
                    }
                }
                finally { UnityEngine.Object.Destroy(host); }
                TerrainArt.Frame cliff32 = ground.Terrain.Frames.Find(f => f.GM == 9 && f.Id == 32);
                Sprite nativeCliff32 = loader.GetGMSprite((global::Enums.GM)9, 32);
                Check(cliff32 != null && cliff32.SourceGM == 0 && cliff32.Width == nativeCliff32.rect.width &&
                    cliff32.Height == nativeCliff32.rect.height && (nativeCliff32.pivot - Vector2.Scale(cliff32.Pivot, nativeCliff32.rect.size)).sqrMagnitude < .01f,
                    "Cliff 32 must preserve the full native cliff, not the small blue SH1 placeholder");
                Finish("PASS: 2404 selected terrain entries and all 112 house pieces through actual ground/slope/cliff/height-side/building hooks, package dimensions/pivots, 2820 reversible mappings; unrelated GM7 art unchanged; cliff 32 retains full native cliff geometry; all 148 olive frames through body hook with original foliage material, UVs and opacity; Desert restoration and global sprite isolation; 3552 forest frames loaded.\nScope: managed draw/asset audit. Visual map composition, house placement/overlap, native brush placement and map save/reload require separate review.");
            }
            catch (Exception ex) { Finish("FAIL: " + ex); }
        }
        private void Finish(string message)
        {
            done = true; log.LogInfo("TERRAIN_AUDIT: " + message);
            Directory.CreateDirectory(Path.GetDirectoryName(output)); File.WriteAllText(output, message + "\n");
            Application.Quit(message.StartsWith("PASS:", StringComparison.Ordinal) ? 0 : 1);
        }
    }
}
