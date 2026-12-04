using BepInEx.Logging;
using MonoMod.RuntimeDetour;
using R3;
using RedBird.Core.Memory;
using SHCDESE.API;
using SHCDESE.API.LowLevel;
using SHCDESE.EventAPI;
using SHCDESE.Interop;
using SHCDESE.Interop.Enums;
using System;
using System.Collections.Generic;
using System.Reflection;
using System.Threading;

namespace LandscapeThemes
{
    internal sealed class PlacementPalettes : IDisposable
    {
        internal static PlacementPalettes Current { get; private set; }
        internal readonly PaletteMap Map = new PaletteMap();
        private readonly ThemeState legacy;
        private readonly List<IDisposable> subscriptions = new List<IDisposable>();
        private readonly List<Hook> hooks = new List<Hook>();
        private TerrainPlacementObserver terrainObserver;
        private bool registered;
        private readonly object dirtyGate = new object();
        private readonly HashSet<long> dirtyGround = new HashSet<long>();
        [ThreadStatic] private static int editorDepth;
        [ThreadStatic] private static string parentPalette, brushPalette;
        internal bool Loading { get; private set; }
        internal bool Ready { get; private set; }
        private int mapEpoch;
        internal int MapEpoch => Volatile.Read(ref mapEpoch);
        private delegate long EditorPlace(IntPtr manager, int x, int y, eMappers mapper);
        private delegate long Growth(NativePointer<GameVegetationManager> manager, int id, int unknown);
        private delegate long Paint(IntPtr manager,int brush,int id,int y,int unknown,int property,int type,byte other);
        private delegate long ClearPaint(IntPtr manager,int id,int y,int brush);
        private delegate long HeightPaint(IntPtr manager,int id,int y,int brush,int value);
        private delegate long NumberHeight(IntPtr manager,int id,int y,int brush,short value);
        private EditorPlace originalEditor;
        private Growth originalGrowth;
        private Paint originalPaint;
        private ClearPaint originalClear;
        private HeightPaint originalPreset, originalRaise;
        private ClearPaint originalEven;
        private NumberHeight originalNumber;
        internal int Revision => Map.Revision;
        internal PlacementPalettes(ManualLogSource log, ThemeState legacy, CrusaderLibraryLoadContext context)
        {
            VegetationIdentity.ValidateLayout(); // Fail before publishing/registration.
            this.legacy = legacy;
            if (Current != null) throw new InvalidOperationException("Placement palettes already active.");
            try
            {
            registered = ModSaveDataAPI.Instance.RegisterModDataHandler("LandscapeThemes.Palettes", context2 => { var payload=Map.Save(); RuntimeDiagnostics.Event("metadata", "save", "bytes="+payload.Length+" records="+Map.Count); return payload; },
                (bytes, context2) => { try { Map.Load(bytes); RuntimeDiagnostics.Event("metadata", "loaded", "bytes="+(bytes?.Length ?? 0)+" records="+Map.Count); } catch (Exception ex) { RuntimeDiagnostics.Event("metadata", "failed", "reason="+ex.GetType().Name); Map.Clear(); log.LogError("Palette data invalid; legacy appearance retained. " + ex.Message); } finally { Interlocked.Increment(ref mapEpoch); } }, () => { Map.Clear(); Interlocked.Increment(ref mapEpoch); });
            if (!registered) throw new InvalidOperationException("Palette save handler already registered");
            Type editor = typeof(GameVegetationManagerAPI).Assembly.GetType("SHCDESE.Detours.BulkMapEditorDetours", true);
            Type vegetation = typeof(GameVegetationManagerAPI).Assembly.GetType("SHCDESE.Detours.BulkVegetationDetours", true);
            // Install the guarded native observers before enabling the author-facing menu.
            terrainObserver = new TerrainPlacementObserver(log,this,context);
            originalEditor = Install(editor,"c_game_editor_place_vegetation_hook_impl",(EditorPlace)PlaceEditor);
            originalGrowth = Install(vegetation,"c_game_vegetation_growth_handler_hook_impl",(Growth)Grow);
            originalPaint = Install(editor,"c_game_editor_brush_set_tiletype_hook_impl",(Paint)PaintEditor);
            originalClear = Install(editor,"c_game_editor_brush_set_tiletype_to_none_hook_impl",(ClearPaint)ClearEditor);
            originalPreset = Install(editor,"c_game_editor_brush_set_height_to_preset_hook_impl",(HeightPaint)PresetEditor);
            originalRaise = Install(editor,"c_game_editor_brush_raise_tileheight_hook_impl",(HeightPaint)RaiseEditor);
            originalNumber = Install(editor,"c_game_editor_brush_set_height_to_number_hook_impl",(NumberHeight)NumberEditor);
            originalEven = Install(editor,"c_game_editor_brush_even_height_hook_impl",(ClearPaint)EvenEditor);
            subscriptions.Add(VegetationR3EventHooks.OnVegetationCreate.Observable.Subscribe(e =>
            {
                RuntimeDiagnostics.Count(e.Phase == EventHookPhase.Post ? "tree_create_post" : "tree_create_pre");
                if (!Ready || Loading || e.Phase != EventHookPhase.Post) return;
                if (!VegetationIdentity.TryGet(e.ReturnValue, out GameVegetation v))
                { RuntimeDiagnostics.Count("tree_create_invalid_slot"); return; }
                if (v.r_TilePositionX != e.TileX || v.r_TilePositionY != e.TileY || v.r_VegetationType != e.VegetationType)
                { RuntimeDiagnostics.Count("tree_create_identity_mismatch"); return; }
                string palette = editorDepth > 0 ? Map.Selected : parentPalette;
                if (palette == null) palette = DefaultTree((int)e.VegetationType);
                Map.Remove('T',e.TileX,e.TileY);
                Map.Place('T',e.TileX,e.TileY,(int)e.VegetationType,palette);
                RuntimeDiagnostics.Count("record_tree");
                RuntimeDiagnostics.Count(palette == PaletteMap.Byzantine ? "record_tree_byzantine" : "record_tree_native");
            }));
            subscriptions.Add(VegetationR3EventHooks.OnVegetationDelete.Observable.Subscribe(e =>
            {
                if (!Ready || Loading || e.Phase != EventHookPhase.Pre) return;
                if (VegetationIdentity.TryGet(e.VegetationId,out GameVegetation v))
                { Map.Remove('T',v.r_TilePositionX,v.r_TilePositionY); RuntimeDiagnostics.Count("tree_delete_record"); }
            }));
            subscriptions.Add(BuildingR3EventHooks.OnBuildingSpawn.Observable.Subscribe(e =>
            {
                if (!Ready || Loading || e.Phase != EventHookPhase.Post || e.ReturnValue<=0) return;
                unsafe
                {
                    if (!GameBuildingManagerAPI.Instance.TryGetBuildingById(checked((int)e.ReturnValue),out GameBuilding* b) ||
                        b->r_GlobalId==0 || b->r_BuildingType!=e.Building || b->r_TilePositionXBegin!=e.TileX || b->r_TilePositionYBegin!=e.TileY) return;
                    string palette = ThemeButton.InEditor ? Map.Selected : Ground(e.TileX,e.TileY);
                    Map.Remove('B',e.TileX,e.TileY); Map.Place('B',e.TileX,e.TileY,(int)e.Building,palette); RuntimeDiagnostics.Count("record_building");
                }
            }));
            subscriptions.Add(BuildingR3EventHooks.OnBuildingDelete.Observable.Subscribe(e =>
            {
                if (!Ready || Loading || e.Phase != EventHookPhase.Pre) return;
                unsafe { if (GameBuildingManagerAPI.Instance.TryGetBuildingById(e.BuildingId,out GameBuilding* b)) Map.Remove('B',b->r_TilePositionXBegin,b->r_TilePositionYBegin); }
            }));
            foreach (Hook hook in hooks) hook.Apply();
            log.LogInfo("LANDSCAPE_PALETTES: one placement choice; persistent ground, object and building styles. No whole-map selector.");
            Ready=true; Current=this;
            terrainObserver.Activate(); // All palette hooks, subscriptions and persistence are now prepared.
            }
            catch (Exception startup)
            {
                try { Dispose(); }
                catch (Exception cleanup) { ThemeRuntime.RetainFailedPart(this); throw new ThemeCleanupFailure("Palette startup and rollback failed.", startup, cleanup); }
                throw;
            }
        }
        public void Dispose()
        {
            Ready=false; Loading=true;
            if (ReferenceEquals(Current,this)) Current=null;
            var failures=new List<Exception>();
            for (int i=subscriptions.Count-1;i>=0;--i)
                try { subscriptions[i].Dispose(); subscriptions.RemoveAt(i); } catch (Exception ex) { failures.Add(ex); }
            for (int i=hooks.Count-1;i>=0;--i)
                try { hooks[i].Dispose(); hooks.RemoveAt(i); } catch (Exception ex) { failures.Add(ex); }
            if (terrainObserver!=null)
                try { terrainObserver.Dispose(); terrainObserver=null; } catch (Exception ex) { failures.Add(ex); }
            if (registered)
                try { ModSaveDataAPI.Instance.UnregisterModDataHandler("LandscapeThemes.Palettes"); registered=false; } catch (Exception ex) { failures.Add(ex); }
            if (failures.Count!=0) { ThemeRuntime.RetainFailedPart(this); throw new AggregateException("Palette cleanup failed.",failures); }
            ThemeRuntime.ForgetFailedPart(this);
        }
        private T Install<T>(Type type,string name,T replacement) where T : Delegate
        {
            MethodInfo method = type.GetMethod(name,BindingFlags.Public|BindingFlags.Static) ?? throw new MissingMethodException(type.FullName,name);
            var hook = new Hook(method,replacement,new HookConfig { ManualApply=true }); hooks.Add(hook); return hook.GenerateTrampoline<T>();
        }
        private string BeginBrush()
        { RuntimeDiagnostics.Count("brush_enter"); string old=brushPalette; if (Ready && !Loading && ThemeButton.InEditor) brushPalette=Map.Selected; return old; }
        private long PaintEditor(IntPtr m,int brush,int id,int y,int unk,int prop,int type,byte other)
        { string old=BeginBrush(); try { return originalPaint(m,brush,id,y,unk,prop,type,other); } finally { brushPalette=old; } }
        private long ClearEditor(IntPtr m,int id,int y,int brush)
        { string old=BeginBrush(); try { return originalClear(m,id,y,brush); } finally { brushPalette=old; } }
        private long PresetEditor(IntPtr m,int id,int y,int brush,int value)
        { string old=BeginBrush(); try { return originalPreset(m,id,y,brush,value); } finally { brushPalette=old; } }
        private long RaiseEditor(IntPtr m,int id,int y,int brush,int value)
        { string old=BeginBrush(); try { return originalRaise(m,id,y,brush,value); } finally { brushPalette=old; } }
        private long NumberEditor(IntPtr m,int id,int y,int brush,short value)
        { string old=BeginBrush(); try { return originalNumber(m,id,y,brush,value); } finally { brushPalette=old; } }
        private long EvenEditor(IntPtr m,int id,int y,int brush)
        { string old=BeginBrush(); try { return originalEven(m,id,y,brush); } finally { brushPalette=old; } }
        internal void AcceptTerrainCell(int y,int id)
        {
            if (!Ready) return;
            RuntimeDiagnostics.Count("terrain_callback");
            if (brushPalette==null || Loading) { RuntimeDiagnostics.Count("terrain_no_scope"); return; }
            if (y<0 || y>=GameTileManagerAPI.MAX_HEIGHT || id<0) { RuntimeDiagnostics.Count("terrain_bad_coordinate"); return; }
            int x=GameTileManagerAPI.Instance.GetTileXFromTileIdAndY(id,y);
            if (x<0 || x>=GameTileManagerAPI.MAX_WIDTH || GameTileManagerAPI.Instance.GetTileId(x,y)!=id) { RuntimeDiagnostics.Count("terrain_bad_coordinate"); return; }
            int revision=Map.Revision;
            Map.Place('G',x,y,0,brushPalette); RuntimeDiagnostics.Count("record_ground");
            if (Map.Revision==revision) return;
            // Refresh the edge neighbourhood; never assign its palette.
            lock (dirtyGate) for (int dx=-1;dx<=1;dx++) for (int dy=-1;dy<=1;dy++)
                if (x+dx>=0 && y+dy>=0 && x+dx<800 && y+dy<800)
                    dirtyGround.Add(((long)(x+dx)<<32)|(uint)(y+dy));
        }
        internal long[] DrainGroundChanges()
        { lock (dirtyGate) { var result=new long[dirtyGround.Count]; dirtyGround.CopyTo(result);dirtyGround.Clear();return result; } }
        private long PlaceEditor(IntPtr m,int x,int y,eMappers mapper)
        { if (!Ready) return originalEditor(m,x,y,mapper); RuntimeDiagnostics.Count("tree_editor_enter"); editorDepth++; try { return originalEditor(m,x,y,mapper); } finally { editorDepth--; } }
        private long Grow(NativePointer<GameVegetationManager> m,int id,int unknown)
        {
            if (!Ready) return originalGrowth(m,id,unknown);
            string old=parentPalette;
            try
            {
                parentPalette = null; // An invalid/nested parent must not inherit an outer scope.
                if (VegetationIdentity.TryGet(id,out GameVegetation v))
                { parentPalette=Map.Resolve('T',v.r_TilePositionX,v.r_TilePositionY,(int)v.r_VegetationType,DefaultTree((int)v.r_VegetationType)); RuntimeDiagnostics.Count("tree_growth_parent"); }
                else RuntimeDiagnostics.Count("tree_growth_invalid_slot");
                return originalGrowth(m,id,unknown);
            }
            finally { parentPalette=old; }
        }
        internal void BeginMap() { RuntimeDiagnostics.Event("map", "begin"); Loading=true; Map.Clear(); Interlocked.Increment(ref mapEpoch); lock (dirtyGate) dirtyGround.Clear(); }
        internal void EndMap() { Loading=false; RuntimeDiagnostics.Event("map", "end", "epoch="+MapEpoch+" records="+Map.Count); }
        private string DefaultTree(int type) => type==2 ? PaletteMap.Desert : legacy.CurrentName;
        private static bool InMap(int x,int y) => x>=0 && y>=0 && x<GameTileManagerAPI.MAX_WIDTH && y<GameTileManagerAPI.MAX_HEIGHT;
        internal string Ground(int x,int y) => InMap(x,y) ? Map.Resolve('G',x,y,0,legacy.CurrentName) : legacy.CurrentName;
        internal bool ThemedGround(int x,int y) => Ground(x,y)==PaletteMap.Byzantine;
        internal unsafe bool ThemedBuilding(int x,int y)
        {
            if (!InMap(x,y)) return false;
            int id=GameTileManagerAPI.Instance.GetTileBuildingId(GameTileManagerAPI.Instance.GetTileId(x,y));
            if (id>0 && GameBuildingManagerAPI.Instance.TryGetBuildingById(id,out GameBuilding* b) && b->r_GlobalId!=0)
                return Map.Resolve('B',b->r_TilePositionXBegin,b->r_TilePositionYBegin,(int)b->r_BuildingType,legacy.CurrentName)==PaletteMap.Byzantine;
            return false;
        }
        internal bool ThemedTree(int x,int y,int gm)
        {
            if (!InMap(x,y)) return false;
            int type=gm==70 ? 2 : gm==29 ? 4 : gm==30 ? 3 : gm==31 ? 1 : 0;
            return Map.Resolve('T',x,y,type,DefaultTree(type))==PaletteMap.Byzantine;
        }
        internal bool ThemedGhost => !Loading && ThemeButton.InEditor && Map.Selected==PaletteMap.Byzantine;
    }
}
