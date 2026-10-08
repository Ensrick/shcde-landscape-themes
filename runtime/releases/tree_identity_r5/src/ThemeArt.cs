using BepInEx.Logging;
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;

namespace LandscapeThemes
{
    /// <summary>
    /// One theme's replacement frames. install.ps1 turns the theme's manifest.json into frames.tsv
    /// (one line per frame: group, sprite id, png, w, h, pivotX, pivotY). The PNGs are packed into
    /// one atlas and made into sprites with the stock frame's exact size, pivot and name, lazily on
    /// the Unity thread once the game's sprites exist. Pixels are never read from stock art.
    /// </summary>
    internal sealed class ThemeArt
    {
        private struct Frame
        {
            internal int Id;
            internal string File;
            internal int Width, Height;
        }

        private const string MacroGroup = "tile_land_macros";
        private readonly ManualLogSource log;
        private readonly string directory;
        private readonly List<Frame> frames = new List<Frame>();
        private Sprite firstStock;
        private bool loadFailed, waitingLogged;
        private readonly List<UnityEngine.Object> owned = new List<UnityEngine.Object>();
        internal readonly TerrainArt Terrain;
        internal readonly TerrainArt Buildings;

        internal ThemeArt(ManualLogSource log, string name, string directory)
        {
            this.log = log ?? throw new ArgumentNullException(nameof(log));
            Name = name;
            this.directory = directory;
            Terrain = new TerrainArt(Path.Combine(directory, "terrain"));
            Buildings = new TerrainArt(Path.Combine(directory, "buildings"), true);
            ArtKind = "none";
            string table = Path.Combine(directory, "frames.tsv");
            if (!File.Exists(table))
            {
                log.LogWarning($"Theme '{name}': {table} is missing; the button will say so and Desert stays.");
                return;
            }
            int lineNo = 0;
            foreach (string raw in File.ReadAllLines(table))
            {
                lineNo++;
                string line = raw.Trim();
                if (line.Length == 0) continue;
                if (line.StartsWith("#", StringComparison.Ordinal))
                {
                    int at = line.IndexOf("art=", StringComparison.Ordinal);
                    if (at >= 0) ArtKind = line.Substring(at + 4).Split(' ')[0];
                    continue;
                }
                string[] cells = line.Split('\t');
                if (cells.Length < 5 || cells[0] != MacroGroup ||
                    !int.TryParse(cells[1], NumberStyles.Integer, CultureInfo.InvariantCulture, out int id) ||
                    !int.TryParse(cells[3], NumberStyles.Integer, CultureInfo.InvariantCulture, out int w) ||
                    !int.TryParse(cells[4], NumberStyles.Integer, CultureInfo.InvariantCulture, out int h))
                {
                    log.LogWarning($"Theme '{name}': frames.tsv line {lineNo} skipped (only {MacroGroup} frames are supported): {line}");
                    continue;
                }
                frames.Add(new Frame { Id = id, File = cells[2], Width = w, Height = h });
            }
        }

        internal string Name { get; }
        internal string ArtKind { get; private set; }
        internal int FrameCount => frames.Count;
        internal bool Available => frames.Count > 0 && !loadFailed;
        internal bool Loaded => !loadFailed && GroundForward.Count > 0;

        /// <summary>Stock sprite to theme sprite, and back. Filled by TryLoad.</summary>
        internal Dictionary<Sprite, Sprite> Forward { get; } = new Dictionary<Sprite, Sprite>();
        internal Dictionary<Sprite, Sprite> Reverse { get; } = new Dictionary<Sprite, Sprite>();
        internal Dictionary<Sprite, Sprite> GroundForward { get; } = new Dictionary<Sprite, Sprite>();
        internal Dictionary<Sprite, Sprite> BuildingForward { get; } = new Dictionary<Sprite, Sprite>();

        /// <summary>
        /// Builds the sprites if needed. Unity thread. Returns false while the game's sprites do
        /// not exist yet, or for good when the art is unusable (logged once).
        /// </summary>
        internal bool TryLoad()
        {
            if (!Available) return false;
            spriteLoader loader = spriteLoader.instance;
            if (loader == null || !loader.spritesLoaded)
            {
                if (!waitingLogged) { waitingLogged=true; RuntimeDiagnostics.Event("art", "waiting_sprites"); }
                return false;
            }
            if (Forward.Count > 0)
            {
                // The game rebuilds its sprite arrays only at boot; rebuild ours if it ever did.
                if (ReferenceEquals(loader.GetGMSprite(global::Enums.GM.GM_MACRO_LAND, frames[0].Id), firstStock)) return true;
                log.LogWarning($"Theme '{Name}': the stock {MacroGroup} sprites changed; rebuilding the theme sprites.");
                ReleaseAssets();
            }
            try
            {
                RuntimeDiagnostics.Event("art", "loading");
                Build(loader);
                Terrain.Append(loader, Forward, Reverse);
                foreach (var entry in Forward) GroundForward.Add(entry.Key,entry.Value);
                Buildings.Append(loader, BuildingForward, Reverse);
                foreach (var entry in BuildingForward) Forward.Add(entry.Key,entry.Value);
                log.LogInfo($"Selected terrain: {Terrain.Frames.Count} entries; houses: {Buildings.Frames.Count}; total {Forward.Count} reversible ground/cliff/house mappings.");
                RuntimeDiagnostics.Event("art", "loaded", "ground="+GroundForward.Count+" buildings="+BuildingForward.Count);
                return Forward.Count > 0;
            }
            catch (Exception ex)
            {
                ReleaseAssets();
                loadFailed = true;
                RuntimeDiagnostics.Event("art", "failed", "reason="+ex.GetType().Name);
                log.LogError($"Theme '{Name}' art could not be loaded; Desert stays. " + ex);
                return false;
            }
        }

