using BepInEx.Logging;
using MonoMod.RuntimeDetour;
using R3;
using RedBird.Core.Memory;
using SHCDESE.API;
using SHCDESE.Interop;
using SHCDESE.Interop.Enums;
using SHCDESE.EventAPI;
using SHCDESE.EventAPI.Units;
using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Threading;
using UnityEngine;

namespace LandscapeAnimals
{
    internal sealed class AnimalRuntime : IDisposable
    {
        internal const string SaveKey = "LandscapeAnimals.Palettes";
        private delegate long PlaceAnimal(NativePointer<GameTribeManager> manager, eMappers mapper, int x, int y, ushort height);
        private delegate void BodyDraw(SpriteRenderer renderer, int gm, int image, int colour, bool alt, int chop, int transparency);
        private delegate EngineInterface.LoadMapReturnData EditorLoad(string path, bool editor);
        private delegate EngineInterface.LoadMapReturnData SaveLoad(string path);
        private delegate EngineInterface.LoadMapReturnData PlayLoad(int campaign, string path, bool dummy, bool multiplayer, int trailType, int trailId, bool classicBedouins);
        private delegate EngineInterface.LoadMapReturnData NewEditor(int size, int type, bool siege, bool multiplayer);
        private readonly List<IDisposable> subscriptions = new List<IDisposable>();
        private readonly List<Hook> hooks = new List<Hook>();
        private readonly Dictionary<int, int> rendererUnits = new Dictionary<int, int>();
        private readonly Dictionary<int, uint> deleting = new Dictionary<int, uint>();
        private readonly HashSet<string> observed = new HashSet<string>(StringComparer.Ordinal);
        private readonly object gate;
        private readonly AnimalHealthPolicy health;
        private readonly ManualLogSource log;
        private readonly LandscapeBridge bridge;
        private readonly AnimalArt art;
        private readonly AnimalRecords records;
        private readonly bool trace;
        private bool registered, disposed, artFault;
        private int loading, diagnosticRows, placementLogs, drawLogs;
        private PlaceAnimal originalPlace;
        private BodyDraw originalBody;
        private EditorLoad editorLoad;
        private SaveLoad saveLoad;
        private PlayLoad playLoad;
        private NewEditor newEditor;
        private float nextScan;
        // FWP-U-36a: balance writes only in a confirmed singleplayer world; owned table writes restored.
        private readonly AnimalSessionGate session = new AnimalSessionGate(HyenaDefaults.Values);
        private readonly HyenaTables tables = new HyenaTables();
        private int gateLogs;

        private sealed class HyenaTables : IHyenaTables
        {
            public int GetMelee(int target) => GameUnitManagerAPI.Instance.GetMeleeDamageFromTo(eChimps.CHIMP_TYPE_HYENA, (eChimps)target);
            public void SetMelee(int target, int value) => GameUnitManagerAPI.Instance.SetMeleeDamageFromTo(eChimps.CHIMP_TYPE_HYENA, (eChimps)target, value);
        }

        // Main thread only (Unity driver). Sources and their native setters: AnimalNetworkReading.
        // An exception marks the reading unreadable, which the gate treats as networked.
        private AnimalNetworkReading ReadNetwork()
        {
            var reading = new AnimalNetworkReading();
            try
            {
                reading.MultiplayerGame = GameNetworkAPI.IsMultiplayerGame();
                global::Director director = global::Director.instance;
                reading.MatchRunning = director != null && director.SimRunning;
                reading.LobbyPresent = GameNetworkAPI.IsLobbyEnvironment();
            }
            catch (Exception ex) { reading.Unreadable = true; if (gateLogs++ < 8) log.LogWarning("ANIMALS_MP_GATE network state unreadable; treated as multiplayer. " + ex.Message); }
            return reading;
        }

