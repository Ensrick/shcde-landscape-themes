using BepInEx.Logging;
using System;
using UnityEngine;
namespace LandscapeThemes
{
    // Redraw is not a palette switch: every reference resolves its OWN saved identity.
    internal sealed class ThemeApplier
    {
        private readonly ManualLogSource log;
        private readonly ThemeState legacy;
        private readonly ThemeArt art;
        private readonly PlacementPalettes palettes;
        private GameMap lastMap;
        private int lastLegacy=-1,lastEpoch=-1;
        private global::Enums.Dircs lastRotation;
        internal ThemeApplier(ManualLogSource log,ThemeState legacy,ThemeArt art,PlacementPalettes palettes)
        { this.log=log;this.legacy=legacy;this.art=art;this.palettes=palettes; }
        internal void Update()
        {
            try
            {
                var map=GameMap.instance;
                if (map==null || palettes.Loading || !art.TryLoad()) return;
                var rotation=map.CurrentRotation();
                bool full=!ReferenceEquals(map,lastMap) || lastLegacy!=legacy.Revision || lastRotation!=rotation || lastEpoch!=palettes.MapEpoch;
                long[] dirty=palettes.DrainGroundChanges();
                RuntimeDiagnostics.Count("dirty_drained",dirty.Length);
                bool changed=false;
                if (full)
                {
                    for(int x=1;x<GameMap.tilemapSize;x++) for(int y=1;y<GameMap.tilemapSize;y++)
                        changed |= Apply(map.getMapTile(x,y));
                }
                else foreach(long key in dirty)
                {
                    map.mapGameTileToTilemapCoord((int)(key>>32),(int)key,out int x,out int y);
                    var tile=map.getMapTile(x,y);
                    if (tile==null) continue;
                    bool difference=Apply(tile);changed|=difference;
                    if (difference) RuntimeDiagnostics.Count("dirty_changed");
                    if (difference && TilemapManager.instance?.rowTileMaps!=null)
                        TilemapManager.instance.triggerTMTileRefresh(new Vector2Int(x,y),tile.row,tile.column,false);
                }
                if (full && changed && TilemapManager.instance?.rowTileMaps!=null)
                    TilemapManager.instance.triggerTMFullRefresh();
                lastMap=map;lastLegacy=legacy.Revision;lastRotation=rotation;lastEpoch=palettes.MapEpoch;
                if(full) log.LogInfo("LANDSCAPE_REFRESH: resolved saved appearances independently; menu selection does not repaint the map.");
            }
            catch(Exception ex) { log.LogError("Placed landscape refresh failed: "+ex); }
        }
        private static bool Apply(GameMapTile tile)
        {
            if(tile==null) return false;
            Sprite old=tile.tileImage;
            tile.tileImage=TileSwap.Resolve(tile,tile.tileImage);
            tile.constructionOrigImage=TileSwap.Resolve(tile,tile.constructionOrigImage,true);
            Sprite cliff=TileSwap.Resolve(tile,tile.chevronImage,true);
            bool changed=old!=tile.tileImage || cliff!=tile.chevronImage;
            if(cliff!=tile.chevronImage) { tile.chevronImage=cliff;tile.chevronChanged=true; }
            return changed;
        }
    }
}
