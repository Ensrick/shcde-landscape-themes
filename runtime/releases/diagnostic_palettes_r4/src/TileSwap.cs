using BepInEx.Logging;
using MonoMod.RuntimeDetour;
using System;
using System.Reflection;
using UnityEngine;
namespace LandscapeThemes
{
    internal static class TileSwap
    {
        private delegate void SetTileDelegate(GameMapTile tile,int file,int image,int light);
        private delegate Sprite ChevronDelegate(GameMapTile tile,int file,int image);
        private static ManualLogSource log;
        private static Hook hook, chevronHook;
        private static SetTileDelegate original;
        private static ChevronDelegate originalChevron;
        private static ThemeArt art;
        private static PlacementPalettes palettes;
        private static bool loggedError;
        internal static int Swapped { get; private set; }
        internal static void Configure(ThemeArt assets,PlacementPalettes placements) { art=assets;palettes=placements; }
        internal static void Install(ManualLogSource logger)
        {
            log=logger;
            var method=typeof(SpriteMapping).GetMethod("setGenericBuildingTileGraphic",BindingFlags.Public|BindingFlags.Static,null,
                new[]{typeof(GameMapTile),typeof(int),typeof(int),typeof(int)},null) ?? throw new MissingMethodException("setGenericBuildingTileGraphic");
            hook=new Hook(method,(SetTileDelegate)Draw);original=hook.GenerateTrampoline<SetTileDelegate>();
            chevronHook=new Hook(typeof(SpriteMapping).GetMethod("getChevronImage",BindingFlags.Public|BindingFlags.Static),(ChevronDelegate)DrawChevron);
            originalChevron=chevronHook.GenerateTrampoline<ChevronDelegate>();
        }
        // Resolve each cached reference independently. Restoring ground beneath a
        // demolished building must use G, not the building's skin or the menu.
        internal static Sprite Resolve(GameMapTile tile,Sprite sprite,bool groundOnly=false)
        {
            RuntimeDiagnostics.Count("resolve_enter");
            if (tile==null || sprite==null || art==null || palettes==null) return sprite;
            if (!art.TryLoad()) { RuntimeDiagnostics.Count("resolve_art_unavailable"); return sprite; }
            if (art.Reverse.TryGetValue(sprite,out Sprite native)) sprite=native;
            if (tile.gameMapX<0 || tile.gameMapY<0 || tile.gameMapX>=800 || tile.gameMapY>=800) return sprite;
            bool building=!groundOnly && art.BuildingForward.ContainsKey(sprite);
            bool themed=building ? palettes.ThemedBuilding(tile.gameMapX,tile.gameMapY) : palettes.ThemedGround(tile.gameMapX,tile.gameMapY);
            var table=building ? art.BuildingForward : art.GroundForward;
            if (themed && table.TryGetValue(sprite,out Sprite replacement))
            { RuntimeDiagnostics.Count(building ? "resolve_building_themed" : "resolve_ground_themed"); return replacement; }
            RuntimeDiagnostics.Count(themed ? "resolve_no_mapping" : "resolve_native"); return sprite;
        }
        private static void Draw(GameMapTile tile,int file,int image,int light)
        {
            original(tile,file,image,light);
            if (tile==null) return;
            try { Sprite before=tile.tileImage;tile.tileImage=Resolve(tile,before);if (before!=tile.tileImage) Swapped++; }
            catch(Exception ex) { Report(ex); }
        }
        private static Sprite DrawChevron(GameMapTile tile,int file,int image)
        { Sprite native=originalChevron(tile,file,image);try { return Resolve(tile,native,true); } catch(Exception ex) { Report(ex);return native; } }
        private static void Report(Exception ex) { if (loggedError) return;loggedError=true;log.LogError("Placed landscape sprite resolution failed; native image retained. "+ex); }
    }
}
