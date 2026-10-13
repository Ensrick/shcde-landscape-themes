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
using System.IO;
using System.Diagnostics;
using System.Threading;
using UnityEngine;

namespace LandscapeAnimals
{
    internal sealed class AnimalRuntime : IDisposable
    {
        internal const string SaveKey = "LandscapeAnimals.Palettes";
        internal const string BoarSaveKey="LandscapeAnimals.BoarBehavior";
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
        private readonly object gate = BoarNativeController.SimulationLock();
        private readonly ManualLogSource log;
        private readonly LandscapeBridge bridge;
        private readonly AnimalArt art;
        private readonly AnimalEvidence evidence;
        private BoarNativeController boars;
        private BoarDamageProof damageProof;
        private bool boarRegistered;
        private bool boarEnvelopeLoaded;
        private readonly AnimalRecords records = new AnimalRecords((int)eChimps.CHIMP_TYPE_DEER, (int)eChimps.CHIMP_TYPE_HYENA);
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
        private readonly HashSet<uint> balanceApplied = new HashSet<uint>();

        internal AnimalRuntime(ManualLogSource log, LandscapeBridge bridge, string artDirectory, bool trace,IntPtr module,string evidenceMode)
        {
            this.log = log; this.bridge = bridge; this.trace = trace;
            try
            {
                art = new AnimalArt(artDirectory);
                evidence=new AnimalEvidence(log,evidenceMode);
                if(!art.BoarCoverage())throw new InvalidOperationException("Complete boar art required before native activation");
                boars=new BoarNativeController(module,log,IsBoar,evidence);
                damageProof=new BoarDamageProof(boars,log,evidence);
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
                boarRegistered=ModSaveDataAPI.Instance.RegisterModDataHandler(BoarSaveKey,
                    context=>SaveBoars(),(bytes,context)=>LoadBoars(bytes),()=>ResetBoars());
                if(!boarRegistered)throw new InvalidOperationException("Boar save key already registered");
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
                Install(place, (PlaceAnimal)Place,t=>originalPlace=t);
                Install(body, (BodyDraw)Draw,t=>originalBody=t);
                Install(ed, (EditorLoad)LoadEditor,t=>editorLoad=t);
                Install(sv, (SaveLoad)LoadSave,t=>saveLoad=t);
                Install(pl, (PlayLoad)LoadPlay,t=>playLoad=t);
                Install(ne, (NewEditor)CreateMap,t=>newEditor=t);
                if (art.Count == 0) throw new InvalidOperationException("Approved animal frame table missing");
                evidence.Profile("startup",art.Count);
                log.LogInfo("ANIMALS_READY version=0.2.4 art_frames=" + art.Count + "; Byzantine future placements: deer/stag, wolf, bear, camel slot to boar; author game QA pending");
            }
            catch { Dispose(); throw; }
        }
        private static MethodInfo Method(Type type, string name, Type returns, params Type[] parameters)
        {
            MethodInfo m = type.GetMethod(name, BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic, null, parameters, null);
            if (m == null || m.ReturnType != returns) throw new MissingMethodException(type.FullName, name);
            return m;
        }
        private void Install<T>(MethodInfo method, T replacement,Action<T> publish) where T : Delegate
        {
            lock(gate)
            {
                var hook=new Hook(method,replacement,new HookConfig{ManualApply=true});hooks.Add(hook);
                publish(hook.GenerateTrampoline<T>());hook.Apply(); // fields valid before entry can run
            }
        }
        private long Place(NativePointer<GameTribeManager> manager, eMappers mapper, int x, int y, ushort height)
        {
            lock(gate)
            {
                bool greek = false;
                // Native Crusader camel editor button uses the retained MAPPER_BEAR name.
                bool eligible = !disposed && Volatile.Read(ref loading) == 0 && (mapper == eMappers.MAPPER_DEER || mapper == eMappers.MAPPER_HYENA || mapper == eMappers.MAPPER_LION || mapper==eMappers.MAPPER_BEAR) && bridge.TryPlacement(out greek);
                bool boar=eligible && greek && mapper==eMappers.MAPPER_BEAR;
                if(boar && (!boars.Ready || !damageProof.Ready)){evidence.Line("fault","key=boar stage=place state=refused reason=behavior_unavailable");return 0;}
                // Enclose the entire SE wrapper, including mirrored raw-original calls.
                var timer=Stopwatch.StartNew();
                try
                {
                    using (new AnimalPlacementScope(eligible, greek,boar?2:-1))
                        return originalPlace(manager,boar?eMappers.MAPPER_HYENA:mapper,x,y,height);
                }
                finally{if(eligible)evidence.Line("summary","key=animals stage=placement mapper="+(int)mapper+" greek="+greek+" boar="+boar+" elapsed_ms="+timer.ElapsedMilliseconds);}
            }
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
                    AnimalRecords.Record r = records.Place(global, type, greek, AnimalPlacementScope.RequestedVariant);
                    evidence.Unit("place",id,global,"carrier="+type+" variant="+r.Variant+" greek="+r.Greek+" source=editor palette_readback=true");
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
            var timer=Stopwatch.StartNew();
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
                lock(gate)evidence.Unit("draw",id,r.Global,"carrier="+r.Type+" gm="+gm+" image="+image+" variant="+r.Variant+" sprite_readback="+(renderer.sprite==sprite)+" ppu=80");
                if(timer.ElapsedMilliseconds>100)lock(gate)evidence.Line("summary","key=animals stage=draw id="+id+" global="+r.Global+" elapsed_ms="+timer.ElapsedMilliseconds+" cause=draw_and_art_realization");
                if (drawLogs++ < 16) log.LogInfo("ANIMALS_DRAW id=" + id + " type=" + r.Type + " gm=" + gm + " image=" + image + " variant=" + r.Variant);
            }
            catch (Exception ex) { artFault = true; log.LogError("Animal art disabled; native draws retained. " + ex); }
        }
        internal bool IsBoar(int id)
        {
            lock(gate)
            {
                if(disposed || Volatile.Read(ref loading)!=0 || !Identity(id,out uint global,out int type) || type!=87)return false;
                if(!records.TryGet(global,type,out var r))Inherit(id,global,type,out r);
                return r.Global==global && r.Greek && r.Variant==2;
            }
        }
        private unsafe bool Inherit(int id,uint global,int type,out AnimalRecords.Record record)
        {
            record=default;
            if(!GameUnitManagerAPI.Instance.TryGetUnitById(id,out GameUnit* u) || u==null || u->r_GlobalId!=global || u->r_TribeLeaderUnitId==id)return false;
            int leader=u->r_TribeLeaderUnitId;
            if(!Identity(leader,out uint pg,out int pt) || pt!=type || !GameUnitManagerAPI.Instance.TryGetUnitById(leader,out GameUnit* p) || p==null ||
                u->r_TribeId!=p->r_TribeId || !records.TryGet(pg,pt,out var parent))return false;
            record=records.Place(global,type,parent.Greek,type==44?-1:parent.Variant);
            evidence.Unit("inherit",id,global,"source=offspring parent_global="+pg+" carrier="+type+" variant="+record.Variant+" tribe="+u->r_TribeId);
            return true;
        }
        private unsafe void Projectile(UnitTakeDamageByProjectileExEventArgs e)
        {
            if (e.Phase != EventHookPhase.Pre || e.Damage <= 0 || !Identity(e.AttackedUnitId, out uint global, out int type) || type != 45) return;
            lock (gate) if (!records.TryGet(global, type, out var r) || !r.Greek) return;
            if (!GameProjectileManagerAPI.Instance.TryGetProjectileById(e.ProjectileId, out GameProjectile* p) || p == null) return;
            if (p->r_ProjectileType == ProjectileType.ArcherArrow || p->r_ProjectileType == ProjectileType.CrossbowBolt) e.Damage = 15000;
        }
        internal unsafe void Tick()
        {
            lock(gate)
            {
            if (disposed || Volatile.Read(ref loading) != 0 || !bridge.Ready || Time.unscaledTime < nextScan) return;
            nextScan = Time.unscaledTime + .5f;
            var api = GameUnitManagerAPI.Instance;
            // Apply only untouched native defaults. Explicit custom configs retain authority.
            if (api.GetDefaultHealth(eChimps.CHIMP_TYPE_HYENA) == 12000) api.SetDefaultHealth(eChimps.CHIMP_TYPE_HYENA, 5000);
            foreach (eChimps target in Enum.GetValues(typeof(eChimps)))
            {
                int n=(int)target; if (n < 0 || n >= 90) continue;
                if (HyenaDefaults.Values.TryGetValue(n, out int baseline) && api.GetMeleeDamageFromTo(eChimps.CHIMP_TYPE_HYENA, target) == baseline && baseline > 0)
                    api.SetMeleeDamageFromTo(eChimps.CHIMP_TYPE_HYENA, target, baseline / 2);
            }
            var units=api.GetUnitsAsSpan();
            for (int i=0;i<units.Length;i++)
            {
                int id=i+1; if (!Identity(id,out uint global,out int type) || !records.Handles(type)) continue;
                if (!api.TryGetUnitById(id,out GameUnit* u) || u==null) continue;
                lock(gate)
                {
                    // Native offspring share a verified living tribe leader. Never infer
                    // appearance from the currently selected editor dropdown or proximity.
                    if (!records.TryGet(global,type,out var r))Inherit(id,global,type,out r);
                    if (type==45 && r.Global==global && r.Greek && api.GetSpeed(id)!=1) api.SetSpeed(id,1);
                    if (balanceApplied.Contains(global)) continue;
                    int health=type==87 && u->r_MaxHealth==12000 ? 5000 : type==45 && r.Global==global && r.Greek && u->r_MaxHealth==12000 ? 20000 : 0;
                    if (health>0)
                    {
                        int current=(int)Math.Min((ulong)health,(ulong)u->r_CurrentHealth*(ulong)health/u->r_MaxHealth);
                        api.SetMaxHealth(id,health);api.SetCurrentHealth(id,current);
                        evidence.Unit("health",id,global,"carrier="+type+" hp_expected="+current+" hp_readback="+u->r_CurrentHealth+" max_expected="+health+" max_readback="+u->r_MaxHealth);
                    }
                    
                    if (r.Global==global || type==87) balanceApplied.Add(global);
                }
            }
            evidence.Poll(artFault || !boars.Ready || !damageProof.Ready);
            }
        }
        private byte[] SaveBoars()
        {
            lock(gate)using(var stream=new MemoryStream())using(var writer=new BinaryWriter(stream))
            {var p=boars.Save();var s=damageProof.Save();writer.Write("LandscapeBoars/1");writer.Write(p.Length);writer.Write(p);writer.Write(s.Length);writer.Write(s);writer.Flush();return stream.ToArray();}
        }
        private void LoadBoars(byte[] bytes)
        {
            lock(gate)
            {
                byte[] previousPolicy=boars.Save(),previousShots=damageProof.Save();
                try
                {
                    if(bytes==null || bytes.Length>3*1024*1024)throw new InvalidDataException("Boar envelope size");
                    using(var stream=new MemoryStream(bytes,false))using(var reader=new BinaryReader(stream))
                    {
                        if(reader.ReadString()!="LandscapeBoars/1")throw new InvalidDataException("Boar envelope schema");
                        int p=reader.ReadInt32();if(p<0 || p>1024*1024)throw new InvalidDataException("Boar policy size");
                        byte[] policy=reader.ReadBytes(p);if(policy.Length!=p)throw new EndOfStreamException();
                        int s=reader.ReadInt32();if(s<0 || s>1024*1024)throw new InvalidDataException("Boar shot size");
                        byte[] shots=reader.ReadBytes(s);if(shots.Length!=s || stream.Position!=stream.Length)throw new InvalidDataException("Boar envelope length");
                        boars.Load(policy);damageProof.Load(shots);
                    }
                    evidence.Line("summary","key=boar stage=load state=restored");
                    boarEnvelopeLoaded=true;
                }
                catch(Exception ex){boars.Load(previousPolicy);damageProof.Load(previousShots);log.LogError("Boar metadata refused; prior state retained. "+ex);}
            }
        }
        private void ResetBoars(){lock(gate){boarEnvelopeLoaded=false;boars?.Reset();damageProof?.Reset();}}
        private void Reset()
        { lock (gate) { ResetBoars();evidence?.Reset();records.Clear(); rendererUnits.Clear(); deleting.Clear(); observed.Clear(); balanceApplied.Clear(); diagnosticRows = placementLogs = drawLogs = 0; nextScan = 0; } }
        private void Begin() { if(Interlocked.Increment(ref loading)==1)Reset(); }
        private unsafe void End()
        {
            if(Interlocked.Decrement(ref loading)!=0)return;
            lock(gate)
            {
                bool hasBoars=false;
                foreach(var u in GameUnitManagerAPI.Instance.GetUnitsAsSpan())
                    if(u.r_GlobalId!=0 && (int)u.r_UnitChimp==87 && records.TryGet(u.r_GlobalId,87,out var r) && r.Greek && r.Variant==2){hasBoars=true;break;}
                if(hasBoars && !boarEnvelopeLoaded)boars.MetadataFailure();
                evidence?.Profile("map_load_end",art.Count);
            }
        }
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
            lock(gate)
            {
            if (disposed) return; disposed = true;
            foreach (var hook in hooks.AsEnumerable().Reverse()) Clean(hook.Dispose); hooks.Clear();
            foreach (var sub in subscriptions.AsEnumerable().Reverse()) Clean(sub.Dispose); subscriptions.Clear();
            if (registered) Clean(() => ModSaveDataAPI.Instance.UnregisterModDataHandler(SaveKey));
            registered = false; if (art != null) Clean(art.Dispose); Reset();
            if(boarRegistered)Clean(()=>ModSaveDataAPI.Instance.UnregisterModDataHandler(BoarSaveKey));boarRegistered=false;
            if(damageProof!=null)Clean(damageProof.Dispose);
            if(boars!=null)Clean(boars.Dispose);
            }
        }
        private void Clean(Action cleanup)
        { try { cleanup(); } catch (Exception ex) { log.LogError("Animal cleanup failure (remaining resources still attempted): " + ex); } }
    }
}
