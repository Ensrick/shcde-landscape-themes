using BepInEx.Logging;
using CrusaderDE;
using SHCDESE.API;
using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEngine;

namespace LandscapeThemes
{
    // Opt-in disposable-map audit. Never executes in an interactive game.
    internal sealed class TreeHeadlessAudit
    {
        private readonly ManualLogSource log;
        private readonly string output;
        private readonly object engineLock;
        private readonly Dictionary<string, string> identities = new Dictionary<string, string>();
        private readonly Sprite[,] stock = new Sprite[2, 148];
        private readonly global::Enums.Dircs[] rotations = { global::Enums.Dircs.North, global::Enums.Dircs.East, global::Enums.Dircs.South, global::Enums.Dircs.West };
        private int stage, view;
        private float next, deadline;
        private bool done;
        private TreeLifecycleProbe lifecycle;
        private string savedMap;
        private bool themeOnly;
        private ThemePersistenceProbe persistence;
        private float renderWaitStarted;
        private TreeHeadlessAudit(ManualLogSource log, string output)
        {
            this.log = log; this.output = output;
            engineLock = typeof(EngineInterface).GetField("threadLock", BindingFlags.Static | BindingFlags.NonPublic)?.GetValue(null)
                ?? throw new MissingFieldException("EngineInterface.threadLock");
            deadline = Time.realtimeSinceStartup + 360;
        }
        internal static TreeHeadlessAudit FromCommandLine(ManualLogSource log)
        {
            if (!Application.isBatchMode) return null;
            string[] args = Environment.GetCommandLineArgs();
            for (int i = 0; i + 1 < args.Length; i++)
                if (args[i] == "-landscape-trees-audit" || args[i] == "-landscape-theme-audit")
                    return new TreeHeadlessAudit(log, args[i + 1]) { themeOnly = args[i] == "-landscape-theme-audit" };
            return null;
        }
        private static void Check(bool okay, string message) { if (!okay) throw new InvalidOperationException(message); }
        internal void Update(ThemeState state, TreeSwap trees, ThemeArt ground)
        {
            if (done || Time.realtimeSinceStartup < next) return;
            try
            {
                Check(Time.realtimeSinceStartup < deadline, "Timed out at stage " + stage + ", view " + view);
                Check(trees != null, "Tree hooks did not initialize");
                var vm = MainViewModel.Instance;
                var map = GameMap.instance;
                switch (stage)
                {
                    case 0:
                        if (vm == null || !MainViewModel.viewModelLoaded || vm.HUDmain == null || Director.instance == null ||
                            EditorDirector.instance == null || spriteLoader.instance == null || !spriteLoader.instance.spritesLoaded) return;
                        Check(!Director.instance.SimRunning, "A map already exists; refusing to replace it");
                        for (int g = 0; g < 2; g++) for (int f = 0; f < 148; f++) stock[g, f] = SpriteMapping.getBodyImage(g + 29, f + 1);
                        Director.instance.SetWaitCursor();
                        vm.InitNewScene(global::Enums.SceneIDS.MapEditor);
                        EditorDirector.instance.createNewMap(160, global::Enums.GameModes.BUILD, false, false);
                        stage = 1; Delay(2); break;
                    case 1:
                        if (!vm.IsMapEditorMode || !Director.instance.SimRunning || map == null) return;
                        state.Set(true, "disposable headless tree audit"); trees.Update();
                        Check(trees.Art.Loaded && trees.Art.FrameCount == 3552, "All tree assets must load");
                        lock (engineLock)
                        {
                            for (int row = 0; row < 6; row++) for (int col = 0; col < 8; col++)
                            {
                                int x = 383 + col * 4, y = 390 + row * 4;
                                Check(GameTileManagerAPI.Instance.IsTileInsideMapBounds(x, y), "Fixture outside map");
                                GameVegetationManagerAPI.Instance.Create((ushort)x, (ushort)y,
                                    col % 2 == 0 ? SHCDESE.Interop.eMappers.MAPPER_PINE : SHCDESE.Interop.eMappers.MAPPER_BIRCH);
                                int id = TreeLifecycleProbe.ApiIdAt(x, y);
                                Check(id > 0, "Editor did not place test tree at " + x + "," + y);
                                GameVegetationManagerAPI.Instance.SetGrowthStage(id, (uint)(row % 4));
                            }
                        }
                        log.LogInfo("TREE_AUDIT: 48 native trees created across all growth stages.");
                        // Force a new native graphic packet after scripted editor placements.
                        map.setMapRotation(rotations[0], 400, 400, true);
                        stage = 2; Delay(4); break;
                    case 2:
                        if (map.CurrentRotation() != rotations[view]) return;
                        if (!RenderReady(map, trees)) return;
                        ValidateVisible(map, trees, true);
                        ValidateGround(map, ground, true);
                        ValidateFrameRouting(map, trees);
                        if (++view < rotations.Length)
                        {
                            map.setMapRotation(rotations[view], 400, 400); Delay(2);
                        }
                        else
                        {
                            state.Set(false, "audit Desert restoration"); trees.Update(); stage = 3; Delay(1);
                        }
                        break;
                    case 3:
                        ValidateVisible(map, trees, false);
                        ValidateGround(map, ground, false);
                        state.Set(true, "audit Byzantine restoration"); trees.Update(); stage = 4; Delay(1); break;
                    case 4:
                        ValidateVisible(map, trees, true);
                        for (int g = 0; g < 2; g++) for (int f = 0; f < 148; f++)
                            Check(stock[g, f] == SpriteMapping.getBodyImage(g + 29, f + 1), "Global native tree sprite changed");
                        savedMap = Path.Combine(Path.GetDirectoryName(output), "Byzantine-Forest-QA.map");
                        Check(!File.Exists(savedMap), "Refusing to overwrite an existing map");
                        EditorDirector.instance.SaveSaveGameOrMap(savedMap, "Byzantine Forest QA", mapSave: true);
                        Check(File.Exists(savedMap) && new FileInfo(savedMap).Length > 0, "Native map save failed");
                        state.Set(false, "audit clears memory before loading saved map");
                        EditorDirector.instance.stopGameSim();
                        Check(EditorDirector.instance.loadMapIntoEditor(savedMap, "Byzantine Forest QA"), "Native map reload failed");
                        stage = 5; Delay(4);
                        break;
                    case 5:
                        Check(state.Themed, "Theme metadata did not reload from map");
                        if (!RenderReady(map, trees)) return;
                        trees.Update(); ValidateVisible(map, trees, true);
                        log.LogInfo("TREE_AUDIT: native map save/reload restored theme and stable tree shapes.");
                        map.setMapRotation(rotations[0], 400, 400); stage = 6; Delay(3);
                        break;
                    case 6:
                        if (themeOnly)
                        {
                            persistence = new ThemePersistenceProbe(log, savedMap);
                            stage = 9; break;
                        }
                        lifecycle = new TreeLifecycleProbe(log, engineLock, map, trees);
                        stage = 7; Delay(1); break;
                    case 7:
                        if (!lifecycle.Update(map, trees)) return;
                        EditorDirector.instance.stopGameSim();
                        EditorDirector.instance.createNewMap(160, global::Enums.GameModes.BUILD, false, false);
                        stage = 8; Delay(3); break;
                    case 8:
                        Check(!state.Themed, "Byzantine theme leaked into a fresh map");
                        Finish("PASS: six shapes; 3552 sprites; all map views; stable variants; full frame routing; transparency; theme reversal; stock sprites unchanged; native map save/reload; fresh-map isolation; six native falls and resource depletion; native juvenile growth transitions.\nRemaining visual QA: real worker approach/overlap and the author's wind/scale review. Worker pathfinding was not exercised by native resource calls.\nSaved review map: " + savedMap);
                        break;
                    case 9:
                        if (persistence.Update(state, ground))
                            Finish("PASS: six tree shapes; all views and lifecycle sprite routes; reversible rendering; Byzantine map save/reload; fresh-map default; legacy map without metadata; explicit Desert map; native map-to-play and save-file entry points respect each file's theme. This test does not run full skirmish battles or native tree harvesting/growth.");
                        break;
                }
            }
            catch (Exception ex) { log.LogError("TREE_AUDIT: " + ex); Finish("FAIL: " + ex); }
        }
        private bool RenderReady(GameMap map, TreeSwap trees)
        {
            int count = 0;
            foreach (var entry in trees.NativeTrees(map)) if (!entry.Shadow) count++;
            if (count >= 12) { renderWaitStarted = 0; return true; }
            if (renderWaitStarted == 0)
            {
                renderWaitStarted = Time.realtimeSinceStartup;
                log.LogInfo("TREE_AUDIT: waiting for native tree graphic packets, view=" + view);
            }
            Check(Time.realtimeSinceStartup - renderWaitStarted < 30,
                "Native renderer did not produce tree packets within 30 seconds: " + count);
            Director.instance.forceEarlyEngine();
            Delay(.5f);
            return false;
        }
        internal static void ValidateGround(GameMap map, ThemeArt ground, bool themed)
        {
            int stockCount = 0, customCount = 0;
            for (int x = 1; x < GameMap.tilemapSize; x++) for (int y = 1; y < GameMap.tilemapSize; y++)
            {
                var tile = map.getMapTile(x, y);
                if (tile?.tileImage == null) continue;
                if (ground.Forward.ContainsKey(tile.tileImage)) stockCount++;
                if (ground.Reverse.ContainsKey(tile.tileImage)) customCount++;
            }
            Check(themed ? customCount > 100 && stockCount == 0 : stockCount > 100 && customCount == 0,
                $"Ground theme mismatch: themed={themed}, native={stockCount}, custom={customCount}");
        }
        private void Delay(float seconds) { next = Time.realtimeSinceStartup + seconds; }
        private void ValidateVisible(GameMap map, TreeSwap trees, bool themed)
        {
            var shapes = new HashSet<string>(); var routes = new HashSet<string>(); int count = 0;
            foreach (var entry in trees.NativeTrees(map))
            {
                var p = entry.Body;
                routes.Add(p.GetType().Name);
                var tile = map.getMapTile(p.mapX, p.mapY);
                Check(tile != null, "Tree has no logical map tile");
                Sprite expected = themed ? trees.Art.Get(entry.GM, entry.Image, tile.gameMapX, tile.gameMapY, map.CurrentRotation()) : SpriteMapping.getBodyImage(entry.GM, entry.Image);
                Check(expected != null && p.sprRenderer.sprite == expected, "Wrong visible tree: " + p.sprRenderer.sprite?.name);
                Check(Mathf.Abs(p.sprRenderer.color.a - (32 - p.transparency) / 32f) < 0.001f, "Tree alpha changed");
                if (themed)
                {
                    Check(p.sprRenderer.sharedMaterial == trees.Art.Material, "Tree material differs");
                    string name = expected.name.Split('.')[1], key = entry.GM + ":" + tile.gameMapX + ":" + tile.gameMapY;
                    shapes.Add(name);
                    if (identities.TryGetValue(key, out string prior)) Check(prior == name, "Tree shape changed on rotation/theme toggle");
                    else identities.Add(key, name);
                }
                count++;
            }
            if (count < 12)
                foreach (var field in typeof(GameMap).GetFields(BindingFlags.NonPublic | BindingFlags.Instance))
                    if (field.GetValue(map) is System.Collections.IDictionary dictionary)
                    {
                        var types = new HashSet<string>();
                        foreach (var item in dictionary.Values) types.Add(Convert.ToString(item.GetType().GetField("type")?.GetValue(item)));
                        log.LogInfo("TREE_AUDIT: cache " + field.Name + "=" + dictionary.Count + ", types=" + string.Join(",", types));
                    }
            Check(count >= 12, "Too few visible native trees: " + count);
            if (themed) Check(shapes.Count == 6, "Not all six shapes visible: " + string.Join(",", shapes));
            log.LogInfo($"TREE_AUDIT: {count} visible trees checked, themed={themed}, view={map.CurrentRotation()}, routes={string.Join(",", routes)}.");
        }
        private void ValidateFrameRouting(GameMap map, TreeSwap trees)
        {
            var fixtures = new List<TreeSwap.Entry>(); var groups = new HashSet<int>();
            foreach (var entry in trees.NativeTrees(map))
                if (!entry.Shadow && groups.Add(entry.GM)) fixtures.Add(entry);
            Check(fixtures.Count == 2, "Both native tree groups required");
            foreach (var entry in fixtures)
            {
                var p = entry.Body;
                int frame = entry.Image, alpha = p.transparency;
                var position = p.gameObject.transform.position; int sorting = p.sprRenderer.sortingOrder;
                var tile = map.getMapTile(p.mapX, p.mapY);
                for (int image = 1; image <= 148; image++)
                {
                    Redraw(map, entry, image, 16);
                    Check(p.sprRenderer.sprite == trees.Art.Get(entry.GM, image, tile.gameMapX, tile.gameMapY, map.CurrentRotation()), "Native lifecycle routing failed: " + image);
                    Check(Mathf.Abs(p.sprRenderer.color.a - .5f) < .001f, "Native transparency failed");
                    SpriteMapping.SetBodySprite(p.sprRenderer, entry.GM, image, entry.Colour, false, 0, 16);
                    Check(p.sprRenderer.sprite == trees.Art.Get(entry.GM, image, 0, 0, map.CurrentRotation()), "Editor ghost lifecycle failed: " + image);
                }
                // Restores the fixture's renderer; the native simulation is never modified by the frame probe.
                Redraw(map, entry, frame, alpha);
                p.gameObject.transform.position = position; p.sprRenderer.sortingOrder = sorting;
            }
        }
        private static void Redraw(GameMap map, TreeSwap.Entry entry, int image, int alpha)
        {
            var p = entry.Body;
            if (p is Fly fly) map.addUpdateFly(p.objectID, p.mapX, p.mapY, p.tileX, p.tileY, 0, entry.GM, image, entry.Colour, alpha, p.layerDelay, fly.gameObjectType, fly.infoType, fly.infoData);
            else if (p is Org) map.addUpdateOrg(p.objectID, p.mapX, p.mapY, 0, entry.GM, image, entry.Colour, alpha);
            else map.addUpdatePixie(p.objectID, p.mapX, p.mapY, p.tileX, p.tileY, 0, entry.GM, image, false, alpha, p.layerDelay, entry.Colour);
        }
        private void Finish(string result)
        {
            done = true;
            File.WriteAllText(output, result + Environment.NewLine);
            log.LogInfo("TREE_AUDIT: " + result);
            Application.Quit(result.StartsWith("PASS", StringComparison.Ordinal) ? 0 : 1);
        }
    }
}