        private void LogGate(string stage, AnimalGateResult r)
        {
            if (!r.ModeChanged && r.RestoredMelee == 0 && r.AppliedMelee == 0) return;
            if (gateLogs >= 64) return;
            if (++gateLogs == 64) { log.LogInfo("ANIMALS_MP_GATE log cap reached (64 lines); gate state changes are no longer logged this process"); return; }
            string inputs = !r.HasReading ? " inputs=none" : " mp_game=" + r.Reading.MultiplayerGame + " sim_running=" + r.Reading.MatchRunning +
                " lobby=" + r.Reading.LobbyPresent + " lobby_counts=" + r.LobbyCounted + " mp_latched=" + r.MultiplayerLatched + " unreadable=" + r.Reading.Unreadable;
            log.LogInfo("ANIMALS_MP_GATE stage=" + stage + " mode=" + r.Mode + " balance=" + (r.Mode == AnimalGateMode.SinglePlayer ? "on" : "off") +
                " hp_owner=APIShared.Health applied_melee=" + r.AppliedMelee +
                " restored_melee=" + r.RestoredMelee + " melee_entries=" + session.MeleeEntries + inputs);
        }

        internal AnimalRuntime(ManualLogSource log, LandscapeBridge bridge, string artDirectory, bool trace, AnimalHealthPolicy health)
        {
            this.log = log; this.bridge = bridge; this.trace = trace;
            this.health = health ?? throw new ArgumentNullException(nameof(health));
            records = health.Records; gate = health.Sync;
            try
            {
                art = new AnimalArt(artDirectory);
                // All hooks have exact named/signature guards before any registration.
                Type editor = typeof(GameUnitManagerAPI).Assembly.GetType("SHCDESE.Detours.BulkMapEditorDetours", true);
                MethodInfo place = Method(editor, "c_game_editor_place_animal_hook_impl", typeof(long), typeof(NativePointer<GameTribeManager>), typeof(eMappers), typeof(int), typeof(int), typeof(ushort));
                MethodInfo body = Method(typeof(SpriteMapping), "SetBodySprite", typeof(void), typeof(SpriteRenderer), typeof(int), typeof(int), typeof(int), typeof(bool), typeof(int), typeof(int));
                var ed = Method(typeof(EngineInterface), "LoadMapFile", typeof(EngineInterface.LoadMapReturnData), typeof(string), typeof(bool));
                var sv = Method(typeof(EngineInterface), "LoadSaveFile", typeof(EngineInterface.LoadMapReturnData), typeof(string));
                var pl = Method(typeof(EngineInterface), "loadMap", typeof(EngineInterface.LoadMapReturnData), typeof(int), typeof(string), typeof(bool), typeof(bool), typeof(int), typeof(int), typeof(bool));
                var ne = Method(typeof(EngineInterface), "newMapEditor", typeof(EngineInterface.LoadMapReturnData), typeof(int), typeof(int), typeof(bool), typeof(bool));
                registered = ModSaveDataAPI.Instance.RegisterModDataHandler(SaveKey,
                    context => { lock (gate) return records.Save(); },
                    (bytes, context) => { lock (gate) { try { records.Load(bytes); log.LogInfo("ANIMALS_METADATA loaded=" + records.Count); } catch (Exception ex) { records.Clear(); log.LogError("Animal metadata invalid; native fallback. " + ex.Message); } } },
                    () => Reset());
                if (!registered) throw new InvalidOperationException("Animal save key already registered");
                subscriptions.Add(UnitR3EventHooks.OnUnitCreate.Observable.Subscribe(Create));
                subscriptions.Add(UnitR3EventHooks.OnUnitDelete.Observable.Subscribe(Delete));
                subscriptions.Add(UnitR3EventHooks.OnUnitTakeProjectileDamageEx.Observable.Subscribe(Projectile));
                subscriptions.Add(UnitR3EventHooks.OnUnitUnityVisualSpawn.Observable.Subscribe(e =>
                {
                    if (e.SpriteRenderer == null || !Identity(e.UnitId, out uint global, out int type)) return;
                    lock (gate) if (records.Handles(type)) rendererUnits[e.SpriteRenderer.GetInstanceID()] = e.UnitId;
                }));
                subscriptions.Add(UnitR3EventHooks.OnUnitUnityVisualRemove.Observable.Subscribe(e =>
                { if (e.Chimp?.sprRenderer != null) lock (gate) rendererUnits.Remove(e.Chimp.sprRenderer.GetInstanceID()); }));
                originalPlace = Install(place, (PlaceAnimal)Place);
                originalBody = Install(body, (BodyDraw)Draw);
                editorLoad = Install(ed, (EditorLoad)LoadEditor);
                saveLoad = Install(sv, (SaveLoad)LoadSave);
                playLoad = Install(pl, (PlayLoad)LoadPlay);
                newEditor = Install(ne, (NewEditor)CreateMap);
                if (art.Count == 0) throw new InvalidOperationException("Approved animal frame table missing");
                health.SetRuntimeReady();
                log.LogInfo("ANIMALS_READY version=0.2.3.3 art_frames=" + art.Count + "; Byzantine future placements: deer/stag, wolf, bear; author game QA pending");
            }
            catch { Dispose(); throw; }
        }
        private static MethodInfo Method(Type type, string name, Type returns, params Type[] parameters)
        {
            MethodInfo m = type.GetMethod(name, BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic, null, parameters, null);
            if (m == null || m.ReturnType != returns) throw new MissingMethodException(type.FullName, name);
            return m;
        }
        private T Install<T>(MethodInfo method, T replacement) where T : Delegate
        { var hook = new Hook(method, replacement); hooks.Add(hook); return hook.GenerateTrampoline<T>(); }
        private long Place(NativePointer<GameTribeManager> manager, eMappers mapper, int x, int y, ushort height)
        {
            bool greek = false;
            bool eligible = Volatile.Read(ref loading) == 0 && (mapper == eMappers.MAPPER_DEER || mapper == eMappers.MAPPER_HYENA || mapper == eMappers.MAPPER_LION) && bridge.TryPlacement(out greek);
            // Enclose the SE wrapper, including mirrored raw-original calls before its Pre event.
            using (new AnimalPlacementScope(eligible, greek)) return originalPlace(manager, mapper, x, y, height);
        }
        private unsafe void Create(UnitCreateEventArgs e)
        {
            if (e.Phase != EventHookPhase.Post || e.ReturnValue <= 0 || e.ReturnValue > int.MaxValue ||
                !records.Handles((int)e.UnitType)) return;
            int id = (int)e.ReturnValue;
            if (!Identity(id, out uint global, out int type) || type != (int)e.UnitType) { log.LogWarning("ANIMALS_CREATE identity rejected id=" + id); return; }
            lock (gate)
            {
                try
                {
                    AnimalRecords.Record r;
                    if (AnimalPlacementScope.TryGet(out bool greek))
                        r = records.Place(global, type, greek, AnimalPlacementScope.RequestedVariant);
                    else if (!TryInherit(id, global, type, out r)) return;
                    if (trace || placementLogs++ < 16) log.LogInfo("ANIMALS_PLACE id=" + id + " global=" + global + " type=" + type + " greek=" + r.Greek + " variant=" + r.Variant);
                }
                catch (InvalidOperationException ex) { log.LogWarning("Animal creation not tagged: " + ex.Message); }
            }
        }
        private void Delete(UnitDeleteEventArgs e)
        {
            if (e.UnitId > int.MaxValue) return;
            int id = (int)e.UnitId;
            lock (gate)
            {
                if (e.Phase == EventHookPhase.Pre)
                { if (Identity(id, out uint global, out int type) && records.Handles(type)) deleting[id] = global; return; }
                if (!deleting.TryGetValue(id, out uint before)) return;
                deleting.Remove(id);
                // Failed/cancelled deletion must retain the animal's saved style.
                if (Identity(id, out uint after, out _) && after == before) return;
                records.Remove(before);
            }
        }
        private static unsafe bool Identity(int id, out uint global, out int type)
        {
            global = 0; type = -1;
            if (!GameUnitManagerAPI.Instance.IsValidId(id) || !GameUnitManagerAPI.Instance.TryGetUnitById(id, out GameUnit* unit) || unit == null || unit->r_AliveState == AliveState.None) return false;
            global = unit->r_GlobalId; type = (int)unit->r_UnitChimp;
            return global != 0 && global == unit->r_GlobalId && type == (int)unit->r_UnitChimp;
        }
        private unsafe void Draw(SpriteRenderer renderer, int gm, int image, int colour, bool alt, int chop, int transparency)
        {
            originalBody(renderer, gm, image, colour, alt, chop, transparency);
            if (renderer == null || Volatile.Read(ref loading) != 0 || (gm != 91 && gm != 222 && gm != 92)) return;
            int id; AnimalRecords.Record r;
            lock (gate)
            {
                if (!rendererUnits.TryGetValue(renderer.GetInstanceID(), out id) || !Identity(id, out uint global, out int type) ||
                    (type == (int)eChimps.CHIMP_TYPE_DEER ? gm != 91 : type == (int)eChimps.CHIMP_TYPE_HYENA ? gm != 222 : type == (int)eChimps.CHIMP_TYPE_LION ? gm != 92 : true)) return;
                if (trace && diagnosticRows < 4096 && GameUnitManagerAPI.Instance.TryGetUnitById(id, out GameUnit* unit))
                {
                    string row = type + "," + gm + "," + image + "," + alt + "," + unit->r_Direction + "," + unit->r_SpriteAnimationGroup + "," + unit->r_CurrentSpriteAnimationFrame + "," + unit->r_AIState;
                    if (observed.Add(row)) { diagnosticRows++; log.LogInfo("ANIMALS_FRAME " + row); }
                }
                if (!records.TryGet(global, type, out r) || !r.Greek) return;
            }
            if (artFault || chop != 0) return;
            try
            {
                Sprite sprite = art.Get(r.Type, gm, image, alt, r.Variant);
                if (sprite == null) return; // Preserve the exact native draw for unknown/missing frames.
                renderer.sprite = sprite; renderer.sharedMaterial = art.Material;
                renderer.color = new Color(1, 1, 1, renderer.color.a);
                if (drawLogs++ < 16) log.LogInfo("ANIMALS_DRAW id=" + id + " type=" + r.Type + " gm=" + gm + " image=" + image + " variant=" + r.Variant);
            }
            catch (Exception ex) { artFault = true; log.LogError("Animal art disabled; native draws retained. " + ex); }
        }
        internal bool IsBoar(int id)
        { lock (gate) return Identity(id, out uint global, out int type) && records.TryGet(global, type, out var r) && r.Greek && type == 87 && r.Variant == 2; }
        private unsafe void Projectile(UnitTakeDamageByProjectileExEventArgs e)
        {
            // Caller thread is not the main thread: read only the flag the main-thread scan published.
            if (!session.SinglePlayerConfirmed) return;
            if (e.Phase != EventHookPhase.Pre || e.Damage <= 0 || !Identity(e.AttackedUnitId, out uint global, out int type) || type != 45) return;
            lock (gate) if (!records.TryGet(global, type, out var r) || !r.Greek) return;
            if (!GameProjectileManagerAPI.Instance.TryGetProjectileById(e.ProjectileId, out GameProjectile* p) || p == null) return;
            if (p->r_ProjectileType == ProjectileType.ArcherArrow || p->r_ProjectileType == ProjectileType.CrossbowBolt) e.Damage = 15000;
        }
        internal unsafe void Tick()
        {
            if (disposed || Volatile.Read(ref loading) != 0 || Time.unscaledTime < nextScan) return;
            nextScan = Time.unscaledTime + .5f;
            AnimalGateResult gateResult;
            try { gateResult = session.Scan(ReadNetwork(), bridge.Ready, tables); }
            catch { session.Fault(); throw; }
            LogGate("scan", gateResult);
            // Multiplayer, lobby, fault or landscape not ready: no table, unit or projectile writes.
            if (!gateResult.BalanceAllowed) return;
            var api = GameUnitManagerAPI.Instance;
            var units=api.GetUnitsAsSpan();
            for (int i=0;i<units.Length;i++)
            {
                int id=i+1; if (!Identity(id,out uint global,out int type) || !records.Handles(type)) continue;
                if (!api.TryGetUnitById(id,out GameUnit* u) || u==null) continue;
                lock(gate)
                {
                    // Native offspring share a verified living tribe leader. Never infer
                    // appearance from the currently selected editor dropdown or proximity.
                    if (!records.TryGet(global,type,out var r) && u->r_TribeLeaderUnitId!=id && Identity(u->r_TribeLeaderUnitId,out uint pg,out int pt) && pt==type && records.TryGet(pg,pt,out var parent))
                        r=records.Place(global,type,parent.Greek,type==44 ? -1 : parent.Variant);
                    if (type==45 && r.Global==global && r.Greek && api.GetSpeed(id)!=1) api.SetSpeed(id,1);

                }
            }
        }
        // Called only under gate. This existing Post-creation producer prepares metadata
        // before the shared HP callback; the HP provider never follows a native parent.
        // Native event coverage/ordering still needs qualification before deployment.
        private unsafe bool TryInherit(int id, uint global, int type, out AnimalRecords.Record record)
        {
            if (records.TryGet(global, type, out record)) return true;
            var api = GameUnitManagerAPI.Instance;
            if (!api.TryGetUnitById(id, out GameUnit* unit) || unit == null || unit->r_TribeLeaderUnitId == id ||
                !Identity(unit->r_TribeLeaderUnitId, out uint parentGlobal, out int parentType) || parentType != type ||
                !records.TryGet(parentGlobal, parentType, out var parent)) return false;
            record = records.Place(global, type, parent.Greek, type == 44 ? -1 : parent.Variant);
            return true;
        }
        private void Reset()
        { health.Suspend(); lock (gate) { records.Clear(); rendererUnits.Clear(); deleting.Clear(); observed.Clear(); diagnosticRows = placementLogs = drawLogs = 0; nextScan = 0; } }
        private void Begin()
        {
            Interlocked.Increment(ref loading); Reset();
            // The next world loads from the native tables; never let a failure here break the load.
            try { LogGate("world-change", session.WorldChanging(tables)); }
            catch (Exception ex) { session.Fault(); if (gateLogs++ < 8) log.LogError("ANIMALS_MP_GATE restore failed; balance disabled for this process. " + ex); }
        }
        private void End() { Interlocked.Decrement(ref loading); }
        private EngineInterface.LoadMapReturnData LoadEditor(string path, bool editor)
        { Begin(); try { return editorLoad(path, editor); } finally { End(); } }
        private EngineInterface.LoadMapReturnData LoadSave(string path)
        { Begin(); try { return saveLoad(path); } finally { End(); } }
        private EngineInterface.LoadMapReturnData LoadPlay(int campaign, string path, bool dummy, bool multi, int trailType, int trailId, bool classic)
        { Begin(); try { return playLoad(campaign, path, dummy, multi, trailType, trailId, classic); } finally { End(); } }
        private EngineInterface.LoadMapReturnData CreateMap(int size, int type, bool siege, bool multi)
        { Begin(); try { return newEditor(size, type, siege, multi); } finally { End(); } }
        public void Dispose()
        {
            if (disposed) return; disposed = true; health.Stop();
            foreach (var hook in hooks.AsEnumerable().Reverse()) Clean(hook.Dispose); hooks.Clear();
            foreach (var sub in subscriptions.AsEnumerable().Reverse()) Clean(sub.Dispose); subscriptions.Clear();
            if (registered) Clean(() => ModSaveDataAPI.Instance.UnregisterModDataHandler(SaveKey));
            // Process shutdown or failed construction: stop the projectile override; no native writes here.
            session.Fault();
            registered = false; if (art != null) Clean(art.Dispose); Reset();
        }
        private void Clean(Action cleanup)
        { try { cleanup(); } catch (Exception ex) { log.LogError("Animal cleanup failure (remaining resources still attempted): " + ex); } }
    }
}
