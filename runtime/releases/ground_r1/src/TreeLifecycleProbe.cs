using BepInEx.Logging;
using SHCDESE.API;
using SHCDESE.Interop;
using SHCDESE.Interop.Enums;
using System;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;

namespace LandscapeThemes
{
    // Only constructed by the explicit batch-mode audit. Calls the same native
    // tree routines used for axe damage and log collection, on its disposable map.
    internal sealed class TreeLifecycleProbe
    {
        private sealed class Sample
        {
            internal int Id, Global, X, Y, GM, Taken;
            internal string Shape;
            internal readonly HashSet<int> Seen = new HashSet<int>();
        }
        private readonly ManualLogSource log;
        private readonly object engineLock, manager;
        private readonly MethodInfo damage, subtract, tick, grow;
        private readonly List<Sample> samples = new List<Sample>();
        private int phase, passes;
        private float next;
        private static GameVegetation Snapshot(int id) => GameVegetationManagerAPI.Instance.GetVegetationAsSpan()[id - 1];
        private static void Check(bool okay, string message) { if (!okay) throw new InvalidOperationException(message); }
        internal TreeLifecycleProbe(ManualLogSource log, object engineLock, GameMap map, TreeSwap trees)
        {
            this.log = log; this.engineLock = engineLock;
            var api = GameVegetationManagerAPI.Instance;
            manager = typeof(GameVegetationManagerAPI).GetMethod("GetVegetationManager").Invoke(api, null);
            Type detours = typeof(GameVegetationManagerAPI).Assembly.GetType("SHCDESE.Detours.BulkVegetationDetours", true);
            damage = Method(detours, "tree_take_damage"); subtract = Method(detours, "subtract_resource");
            tick = Method(detours, "tick_handler"); grow = Method(detours, "growth_handler");
            var shapes = new HashSet<string>();
            lock (engineLock)
            {
                foreach (var entry in trees.NativeTrees(map))
                {
                    if (entry.Shadow) continue;
                    string shape = entry.Body.sprRenderer.sprite.name.Split('.')[1];
                    if (!shapes.Add(shape)) continue;
                    var tile = map.getMapTile(entry.Body.mapX, entry.Body.mapY);
                    int id = ApiIdAt(tile.gameMapX, tile.gameMapY);
                    var snapshot = Snapshot(id);
                    samples.Add(new Sample { Id = id, Global = (int)snapshot.r_GlobalId, X = tile.gameMapX, Y = tile.gameMapY, Shape = shape, GM = entry.GM });
                    api.SetGrowthStage(id, 3); api.SetGrowthProgress(id, 0);
                }
            }
            Check(samples.Count == 6, "Lifecycle test needs six distinct shapes");
            log.LogInfo("TREE_LIFECYCLE: six native fixtures prepared; no gameplay balance/growth table edits.");
        }
        // Native routines index manager+24+slot*156. The public API wraps slots
        // with a one-based ID. Verify position instead of assuming the grid uses
        // the same convention; invoking an axe routine on a neighbour is invalid.
        internal static int ApiIdAt(int x, int y)
        {
            int grid = GameTileManagerAPI.Instance.GetTileVegetationId(GameTileManagerAPI.Instance.GetTileId(x, y));
            var entries = GameVegetationManagerAPI.Instance.GetVegetationAsSpan();
            foreach (int slot in new[] { grid, grid - 1 })
                if (slot >= 0 && slot < entries.Length && entries[slot].r_TilePositionX == x && entries[slot].r_TilePositionY == y)
                    return slot + 1;
            throw new InvalidOperationException("Native tree grid/array identity mismatch at " + x + "," + y);
        }
        private static MethodInfo Method(Type type, string name) => type.GetMethod("c_game_vegetation_" + name + "_hook_impl", BindingFlags.Public | BindingFlags.Static)
            ?? throw new MissingMethodException(type.FullName, name);
        internal bool Update(GameMap map, TreeSwap trees)
        {
            if (Time.realtimeSinceStartup < next) return false;
            next = Time.realtimeSinceStartup + .1f;
            lock (engineLock)
            {
                Observe(map, trees);
                switch (phase)
                {
                    case 0:
                        foreach (var s in samples)
                        {
                            var before = Snapshot(s.Id);
                            damage.Invoke(null, new[] { manager, (object)(s.Id - 1), (object)(before.r_Health + 1), (object)s.Global });
                            var after = Snapshot(s.Id);
                            Check(after.r_IsFelled != 0, "Native axe damage did not fell " + s.Shape);
                            log.LogInfo($"TREE_LIFECYCLE: {s.Shape} fell; native health {before.r_Health}->{after.r_Health}, resource {after.r_ResourceState}, phase {after.r_IsFelled}.");
                        }
                        phase = 1; passes = 0; break;
                    case 1:
                        tick.Invoke(null, new[] { manager });
                        bool falling = false;
                        foreach (var s in samples) if (Snapshot(s.Id).r_IsFelled == 1) falling = true;
                        Check(++passes < 240, "Native fall did not finish");
                        if (!falling) { phase = 2; passes = 0; next += .5f; }
                        break;
                    case 2:
                        bool woodLeft = false;
                        foreach (var s in samples)
                        {
                            var before = Snapshot(s.Id);
                            if (before.r_ResourceState <= 0) continue;
                            subtract.Invoke(null, new[] { manager, (object)(s.Id - 1), (object)s.Global });
                            var after = Snapshot(s.Id);
                            Check(after.r_ResourceState < before.r_ResourceState || after.r_AliveState != before.r_AliveState,
                                "Native collection did not deplete " + s.Shape + " resource " + before.r_ResourceState);
                            s.Taken++; woodLeft |= after.r_ResourceState > 0;
                        }
                        tick.Invoke(null, new[] { manager });
                        Check(++passes < 200, "Collection never depleted");
                        if (!woodLeft) { phase = 3; next += .5f; }
                        break;
                    case 3:
                        foreach (var s in samples)
                        {
                            Check(s.Taken > 0, "No native wood collected from " + s.Shape);
                            bool sawFall = false, sawHarvest = false;
                            foreach (int image in s.Seen) { sawFall |= image >= 101 && image <= 108; sawHarvest |= image >= 109 && image <= 117; }
                            Check(sawFall && sawHarvest, "Native draw did not show fall and harvest for " + s.Shape + ": " + string.Join(",", s.Seen));
                            log.LogInfo($"TREE_LIFECYCLE: {s.Shape}; native collections={s.Taken}; observed frames={string.Join(",", s.Seen)}.");
                        }
                        CheckGrowth();
                        log.LogInfo("TREE_LIFECYCLE: PASS native axe damage, falling, resource collection to depletion, and native juvenile growth transitions. Worker pathfinding is not simulated by this probe.");
                        return true;
                }
            }
            Director.instance.forceEarlyEngine();
            return false;
        }
        private void Observe(GameMap map, TreeSwap trees)
        {
            foreach (var entry in trees.NativeTrees(map))
            {
                var tile = map.getMapTile(entry.Body.mapX, entry.Body.mapY);
                foreach (var s in samples)
                    if (s.X == tile.gameMapX && s.Y == tile.gameMapY && entry.GM == s.GM)
                    {
                        Check(entry.Body.sprRenderer.sprite == trees.Art.Get(entry.GM, entry.Image, s.X, s.Y, map.CurrentRotation()), "Native lifecycle fell back to stock art");
                        s.Seen.Add(entry.Image);
                    }
            }
        }
        private void CheckGrowth()
        {
            var api = GameVegetationManagerAPI.Instance;
            for (int i = 0; i < 2; i++)
            {
                int x = 395 + i * 8, y = 415;
                api.Create((ushort)x, (ushort)y, i == 0 ? eMappers.MAPPER_PINE : eMappers.MAPPER_BIRCH);
                int id = ApiIdAt(x, y); Check(id > 0, "Growth fixture failed");
                api.SetGrowthStage(id, 0); var type = api.GetType(id);
                for (uint stage = 0; stage < 3; stage++)
                {
                    uint duration = api.GetTreeGrowthStageDuration(type, (TreeGrowthStage)stage);
                    api.SetGrowthProgress(id, duration + 1);
                    int bucket = (int)(Snapshot(id).N000048BA & 63);
                    for (int n = 0; n < 8 && api.GetGrowthStage(id) == stage; n++) grow.Invoke(null, new[] { manager, (object)(id - 1), (object)bucket });
                    Check(api.GetGrowthStage(id) == stage + 1, "Native growth transition failed: " + type + " stage " + stage + " duration " + duration);
                }
                log.LogInfo("TREE_LIFECYCLE: " + type + " native growth 0->1->2->3, unchanged global durations.");
            }
        }
    }
}