        private void Build(spriteLoader loader)
        {
            var started = DateTime.UtcNow;
            var stocks = new List<Sprite>();
            var textures = new List<Texture2D>();
            int noStock = 0, missing = 0, badImage = 0, badSize = 0;
            foreach (Frame frame in frames)
            {
                Sprite stock = loader.GetGMSprite(global::Enums.GM.GM_MACRO_LAND, frame.Id);
                if (stock == null) { noStock++; LogFrame("no stock sprite", frame); continue; }
                string path = Path.Combine(directory, frame.File);
                if (!File.Exists(path)) { missing++; LogFrame("PNG missing", frame); continue; }
                var texture = new Texture2D(2, 2, TextureFormat.RGBA32, false);
                Keep(texture);
                if (!ImageConversion.LoadImage(texture, File.ReadAllBytes(path), false))
                {
                    UnityEngine.Object.Destroy(texture);
                    badImage++; LogFrame("PNG unreadable", frame); continue;
                }
                int stockW = Mathf.RoundToInt(stock.rect.width), stockH = Mathf.RoundToInt(stock.rect.height);
                if (texture.width != stockW || texture.height != stockH)
                {
                    UnityEngine.Object.Destroy(texture);
                    badSize++;
                    LogFrame($"PNG is {texture.width}x{texture.height}, stock is {stockW}x{stockH}", frame);
                    continue;
                }
                if (frame.Width != stockW || frame.Height != stockH)
                    LogFrame($"manifest says {frame.Width}x{frame.Height}, stock is {stockW}x{stockH} (PNG matches stock, used)", frame);
                stocks.Add(stock);
                textures.Add(texture);
            }
            if (textures.Count != frames.Count || textures.Count == 0)
                throw new InvalidDataException($"Incomplete macro package: ready {textures.Count}/{frames.Count}, no stock {noStock}, missing {missing}, unreadable {badImage}, wrong size {badSize}");

            Texture stockTexture = stocks[0].texture;
            var atlas = new Texture2D(8, 8, TextureFormat.RGBA32, false) { name = "LandscapeThemes." + Name };
            Keep(atlas);
            Rect[] uv = atlas.PackTextures(textures.ToArray(), 2, 8192, false);
            bool packed = uv != null && uv.Length == textures.Count;
            if (packed) for (int i=0;i<textures.Count;i++)
                packed &= Mathf.RoundToInt(uv[i].width * atlas.width)==textures[i].width &&
                          Mathf.RoundToInt(uv[i].height * atlas.height)==textures[i].height;
            if (packed)
            {
                Configure(atlas, stockTexture);
                atlas.Apply(false, true);
            }
            else
            {
                UnityEngine.Object.Destroy(atlas);
                log.LogWarning($"Theme '{Name}': frames did not fit one unscaled atlas; using one texture per frame.");
            }

            for (int i = 0; i < textures.Count; i++)
            {
                Sprite stock = stocks[i];
                Texture2D source = textures[i];
                Texture2D texture;
                Rect rect;
                if (packed)
                {
                    texture = atlas;
                    rect = new Rect(Mathf.Round(uv[i].x * atlas.width), Mathf.Round(uv[i].y * atlas.height), source.width, source.height);
                    UnityEngine.Object.Destroy(source);
                }
                else
                {
                    texture = source;
                    Configure(texture, stockTexture);
                    texture.Apply(false, true);
                    Keep(texture);
                    rect = new Rect(0, 0, source.width, source.height);
                }
                // Same pivot, pixels-per-unit and name as the stock frame: tiles stay aligned, and
                // other mods that test the sprite name (tile_land_macros ...) see the same thing.
                Vector2 pivot = new Vector2(stock.pivot.x / stock.rect.width, stock.pivot.y / stock.rect.height);
                Sprite themed = Sprite.Create(texture, rect, pivot, stock.pixelsPerUnit, 0, SpriteMeshType.FullRect);
                themed.name = stock.name;
                Keep(themed);
                Forward[stock] = themed;
                Reverse[themed] = stock;
            }
            firstStock = loader.GetGMSprite(global::Enums.GM.GM_MACRO_LAND, frames[0].Id);
            log.LogInfo($"Theme '{Name}' ({ArtKind} art): {Forward.Count} of {frames.Count} {MacroGroup} frames ready " +
                $"({(packed ? $"one {atlas.width}x{atlas.height} atlas" : "separate textures")}, " +
                $"{(DateTime.UtcNow - started).TotalMilliseconds:0} ms). Skipped: no stock {noStock}, missing {missing}, " +
                $"unreadable {badImage}, wrong size {badSize}.");
        }

        private int framesLogged;

        private void LogFrame(string problem, Frame frame)
        {
            if (framesLogged++ < 20) log.LogWarning($"Theme '{Name}' {MacroGroup} {frame.Id} ({frame.File}): {problem}.");
            else if (framesLogged == 21) log.LogWarning($"Theme '{Name}': more frame problems; see the summary line.");
        }

        private static void Configure(Texture2D texture, Texture stock)
        {
            texture.filterMode = stock != null ? stock.filterMode : FilterMode.Bilinear;
            texture.wrapMode = TextureWrapMode.Clamp;
        }

        private void ReleaseAssets()
        {
            Terrain.Release(); Buildings.Release();
            foreach (var asset in owned) UnityEngine.Object.Destroy(asset);
            owned.Clear(); Forward.Clear(); Reverse.Clear(); GroundForward.Clear(); BuildingForward.Clear();
        }

        private void Keep(UnityEngine.Object asset)
        {
            // Not unloaded by scene changes or Resources.UnloadUnusedAssets.
            asset.hideFlags = HideFlags.HideAndDontSave;
            owned.Add(asset);
        }
    }
}
