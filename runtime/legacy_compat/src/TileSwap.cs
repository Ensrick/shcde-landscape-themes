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
        private static TileHooks owner;
        internal static void Configure(ThemeArt assets,PlacementPalettes placements)
        { if(owner==null || !owner.Ready)throw new InvalidOperationException("Tile hooks are not ready."); art=assets;palettes=placements; }
        internal static IDisposable Install(ManualLogSource logger)
        {
            if(owner!=null)throw new InvalidOperationException("Tile hooks already active or awaiting cleanup.");
            var pending=new TileHooks(); owner=pending; log=logger;
            try
            {
                var method=typeof(SpriteMapping).GetMethod("setGenericBuildingTileGraphic",BindingFlags.Public|BindingFlags.Static,null,
                    new[]{typeof(GameMapTile),typeof(int),typeof(int),typeof(int)},null) ?? throw new MissingMethodException("setGenericBuildingTileGraphic");
                hook=new Hook(method,(SetTileDelegate)Draw,new HookConfig { ManualApply=true }); original=hook.GenerateTrampoline<SetTileDelegate>();
                chevronHook=new Hook(typeof(SpriteMapping).GetMethod("getChevronImage",BindingFlags.Public|BindingFlags.Static),(ChevronDelegate)DrawChevron,new HookConfig { ManualApply=true });
                originalChevron=chevronHook.GenerateTrampoline<ChevronDelegate>();
                hook.Apply(); chevronHook.Apply(); pending.Ready=true;
                return pending;
            }
            catch(Exception startup)
            {
                try { pending.Dispose(); }
                catch(Exception cleanup) { ThemeRuntime.RetainFailedPart(pending); throw new ThemeCleanupFailure("Tile startup and rollback failed.",startup,cleanup); }
                throw;
            }
        }
        private sealed class TileHooks : IDisposable
        {
            internal bool Ready;
            public void Dispose()
            {
                if(!ReferenceEquals(owner,this))return;
                Ready=false; art=null;palettes=null;
                var failures=new System.Collections.Generic.List<Exception>();
                if(chevronHook!=null)try { chevronHook.Dispose(); chevronHook=null; } catch(Exception ex) { failures.Add(ex); }
                if(hook!=null)try { hook.Dispose(); hook=null; } catch(Exception ex) { failures.Add(ex); }
                if(failures.Count!=0) { ThemeRuntime.RetainFailedPart(this); throw new AggregateException("Tile cleanup failed.",failures); }
                original=null;originalChevron=null;log=null;loggedError=false;owner=null;
                ThemeRuntime.ForgetFailedPart(this);
            }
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
