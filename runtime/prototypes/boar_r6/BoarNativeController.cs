using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using BepInEx.Logging;
using RedBird.Abstractions.Hooks;
using RedBird.Abstractions.Hooks.Transaction;
using RedBird.Backends.NativeX64;
using RedBird.Core.Memory;
using RedBird.X64.Hooks;
using RedBird.X64.Hooks.Transaction;
using SHCDESE.API;
using SHCDESE.API.LowLevel;
using SHCDESE.Interop;

namespace LandscapeAnimals
{
    // Candidate only until actual-source lifecycle/native/ABI and independent review pass.
    // Ordinary animals forward exactly once; only saved Greek type87/variant2 qualifies.
    internal sealed unsafe class BoarNativeController : IDisposable
    {
        internal const int AcquisitionRva=0x195170, AcceptedTargetRva=0x197b20,
            SearchRva=0x190780, SetupRva=0x181240, TypedRva=0x156dc0, HaltRva=0x196fd0;
        [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void UnitCall(IntPtr manager,int id);
        [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void TargetCall(IntPtr manager,int self,int target);
        [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate int SearchCall(IntPtr manager,int range,int flag,int x,int y);
        [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate int SetupCall(IntPtr ignored,int self,int target);
        [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void TypedCall();
        private readonly DetourHandle<UnitCall> acquisition=new DetourHandle<UnitCall>();
        private readonly DetourHandle<TargetCall> accepted=new DetourHandle<TargetCall>();
        private readonly DetourHandle<SearchCall> search=new DetourHandle<SearchCall>();
        private readonly DetourHandle<SetupCall> setup=new DetourHandle<SetupCall>();
        private readonly DetourHandle<TypedCall> typed=new DetourHandle<TypedCall>();
        private readonly UnitCall halt;
        private readonly HookTransaction transaction;
        private readonly ScanRegion region;
        private readonly Func<int,bool> own;
        private readonly ManualLogSource log;
        private readonly AnimalEvidence evidence;
        private readonly IntPtr manager;
        private readonly object sync=SimulationLock();
        private readonly BoarPackPolicy policy=new BoarPackPolicy();
        private bool disposed,faulted,metadataFault;
        private bool Operational=>!disposed && !faulted && !metadataFault;
        private int contacts,returns,denied,cancellations;
        [ThreadStatic] private static AcquisitionScope scope;
        private sealed class AcquisitionScope
        { internal IntPtr Manager;internal int Id;internal uint Global;internal bool Contact; }
        internal bool Ready=>Operational && acquisition.IsInstalled && accepted.IsInstalled && search.IsInstalled && setup.IsInstalled && typed.IsInstalled;
        internal bool MatchesManager(IntPtr address)=>address==manager && address!=IntPtr.Zero;

        internal BoarNativeController(IntPtr module,ManualLogSource logger,Func<int,bool> owns,AnimalEvidence evidence)
        {
            log=logger;own=owns;this.evidence=evidence;manager=(IntPtr)GameUnitManagerAPI.Instance.GetUnitManager().Pointer;
            ValidateLayout();
            // Exact installed image identity, then pristine entries: never stack an unknown patch.
            string file=null;
            foreach(System.Diagnostics.ProcessModule m in System.Diagnostics.Process.GetCurrentProcess().Modules)
                if(m.BaseAddress==module){file=m.FileName;break;}
            if(file==null)throw new InvalidOperationException("Native module path unavailable");
            using(var h=SHA256.Create())using(var stream=File.OpenRead(file))
                if(Hex(h.ComputeHash(stream))!="fbcb93195fc7efca9bdac5204852efdd76f9818f59a6711750d77c9cef2831e2")throw new InvalidOperationException("Unreviewed boar native image");
            RequireEntry(module,AcquisitionRva,"48895c24185556574154415541564157");
            RequireEntry(module,AcceptedTargetRva,"4883ec384585c00f8e800000004963c0");
            RequireEntry(module,SearchRva,"89542410555641544155415641574883");
            RequireEntry(module,SetupRva,"4585c00f8eb10000004863c24c8d0dad");
            RequireEntry(module,TypedRva,"48895c240848896c2410488974241857");
            RequireEntry(module,HaltRva,"4533d24863c24c69c090040000410fb7");
            halt=(UnitCall)Marshal.GetDelegateForFunctionPointer(IntPtr.Add(module,HaltRva),typeof(UnitCall));
            region=ScanRegion.FromModule(module,"CrusaderDE.dll (tagged boar groups)");
            transaction=new HookTransaction(region,null,new HookTransactionOptions {
                FailureMode=TransactionFailureMode.RollbackAndThrow,
                Backend=new NativeDetourBackend(new NativeDetourOptions{SuspendThreadsDuringPatch=false}),OwnsHooks=true });
            try
            {
                lock(sync)
                {
                    transaction.AddDetour(acquisition,HookTarget.FromRva(AcquisitionRva),(UnitCall)Acquire);
                    transaction.AddDetour(accepted,HookTarget.FromRva(AcceptedTargetRva),(TargetCall)Accept);
                    transaction.AddDetour(search,HookTarget.FromRva(SearchRva),(SearchCall)Search);
                    transaction.AddDetour(setup,HookTarget.FromRva(SetupRva),(SetupCall)Setup);
                    transaction.AddDetour(typed,HookTarget.FromRva(TypedRva),(TypedCall)Update);
                    if(!transaction.Commit().IsCompleteSuccess || !Ready)throw new InvalidOperationException("Incomplete boar target/continuation hooks");
                }
                log.LogInfo("BOAR_NATIVE_READY normal native close-melee reach; target-bound group aggression;400tick lease;8tile encounter leash; per-unit halt/path cleanup");
            }
            catch{transaction.Dispose();region.Dispose();throw;}
        }
        private static string Hex(byte[] bytes)=>BitConverter.ToString(bytes).Replace("-","").ToLowerInvariant();
        internal static object SimulationLock()
        {
            // Official SE lacks the fork's GameSimulationAPI. This is the same
            // named, guarded engine monitor used by the committed ByzantineSdk.
            var field=typeof(EngineInterface).GetField("threadLock",BindingFlags.Static|BindingFlags.NonPublic);
            if(field==null || !field.IsStatic || field.FieldType!=typeof(object))throw new MissingFieldException("EngineInterface.threadLock contract");
            return field.GetValue(null) ?? throw new InvalidOperationException("Engine monitor unavailable");
        }
        private static void RequireEntry(IntPtr module,int rva,string expected)
        {byte[] bytes=new byte[16];Marshal.Copy(IntPtr.Add(module,rva),bytes,0,bytes.Length);if(Hex(bytes)!=expected)throw new InvalidOperationException("Native boar entry already patched/changed: "+rva.ToString("x"));}
        internal static void ValidateLayout()
        {
            if(Marshal.SizeOf(typeof(GameUnit))!=0x490)throw new InvalidOperationException("GameUnit size");
            var fields=new Dictionary<string,int>{{nameof(GameUnit.r_AliveState),0x88},{nameof(GameUnit.r_UnitChimp),0x8a},
                {nameof(GameUnit.r_GlobalId),0x94},{nameof(GameUnit.r_AIState),0x2bc},{nameof(GameUnit.r_AttackingUnitId),0x33a},
                {nameof(GameUnit.N000001C2),0x33c},{nameof(GameUnit.r_AI_ContextTargetUnitId),0x39a},
                {nameof(GameUnit.r_AI_ContextTargetUnitGlobalId),0x39c},{nameof(GameUnit.N00006BBD),0x342},
                {nameof(GameUnit.r_AnimationTimer),0x2ac},{nameof(GameUnit.Unknown2),0x370},
                {nameof(GameUnit.N000001E6),0x3cc},{nameof(GameUnit.N0000012C),0xe4},
                {nameof(GameUnit.r_AIObjectiveState),0x354},{nameof(GameUnit.N000001A6),0x2cc},
                {nameof(GameUnit.r_PathPlanStateBitFlags),0xf2},{nameof(GameUnit.r_MovementSubstep),0xf4},
                {nameof(GameUnit.r_CurrentPathPlanIndex),0xf6},{nameof(GameUnit.r_PathPlanLength),0xf8}};
            foreach(var f in fields)if(Marshal.OffsetOf(typeof(GameUnit),f.Key).ToInt32()!=f.Value)throw new InvalidOperationException("Boar unit layout changed: "+f.Key);
        }
        private static bool Live(int id,out GameUnit* unit)
        {
            unit=null;
            return id>0 && id<10000 && GameUnitManagerAPI.Instance.IsValidId(id) &&
                GameUnitManagerAPI.Instance.TryGetUnitById(id,out unit) && unit!=null && (int)unit->r_AliveState==2 &&
                unit->r_GlobalId!=0 && unit->r_CurrentHealth>0 && !(unit->r_AIState>=111 && unit->r_AIState<=117);
        }
        private bool Actor(int id,out BoarPackPolicy.Actor actor)
        {
            actor=default;if(!own(id) || !Live(id,out var u) || (int)u->r_UnitChimp!=87)return false;
            int tribe=u->r_TribeId;
            if(!GameTribeManagerAPI.Instance.IsValidId(tribe) || !GameTribeManagerAPI.Instance.TryGetTribeById(tribe,out GameTribe* group) || group==null || group->r_GlobalId==0)return false;
            ulong pack=((ulong)(uint)tribe<<32)|group->r_GlobalId;
            actor=new BoarPackPolicy.Actor(id,u->r_GlobalId,pack,u->r_CurrentTilePositionX,u->r_CurrentTilePositionY);return actor.Valid;
        }
        private static bool Human(int type)=>(type>=1 && type<=38 && type!=9) || type==42 || type==53 || type==55 || (type>=70 && type<=85 && type!=77);
        private static BoarPackPolicy.Enemy Enemy(int id)
        {return Live(id,out var u)?new BoarPackPolicy.Enemy(id,u->r_GlobalId,u->r_CurrentTilePositionX,u->r_CurrentTilePositionY,true,Human((int)u->r_UnitChimp)):default;}
        private static long Tick()=>GameTimeManagerAPI.Instance.GetElapsedMapTicks();
        private void Fault(Exception e)
        {if(!faulted){faulted=true;policy.Clear();log.LogError("BOAR_NATIVE_FAULT placement disabled; distant search refused; "+e);}}
        private void Acquire(IntPtr nativeManager,int id)
        {
            lock(sync)
            {
                var original=acquisition.Original;var parent=scope;
                try
                {
                    if(disposed || nativeManager!=manager || !own(id)){original(nativeManager,id);return;}
                    CancelUnauthorized(id);
                    if(!Operational && Live(id,out _))return;
                    if(Actor(id,out var a))scope=new AcquisitionScope{Manager=nativeManager,Id=id,Global=a.Global,Contact=true};
                    else if(Live(id,out _))throw new InvalidOperationException("Live boar group identity unavailable");
                    else scope=null; // native dead-unit cleanup still forwards once
                    original(nativeManager,id);
                }
                catch(Exception e){Fault(e);} // never unwind or replay a native original
                finally{scope=parent;}
            }
        }
        private void Accept(IntPtr nativeManager,int id,int target)
        {
            lock(sync)try
            {
                accepted.Original(nativeManager,id,target);
                if(!Operational || scope==null || !scope.Contact || scope.Manager!=nativeManager || scope.Id!=id)return; // reciprocal assignment is not this boar's contact
                if(Actor(id,out var a) && a.Global==scope.Global && policy.Alert(a,Enemy(target),Tick(),true))
                {contacts++;evidence.Unit("contact",id,a.Global,"key=boar pack="+a.Pack+" target="+target+" verified=native_accepted_contact");if(contacts<=32)log.LogInfo("BOAR_PACK_CONTACT id="+id+" global="+a.Global+" pack="+a.Pack+" target="+target);}
            }
            catch(Exception e){Fault(e);}
        }
        private int Search(IntPtr nativeManager,int range,int flag,int x,int y)
        {
            lock(sync)try
            {
                int id=GameUnitManagerAPI.Instance.GetCurrentContextUnitId();
                if(disposed || !own(id))return search.Original(nativeManager,range,flag,x,y);
                if(nativeManager!=manager || !Operational || scope==null || scope.Manager!=manager || scope.Id!=id ||
                    !Actor(id,out var a) || a.Global!=scope.Global){denied++;return 0;}
                int target=policy.Target(a,Tick(),Enemy);if(target==0)denied++;else returns++;
                evidence.Count(target==0?"boar_search_refused":"boar_search_authorized");
                if(target!=0)evidence.Unit("group_target",id,a.Global,"key=boar pack="+a.Pack+" target="+target);
                return target; // do not execute/undo the original shared candidate scratch writes
            }
            catch(Exception e){Fault(e);return 0;}
        }
        private int Setup(IntPtr ignored,int id,int target)
        {
            lock(sync)try
            {
                if(disposed || !own(id))return setup.Original(ignored,id,target);
                if(Operational && scope!=null && scope.Id==id && scope.Manager==manager && Actor(id,out var a) &&
                    a.Global==scope.Global && policy.Allows(a,Enemy(target),Tick(),Enemy))return setup.Original(ignored,id,target);
            }
            catch(Exception e){Fault(e);}
            denied++;return 0;
        }
        private void Update()
        {
            lock(sync)
            {
                var original=typed.Original;var parent=scope;
                try
                {
                    int id=GameUnitManagerAPI.Instance.GetCurrentContextUnitId();
                    if(!disposed && own(id))
                    {
                        CancelUnauthorized(id);
                        if(Actor(id,out var a))scope=new AcquisitionScope{Manager=manager,Id=id,Global=a.Global,Contact=false};
                        else if(Live(id,out _))throw new InvalidOperationException("Live boar group identity unavailable");
                        else scope=null; // preserve native death/corpse animation progression
                    }
                    original();
                }
                catch(Exception e){Fault(e);} // freeze owned update on unsafe cancellation; no replay
                finally{scope=parent;}
            }
        }
        private void CancelUnauthorized(int id)
        {
            if(!Live(id,out var u) || !own(id) || (u->r_AIState!=106 && u->r_AIState!=207))return;
            uint global=u->r_GlobalId;int beforeX=u->r_CurrentTilePositionX,beforeY=u->r_CurrentTilePositionY;bool valid=false;
            if(Operational && Actor(id,out var a))
            {
                int target=u->r_AIState==207?u->r_AI_ContextTargetUnitId:u->r_AttackingUnitId;
                uint targetGlobal=u->r_AIState==207?u->r_AI_ContextTargetUnitGlobalId:u->N000001C2;
                var enemy=Enemy(target);valid=enemy.Global==targetGlobal && policy.Allows(a,enemy,Tick(),Enemy);
            }
            if(valid)return;
            // Synchronous per-unit native stop, no world-coordinate edits or tribe Stop.
            halt(manager,id);
            if(!Live(id,out u) || u->r_GlobalId!=global)throw new InvalidOperationException("Boar recycled during halt");
            if(!GamePathingManagerAPI.Instance.ClearUnitPathPlan(id))throw new InvalidOperationException("Boar packed path clear refused");
            u->r_AttackingUnitId=0;u->N000001C2=0;u->r_AI_ContextTargetUnitId=0;u->r_AI_ContextTargetUnitGlobalId=0;
            u->N00006BBD=0;u->r_AnimationTimer=0;u->Unknown2=0;
            u->N000001E6 &= 0xffffu; // only the audited reacquisition ushort +0x3ce
            u->r_AIState=0;
            if(u->r_GlobalId!=global || u->r_AttackingUnitId!=0 || u->N000001C2!=0 || u->r_AI_ContextTargetUnitId!=0 ||
                u->r_AI_ContextTargetUnitGlobalId!=0 || u->N00006BBD!=0 || u->r_AIState!=0 || u->r_AnimationTimer!=0 || u->Unknown2!=0 ||
                (u->N000001E6>>16)!=0 || u->r_PathPlanLength!=0 || u->r_CurrentPathPlanIndex!=0 || u->r_PathPlanStateBitFlags!=0 ||
                u->r_MovementSubstep!=8 || u->N0000012C!=0 || u->r_AIObjectiveState!=0 || (u->N000001A6>>16)!=0 ||
                u->r_CurrentTilePositionX!=beforeX || u->r_CurrentTilePositionY!=beforeY)
                throw new InvalidOperationException("Boar cancellation readback mismatch");
            foreach(byte value in GamePathingManagerAPI.Instance.GetUnitPathPlanBuffer(id))if(value!=0)throw new InvalidOperationException("Boar packed path readback mismatch");
            cancellations++;if(cancellations<=32)log.LogInfo("BOAR_CANCEL id="+id+" global="+global+" combat=0 pursuit=0 state=0 path=cleared");
            evidence.Unit("cancel",id,global,"key=boar target_readback=0 state_readback=0 path_length=0 cursor=0 flags=0 substep=8 packed_zero=true position_unchanged=true");
        }
        internal bool ConfirmDamage(int id,uint victimGlobal,int attacker,uint attackerGlobal,uint before,uint after)
        {
            if(!Operational || after>=before || !Actor(id,out var a) || a.Global!=victimGlobal)return false;
            var target=Enemy(attacker);if(target.Global!=attackerGlobal)return false;
            return policy.Alert(a,target,Tick(),true,false);
        }
        internal bool CaptureVictim(int id,out uint global,out uint health)
        {
            global=health=0;
            if(!Operational || !Actor(id,out var a) || !Live(id,out var u) || u->r_GlobalId!=a.Global)return false;
            global=a.Global;health=u->r_CurrentHealth;return true;
        }
        internal bool CaptureVictim(int id,out BoarPackPolicy.Actor actor,out uint health)
        {
            health=0;
            if(!Operational || !Actor(id,out actor) || !Live(id,out var u) || u->r_GlobalId!=actor.Global){actor=default;return false;}
            health=u->r_CurrentHealth;return true;
        }
        internal bool Outcome(BoarPackPolicy.Actor before,out uint health)
        {
            health=0;
            if(!Operational || !before.Valid || !GameUnitManagerAPI.Instance.IsValidId(before.Id) ||
               !GameUnitManagerAPI.Instance.TryGetUnitById(before.Id,out var u) || u==null || u->r_GlobalId!=before.Global)return false;
            int tribe=(int)(before.Pack>>32);uint packGlobal=(uint)before.Pack;
            if(!GameTribeManagerAPI.Instance.IsValidId(tribe) || !GameTribeManagerAPI.Instance.TryGetTribeById(tribe,out var group) || group==null || group->r_GlobalId!=packGlobal)return false;
            health=u->r_CurrentHealth;return true; // zero health/death state still alerts survivors
        }
        internal bool ConfirmDamage(BoarPackPolicy.Actor victim,int attacker,uint attackerGlobal,uint before,uint after)
        {
            if(!Operational || after>=before)return false;
            var target=Enemy(attacker);if(target.Global!=attackerGlobal)return false;
            return policy.Alert(victim,target,Tick(),true,false);
        }
        internal static uint SourceGlobal(int id)=>Enemy(id).Global;
        internal byte[] Save(){lock(sync)return policy.Save();}
        internal void Load(byte[] bytes){lock(sync)policy.Load(bytes);}
        internal void MetadataFailure(){lock(sync){metadataFault=true;policy.Clear();evidence.Line("fault","key=boar stage=load state=degraded reason=missing_or_corrupt_behavior_envelope");}}
        internal void Reset(){lock(sync){policy.Clear();metadataFault=false;}}
        public void Dispose(){if(disposed)return;lock(sync){disposed=true;policy.Clear();transaction.Dispose();region.Dispose();}}
    }
}
