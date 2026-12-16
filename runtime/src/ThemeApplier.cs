using BepInEx.Logging;
using System;
using System.Collections.Generic;
using UnityEngine;

namespace LandscapeThemes
{
    /// <summary>
    /// Brings the drawn map in line with ThemeState, once per change: points the tile hook at the
    /// theme table (or back to stock), repaints every cached tile sprite, then asks the game to
    /// redraw all tile rows. Unity thread.
    /// </summary>
    internal sealed class ThemeApplier
    {
        private readonly ManualLogSource log;
        private readonly ThemeState state;
        private readonly ThemeArt art;
        private bool applied; // true = the theme is what the tiles show
        private bool reportedNoArt;
        private int lastSwapReport;
        private int appliedRevision = -1;

        internal ThemeApplier(ManualLogSource log, ThemeState state, ThemeArt art)
        {
            this.log = log ?? throw new ArgumentNullException(nameof(log));
            this.state = state ?? throw new ArgumentNullException(nameof(state));
            this.art = art ?? throw new ArgumentNullException(nameof(art));
        }

        internal void Update()
        {
            try
            {
                bool wanted = state.Themed;
                int revision = state.Revision;
                if (wanted == applied && revision == appliedRevision)
                {
                    ReportSwaps();
                    return;
                }
                if (wanted)
                {
                    if (!art.TryLoad())
                    {
                        if (!art.Available && !reportedNoArt)
                        {
                            reportedNoArt = true;
                            log.LogError($"Theme '{art.Name}' has no usable art; this map is drawn as Desert although it is saved as '{art.Name}'.");
                        }
                        return; // sprites not loaded yet, or no art: try again next frame / stay Desert
                    }
                    TileSwap.SetActive(art.Forward);
                    int repainted = Repaint(art.Forward, out int tiles);
                    applied = true;
                    appliedRevision = revision;
                    lastSwapReport = 0;
                    log.LogInfo($"Theme '{art.Name}' ON: {art.Forward.Count} frame swaps active; {repainted} of {tiles} drawn tiles repainted now, full tile refresh {Refresh()}.");
                }
                else
                {
                    TileSwap.SetActive(null);
                    int repainted = Repaint(art.Reverse, out int tiles);
                    applied = false;
                    appliedRevision = revision;
                    log.LogInfo($"Theme OFF (stock Desert): {repainted} of {tiles} drawn tiles restored, full tile refresh {Refresh()}.");
                }
            }
            catch (Exception ex)
            {
                log.LogError("Theme switch failed this frame; will retry on the next change. " + ex);
                applied = state.Themed; // do not retry every frame
            }
        }

        /// <summary>Remaps every cached tile sprite through the table. Returns tiles changed.</summary>
        private static int Repaint(Dictionary<Sprite, Sprite> table, out int tiles)
        {
            tiles = 0;
            GameMap map = GameMap.instance;
            if (map == null || table.Count == 0) return 0;
            int size = GameMap.tilemapSize, changed = 0;
            for (int x = 1; x < size; x++)
            {
                for (int y = 1; y < size; y++)
                {
                    GameMapTile tile = map.getMapTile(x, y);
                    if (tile == null) continue;
                    tiles++;
                    if (tile.tileImage != null && table.TryGetValue(tile.tileImage, out Sprite next))
                    {
                        tile.tileImage = next;
                        changed++;
                    }
                    // The game restores this sprite when a building under construction is removed.
                    if (tile.constructionOrigImage != null && table.TryGetValue(tile.constructionOrigImage, out Sprite orig))
                        tile.constructionOrigImage = orig;
                    if (tile.chevronImage != null && table.TryGetValue(tile.chevronImage, out Sprite cliff))
                    {
                        tile.chevronImage = cliff;
                        tile.chevronChanged = true;
                    }
                }
            }
            return changed;
        }

        private string Refresh()
        {
            TilemapManager tilemaps = TilemapManager.instance;
            if (GameMap.instance == null || tilemaps == null || tilemaps.rowTileMaps == null) return "skipped (no map drawn)";
            try
            {
                tilemaps.triggerTMFullRefresh();
                return "done";
            }
            catch (Exception ex)
            {
                return "failed: " + ex.Message;
            }
        }

        private void ReportSwaps()
        {
            // The hook counts tiles the game redraws while the theme is on (brush edits, scrolling
            // is cached). Report growth now and then so the log shows the hook is live.
            if (!applied || TileSwap.Swapped == 0) return;
            if (lastSwapReport != 0 && TileSwap.Swapped < lastSwapReport + 5000) return;
            lastSwapReport = TileSwap.Swapped;
            log.LogInfo($"Theme '{art.Name}': {TileSwap.Swapped} redrawn tiles swapped by the hook so far.");
        }
    }
}
