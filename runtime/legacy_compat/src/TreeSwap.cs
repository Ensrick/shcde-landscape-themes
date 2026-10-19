using BepInEx.Logging;
using SHCDESE.API;
using MonoMod.RuntimeDetour;
using System;
using System.Collections.Generic;
using System.Reflection;
using UnityEngine;

namespace LandscapeThemes
{
    internal sealed class TreeSwap : IDisposable
    {
        private delegate void PixieDraw(GameMap map, int objectID, int x, int y, int tileX, int tileY, float height, int file, int image, bool hi, int transparency, int delay, int colour);
        private delegate void BodyDraw(SpriteRenderer renderer, int file, int image, int colour, bool alt, int chopFeet, int transparency);
        private delegate void FlyDraw(GameMap map, int id, int x, int y, int tx, int ty, float height, int file, int image, int colour, int transparency, int delay, int kind, int info, int data);
        private delegate void OrgDraw(GameMap map, int id, int x, int y, float height, int file, int image, int colour, int transparency);
        internal struct Entry
        {
            internal GameSprite Body;
            internal int GM, Image, Colour;
            internal bool Shadow => Body is Fly && Body.objectID >= 10000;
        }
        private readonly ManualLogSource log;
        private readonly ThemeState state;
        internal readonly TreeArt Art;
        internal readonly OliveArt Olives;
        private readonly ThemeArt landscape;
        private readonly FieldInfo pixiesField, fliesField, orgsField;
        private Hook pixieHook, bodyHook, flyHook, orgHook;
        private bool faulted=true;
        private readonly PixieDraw originalPixie;
        private readonly BodyDraw originalBody;
        private readonly FlyDraw originalFly;
        private readonly OrgDraw originalOrg;
        private GameMap cachedMap, appliedMap;
        private Dictionary<int, Pixie> cache;
        private Dictionary<int, Fly> flies;
        private Dictionary<int, Org> orgs;
        private bool applied, reportedError;
        private int appliedRevision = -1;
        private global::Enums.Dircs appliedRotation;
        private int pixieDepth;
        private readonly Dictionary<long, FallPlayback> falls = new Dictionary<long, FallPlayback>();
        private readonly TreeRenderClock clock = new TreeRenderClock();
        private GameMap fallMap;
        private double RenderTick()
        {
            var provider = GameTimeManagerAPI.Instance.GetFrameProvider();
            return clock.Read(provider.CurrentGameTick, Time.unscaledTime, provider.IsPaused || GamePlayerManagerAPI.Instance.IsLocalPaused());
        }
        internal int Changed { get; private set; }
        internal TreeSwap(ManualLogSource log, ThemeState state, TreeArt art, OliveArt olives, ThemeArt landscape)
        {
            this.log = log; this.state = state; Art = art; Olives = olives; this.landscape=landscape;
            try
            {
            pixiesField = typeof(GameMap).GetField("pixies", BindingFlags.NonPublic | BindingFlags.Instance)
                ?? throw new MissingFieldException("GameMap.pixies");
            fliesField = typeof(GameMap).GetField("flies", BindingFlags.NonPublic | BindingFlags.Instance)
                ?? throw new MissingFieldException("GameMap.flies");
            orgsField = typeof(GameMap).GetField("orgs", BindingFlags.NonPublic | BindingFlags.Instance)
                ?? throw new MissingFieldException("GameMap.orgs");
            MethodInfo draw = typeof(GameMap).GetMethod("addUpdatePixie", BindingFlags.Public | BindingFlags.Instance,
                null, new[] { typeof(int), typeof(int), typeof(int), typeof(int), typeof(int), typeof(float), typeof(int), typeof(int), typeof(bool), typeof(int), typeof(int), typeof(int) }, null)
                ?? throw new MissingMethodException("GameMap.addUpdatePixie");
            MethodInfo body = typeof(SpriteMapping).GetMethod("SetBodySprite", BindingFlags.Public | BindingFlags.Static,
                null, new[] { typeof(SpriteRenderer), typeof(int), typeof(int), typeof(int), typeof(bool), typeof(int), typeof(int) }, null)
                ?? throw new MissingMethodException("SpriteMapping.SetBodySprite");
            pixieHook = new Hook(draw, (PixieDraw)DrawPixie, new HookConfig { ManualApply=true }); originalPixie = pixieHook.GenerateTrampoline<PixieDraw>();
            bodyHook = new Hook(body, (BodyDraw)DrawBody, new HookConfig { ManualApply=true }); originalBody = bodyHook.GenerateTrampoline<BodyDraw>();
            MethodInfo fly = typeof(GameMap).GetMethod("addUpdateFly", BindingFlags.Public | BindingFlags.Instance)
                ?? throw new MissingMethodException("GameMap.addUpdateFly");
            flyHook = new Hook(fly, (FlyDraw)DrawFly, new HookConfig { ManualApply=true }); originalFly = flyHook.GenerateTrampoline<FlyDraw>();
            MethodInfo org = typeof(GameMap).GetMethod("addUpdateOrg", BindingFlags.Public | BindingFlags.Instance)
                ?? throw new MissingMethodException("GameMap.addUpdateOrg");
            orgHook = new Hook(org, (OrgDraw)DrawOrg, new HookConfig { ManualApply=true }); originalOrg = orgHook.GenerateTrampoline<OrgDraw>();
            pixieHook.Apply(); bodyHook.Apply(); flyHook.Apply(); orgHook.Apply();
            faulted=false;
            }
            catch (Exception startup)
            {
                try { Dispose(); }
                catch (Exception cleanup) { ThemeRuntime.RetainFailedPart(this); throw new ThemeCleanupFailure("Tree startup and rollback failed.",startup,cleanup); }
                throw;
            }
        }
        public void Dispose()
        {
            faulted=true;
            var failures=new List<Exception>();
            Close(ref orgHook,failures); Close(ref flyHook,failures); Close(ref bodyHook,failures); Close(ref pixieHook,failures);
            if (failures.Count!=0) { ThemeRuntime.RetainFailedPart(this); throw new AggregateException("Tree cleanup failed.",failures); }
            ThemeRuntime.ForgetFailedPart(this);
        }
        private static void Close(ref Hook hook,List<Exception> failures)
        { if(hook==null)return; try { hook.Dispose(); hook=null; } catch(Exception ex) { failures.Add(ex); } }
        internal Dictionary<int, Pixie> Pixies(GameMap map)
        {
            if (!ReferenceEquals(cachedMap, map))
            {
                cachedMap = map; cache = map == null ? null : (Dictionary<int, Pixie>)pixiesField.GetValue(map);
                flies = map == null ? null : (Dictionary<int, Fly>)fliesField.GetValue(map);
                orgs = map == null ? null : (Dictionary<int, Org>)orgsField.GetValue(map);
            }
            return cache;
        }
        private static bool HandledGroup(int gm) => TreeArt.IsTreeGroup(gm) || gm == 31 || gm == 9;
        private bool Ready(int gm) => !faulted && (gm == 9 ? landscape.TryLoad() : gm == 31 ? Olives.Loaded : Art.Loaded);
        internal IEnumerable<Entry> NativeTrees(GameMap map)
        {
            Pixies(map);
            if (cache != null) foreach (var p in cache.Values)
                if (p?.sprRenderer != null && HandledGroup(p.type)) yield return new Entry { Body = p, GM = p.type, Image = p.state, Colour = p.colour };
            if (flies != null) foreach (var p in flies.Values)
                if (p?.sprRenderer != null && HandledGroup(p.type)) yield return new Entry { Body = p, GM = p.type, Image = p.state, Colour = p.colour };
            if (orgs != null) foreach (var p in orgs.Values)
                if (p?.sprRenderer != null && HandledGroup(p.type)) yield return new Entry { Body = p, GM = p.type, Image = p.state, Colour = p.colour };
        }
        private void DrawOrg(GameMap map, int id, int x, int y, float height, int file, int image, int colour, int transparency)
        {
            pixieDepth++;
            try { originalOrg(map, id, x, y, height, file, image, colour, transparency); }
            finally { pixieDepth--; }
            if (!HandledGroup(file) || !Ready(file)) return;
            try
            {
                Pixies(map);
                if (orgs != null && orgs.TryGetValue(id, out Org p)) Apply(map, new Entry { Body = p, GM = p.type, Image = p.state, Colour = p.colour });
            }
            catch (Exception ex) { Report(ex); }
        }
        private void DrawFly(GameMap map, int id, int x, int y, int tx, int ty, float height, int file, int image, int colour, int transparency, int delay, int kind, int info, int data)
        {
            pixieDepth++;
            try { originalFly(map, id, x, y, tx, ty, height, file, image, colour, transparency, delay, kind, info, data); }
            finally { pixieDepth--; }
            if (!HandledGroup(file) || !Ready(file)) return;
            try
            {
                Pixies(map);
                if (flies != null && flies.TryGetValue(id, out Fly p)) Apply(map, new Entry { Body = p, GM = p.type, Image = p.state, Colour = p.colour });
            }
            catch (Exception ex) { Report(ex); }
        }
        private void DrawPixie(GameMap map, int id, int x, int y, int tx, int ty, float height, int file, int image, bool hi, int transparency, int delay, int colour)
        {
            pixieDepth++;
            try { originalPixie(map, id, x, y, tx, ty, height, file, image, hi, transparency, delay, colour); }
            finally { pixieDepth--; }
            if (!HandledGroup(file) || !Ready(file)) return;
            try
            {
                var entries = Pixies(map);
                if (entries != null && entries.TryGetValue(id, out Pixie p)) Apply(map, new Entry { Body = p, GM = p.type, Image = p.state, Colour = p.colour });
            }
            catch (Exception ex) { Report(ex); }
        }
        // Covers native editor tree ghosts and other tree draws outside Pixies.
        private void DrawBody(SpriteRenderer renderer, int file, int image, int colour, bool alt, int chopFeet, int transparency)
        {
            originalBody(renderer, file, image, colour, alt, chopFeet, transparency);
            if (faulted || pixieDepth != 0 || !(PlacementPalettes.Current?.ThemedGhost ?? state.Themed) || !HandledGroup(file) || !Ready(file) || renderer == null) return;
            try
            {
                if (file == 9) AssignLandscape(renderer, image);
                else if (file == 31) AssignOlive(renderer, image);
                else Assign(renderer, Art.Get(file, image, 0, 0, GameMap.instance == null ? global::Enums.Dircs.North : GameMap.instance.CurrentRotation()), transparency);
            }
            catch (Exception ex) { Report(ex); }
        }
        private void Apply(GameMap map, Entry entry)
        {
            GameSprite pixie = entry.Body;
            if (pixie?.sprRenderer == null) return;
            var identityTile = map.getMapTile(pixie.mapX, pixie.mapY);
            if (identityTile == null) return;
            bool themed = entry.GM == 9 ? PlacementPalettes.Current.ThemedGround(identityTile.gameMapX,identityTile.gameMapY) : PlacementPalettes.Current.ThemedTree(identityTile.gameMapX,identityTile.gameMapY,entry.GM);
            RuntimeDiagnostics.Count(themed ? "tree_resolve_themed" : "tree_resolve_native");
            if (!themed) return;
            if (entry.GM == 9) { AssignLandscape(pixie.sprRenderer,entry.Image); return; }
            if (entry.GM == 31)
            {
                // Leave original foliage material/palette/alpha in place, including shadow tint.
                AssignOlive(pixie.sprRenderer, entry.Image);
                if (entry.Shadow) pixie.sprRenderer.color = new Color(0, 0, 0, pixie.sprRenderer.color.a);
                return;
            }
            var tile = map.getMapTile(pixie.mapX, pixie.mapY);
            // If the tile isn't constructed yet, leave it native until the next draw.
            if (tile == null) return;
            Sprite sprite = Art.Get(entry.GM, entry.Image, tile.gameMapX, tile.gameMapY, map.CurrentRotation());
            if (entry.GM == 70)
            {
                if (!ReferenceEquals(map, fallMap)) { falls.Clear(); fallMap = map; }
                long key = ((long)tile.gameMapX << 32) | (uint)tile.gameMapY;
                if (FallPlayback.Decode(entry.Image, out _, out _, out _))
                {
                    if (!falls.TryGetValue(key, out FallPlayback playback)) falls[key] = playback = new FallPlayback();
                    sprite = Art.GetFall(playback.Sample(entry.Image, RenderTick()), tile.gameMapX, tile.gameMapY, map.CurrentRotation()) ?? sprite;
                }
                else falls.Remove(key);
            }
            Assign(pixie.sprRenderer, sprite, pixie.transparency);
            if (entry.Shadow) pixie.sprRenderer.color = new Color(0, 0, 0, pixie.sprRenderer.color.a);
        }
        private void Assign(SpriteRenderer renderer, Sprite sprite, int transparency)
        {
            if (sprite == null) return;
            renderer.sprite = sprite; renderer.sharedMaterial = Art.Material;
            renderer.color = new Color(1, 1, 1, Mathf.Clamp01((32 - transparency) / 32f)); Changed++;
            RuntimeDiagnostics.Count("tree_sprite_assigned");
        }
        private void AssignLandscape(SpriteRenderer renderer, int image)
        {
            Sprite native = SpriteMapping.getBodyImage(9,image);
            if (native!=null && landscape.TryLoad() && landscape.GroundForward.TryGetValue(native,out Sprite replacement))
            { renderer.sprite=replacement; Changed++; }
        }
        private void AssignOlive(SpriteRenderer renderer, int image)
        {
            Sprite sprite = Olives.Get(image);
            if (sprite == null) return;
            renderer.sprite = sprite; Changed++;
        }
        internal void Update()
        {
            if (faulted) return;
            try
            {
                GameMap map = GameMap.instance; bool wanted = true;
                var rotation = map == null ? global::Enums.Dircs.North : map.CurrentRotation();
                if (wanted && !Art.TryLoad()) return;
                if (wanted) Olives.TryLoad();
                int revision = state.Revision + (PlacementPalettes.Current?.Revision ?? 0);
                // Native image changes stay authoritative, but render intermediate oak
                // poses every Unity frame instead of holding eight stock images.
                if (map != null)
                    foreach (var entry in NativeTrees(map))
                        if (entry.GM == 70 && FallPlayback.Decode(entry.Image, out _, out _, out _)) Apply(map, entry);
                if (applied == wanted && appliedRevision == revision && ReferenceEquals(appliedMap, map) && appliedRotation == rotation) return;
                int count = 0;
                if (map != null)
                {
                    foreach (var entry in NativeTrees(map))
                    {
                        var identity = map.getMapTile(entry.Body.mapX, entry.Body.mapY);
                        bool themed = identity != null && (entry.GM == 9 ? PlacementPalettes.Current.ThemedGround(identity.gameMapX,identity.gameMapY) : PlacementPalettes.Current.ThemedTree(identity.gameMapX,identity.gameMapY,entry.GM));
                        if (themed) Apply(map, entry);
                        else
                        {
                            var p = entry.Body;
                            // Bypass our editor-ghost branch when restoring a real
                            // native tree while the selected menu is Mediterranean.
                            originalBody(p.sprRenderer, entry.GM, entry.Image, entry.Colour, false, 0, p.transparency);
                            if (entry.Shadow) p.sprRenderer.color = new Color(0, 0, 0, p.sprRenderer.color.a);
                        }
                        count++;
                    }
                }
                applied = wanted; appliedRevision = revision; appliedMap = map; appliedRotation = rotation;
                // Painting changes the shared revision every stroke. Aggregate rather
                // than emitting an unbounded informational line for each refresh.
                RuntimeDiagnostics.Count("tree_cache_refresh");
                RuntimeDiagnostics.Count("tree_cache_entries", count);
            }
            catch (Exception ex) { Report(ex); }
        }
        private void Report(Exception ex) { if (reportedError) return; reportedError = true; log.LogError("Tree rendering failed; native draw retained where possible. " + ex); }
    }
}
