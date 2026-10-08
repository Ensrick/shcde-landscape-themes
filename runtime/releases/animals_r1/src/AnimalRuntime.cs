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
        private readonly object gate = new object();
        private readonly ManualLogSource log;
        private readonly LandscapeBridge bridge;
        private readonly AnimalArt art;
        private readonly AnimalRecords records = new AnimalRecords((int)eChimps.CHIMP_TYPE_DEER, (int)eChimps.CHIMP_TYPE_HYENA);
        private readonly bool trace;
        private bool registered, disposed, artFault;
        private int loading, diagnosticRows;
        private PlaceAnimal originalPlace;
        private BodyDraw originalBody;
        private EditorLoad editorLoad;
        private SaveLoad saveLoad;
        private PlayLoad playLoad;
        private NewEditor newEditor;

        internal AnimalRuntime(ManualLogSource log, LandscapeBridge bridge, string artDirectory, bool trace)
        {
            this.log = log; this.bridge = bridge; this.trace = trace;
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
                log.LogInfo("ANIMALS_READY records=0 art_frames=" + art.Count + "; next placements only; source art review pending, not a release");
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
            bool eligible = Volatile.Read(ref loading) == 0 && (mapper == eMappers.MAPPER_DEER || mapper == eMappers.MAPPER_HYENA) && bridge.TryPlacement(out greek);
            // Enclose the SE wrapper, including mirrored raw-original calls before its Pre event.
            using (new AnimalPlacementScope(eligible, greek)) return originalPlace(manager, mapper, x, y, height);
        }
        private unsafe void Create(UnitCreateEventArgs e)
        {
            if (e.Phase != EventHookPhase.Post || e.ReturnValue <= 0 || e.ReturnValue > int.MaxValue ||
                !AnimalPlacementScope.TryGet(out bool greek) || !records.Handles((int)e.UnitType)) return;
            int id = (int)e.ReturnValue;
            if (!Identity(id, out uint global, out int type) || type != (int)e.UnitType) { log.LogWarning("ANIMALS_CREATE identity rejected id=" + id); return; }
            lock (gate)
            {
                try
                {
                    AnimalRecords.Record r = records.Place(global, type, greek);
                    if (trace) log.LogInfo("ANIMALS_PLACE id=" + id + " global=" + global + " type=" + type + " greek=" + r.Greek + " variant=" + r.Variant);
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
            if (renderer == null || Volatile.Read(ref loading) != 0 || (gm != 91 && gm != 222)) return;
            int id; AnimalRecords.Record r;
            lock (gate)
            {
                if (!rendererUnits.TryGetValue(renderer.GetInstanceID(), out id) || !Identity(id, out uint global, out int type) ||
                    (type == (int)eChimps.CHIMP_TYPE_DEER ? gm != 91 : type == (int)eChimps.CHIMP_TYPE_HYENA ? gm != 222 : true)) return;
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
            }
            catch (Exception ex) { artFault = true; log.LogError("Animal art disabled; native draws retained. " + ex); }
        }
        private void Reset()
        { lock (gate) { records.Clear(); rendererUnits.Clear(); deleting.Clear(); observed.Clear(); diagnosticRows = 0; } }
        private void Begin() { Interlocked.Increment(ref loading); Reset(); }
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
            if (disposed) return; disposed = true;
            foreach (var hook in hooks.AsEnumerable().Reverse()) Clean(hook.Dispose); hooks.Clear();
            foreach (var sub in subscriptions.AsEnumerable().Reverse()) Clean(sub.Dispose); subscriptions.Clear();
            if (registered) Clean(() => ModSaveDataAPI.Instance.UnregisterModDataHandler(SaveKey));
            registered = false; if (art != null) Clean(art.Dispose); Reset();
        }
        private void Clean(Action cleanup)
        { try { cleanup(); } catch (Exception ex) { log.LogError("Animal cleanup failure (remaining resources still attempted): " + ex); } }
    }
}
