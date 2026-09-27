using BepInEx.Logging;
using MonoMod.RuntimeDetour;
using System;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;

namespace LandscapeThemes
{
    /// <summary>
    /// Postfix on SpriteMapping.setGenericBuildingTileGraphic, the call that caches each ground
    /// tile's sprite in GameMapTile.tileImage. While a theme is active, a stock macro-land sprite
    /// is swapped for its theme sprite. Map data and native logic are untouched. Unity thread.
    /// </summary>
    internal static class TileSwap
    {
        private delegate void SetTileDelegate(GameMapTile tile, int file, int image, int light);
        private static ManualLogSource log;
        private static Hook hook;
        private static SetTileDelegate original;
        private static Dictionary<Sprite, Sprite> active;
        private static bool loggedError;

        /// <summary>Tiles swapped by the hook since the theme was last switched on.</summary>
        internal static int Swapped { get; set; }

        internal static void Install(ManualLogSource logger)
        {
            log = logger;
            MethodInfo method = typeof(SpriteMapping).GetMethod("setGenericBuildingTileGraphic",
                BindingFlags.Public | BindingFlags.Static, null,
                new[] { typeof(GameMapTile), typeof(int), typeof(int), typeof(int) }, null)
                ?? throw new MissingMethodException(nameof(SpriteMapping), "setGenericBuildingTileGraphic");
            hook = new Hook(method, (SetTileDelegate)Draw);
            original = hook.GenerateTrampoline<SetTileDelegate>();
        }

        /// <summary>The stock-to-theme table newly drawn tiles use, or null for stock Desert.</summary>
        internal static void SetActive(Dictionary<Sprite, Sprite> table)
        {
            active = table;
            Swapped = 0;
        }

        private static void Draw(GameMapTile tile, int file, int image, int light)
        {
            original(tile, file, image, light);
            Dictionary<Sprite, Sprite> table = active;
            // 55 = GM_MACRO_LAND; 15 shares its switch case in the game.
            if (table == null || tile == null || (file != 55 && file != 15)) return;
            try
            {
                Sprite stock = tile.tileImage;
                if (stock != null && table.TryGetValue(stock, out Sprite themed))
                {
                    tile.tileImage = themed;
                    Swapped++;
                }
            }
            catch (Exception ex)
            {
                if (loggedError) return;
                loggedError = true;
                log.LogError("Theme tile swap failed; the stock tile was kept. " + ex);
            }
        }
    }
}
