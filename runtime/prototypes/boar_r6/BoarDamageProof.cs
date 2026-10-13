using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Collections;
using BepInEx.Logging;
using MonoMod.Cil;
using MonoMod.RuntimeDetour;
using SHCDESE.API;
using SHCDESE.EventAPI.Units;
using SHCDESE.Interop;
using RedBird.Core.Memory;
using SHCDESE.GameGlobals;

namespace LandscapeAnimals
{
    // Instrument the exact nongeneric SE producers at their original-call boundary.
    // Never detour R3EventHook<T>.Raise: reference-type generic bodies can share Mono code.
    // Captures are IL locals, so nesting, skipped originals and exceptions cannot leak a
    // thread-static damage context. Existing Pre/Post subscribers forward unchanged.
    internal sealed unsafe class BoarDamageProof : IDisposable
    {
        internal sealed class Capture
        {
            internal BoarPackPolicy.Actor Victim;
            internal uint Before,AttackerGlobal;
            internal int Attacker;
            internal ulong Epoch;
        }
        private sealed class Origin
        {internal uint ShotGlobal,SourceGlobal;internal int Source;}
        private readonly BoarNativeController controller;
        private readonly ManualLogSource log;
        private readonly AnimalEvidence evidence;
        private readonly List<ILHook> hooks=new List<ILHook>();
        private readonly Dictionary<int,Origin> shots=new Dictionary<int,Origin>();
        private readonly BoarDamageEpochs epochs=new BoarDamageEpochs();
        private readonly object sync=BoarNativeController.SimulationLock();
        private bool disposed,faulted;
        private int notes;
        internal bool Ready=>!disposed && !faulted;
        internal BoarDamageProof(BoarNativeController controller,ManualLogSource log,AnimalEvidence evidence)
        {
            this.controller=controller;this.log=log;this.evidence=evidence;
            Type unit=typeof(GameUnitManagerAPI).Assembly.GetType("SHCDESE.Detours.BulkUnitDetours",true);
            Type projectile=typeof(GameUnitManagerAPI).Assembly.GetType("SHCDESE.Detours.BulkProjectileDetours",true);
            try
            {
                lock(sync)
                {
                    Add(unit,"c_game_unit_takedamage_melee_hook_impl",ctx=>PatchDamage(ctx,false));
                    Add(unit,"c_game_unit_takedamage_projectile_hook_impl",ctx=>PatchDamage(ctx,true));
                    Add(projectile,"c_game_projectile_spawn_hook_impl",PatchSpawn);
                    foreach(var hook in hooks)hook.Apply();
                }
            }
            catch{Dispose();throw;}
        }
        private void Fault(Exception ex)
        {if(!faulted){faulted=true;log.LogError("BOAR_DAMAGE_PROOF_FAULT placement disabled; "+ex);}}
        private void Add(Type producer,string name,ILContext.Manipulator patch)
        {
            MethodInfo method=producer.GetMethod(name,BindingFlags.Public|BindingFlags.Static);
            if(method==null || method.ReturnType!=typeof(long))throw new MissingMethodException("Boar producer: "+name);
            hooks.Add(new ILHook(method,patch,new ILHookConfig{ManualApply=true}));
        }
        // MonoMod binds to installed Cecil0.10.4; official SE references0.11.4.
        // Use only the live ILContext's own metadata objects at startup, avoiding
        // a new primary Cecil reference or deploying/replacing either dependency.
        private static PropertyInfo Member(Type type,string name)
        {
            for(;type!=null;type=type.BaseType)
            {
                var member=type.GetProperty(name,BindingFlags.Public|BindingFlags.Instance|BindingFlags.DeclaredOnly);
                if(member!=null)return member; // Cecil hides base DeclaringType with a narrower property
            }
            return null;
        }
        private static object Get(object value,string property)
        {
            if(value==null)throw new ArgumentNullException(nameof(value));
            var member=Member(value.GetType(),property);
            if(member==null)throw new MissingMemberException(value.GetType().FullName,property);
            return member.GetValue(value,null); // a null instruction operand is valid metadata
        }
        private static string MethodName(object instruction)
        {var value=Get(instruction,"Operand");return value==null?null:Member(value.GetType(),"Name")?.GetValue(value,null) as string;}
        private static string DeclaringType(object instruction)
        {var value=Get(instruction,"Operand");var type=value==null?null:Member(value.GetType(),"DeclaringType")?.GetValue(value,null);return type==null?"":Get(type,"FullName") as string;}
        private static bool Raise(object i)=>MethodName(i)=="Raise" && DeclaringType(i).StartsWith("SHCDESE.EventAPI.R3EventHook`1",StringComparison.Ordinal);
        private static bool NativeInvoke(object i)=>MethodName(i)=="Invoke" && DeclaringType(i).StartsWith("SHCDESE.Detours.Bulk",StringComparison.Ordinal);
        private static object LoadedLocal(ILContext ctx,object i)
        {
            string op=Get(i,"OpCode").ToString();
            if(op=="ldloc" || op=="ldloc.s")return Get(i,"Operand");
            int index=op=="ldloc.0"?0:op=="ldloc.1"?1:op=="ldloc.2"?2:op=="ldloc.3"?3:-1;
            if(index<0)throw new InvalidOperationException("Unexpected Pre local load");return ((IList)Get(Get(ctx,"Body"),"Variables"))[index];
        }
        private static object Import(ILContext ctx,Type type)=>ctx.GetType().GetMethod("Import",new[]{typeof(Type)}).Invoke(ctx,new object[]{type});
        private static void Emit(ILCursor cursor,object metadataAssemblyValue,string opcode,object operand=null)
        {
            var assembly=metadataAssemblyValue.GetType().Assembly;
            var op=assembly.GetType("Mono.Cecil.Cil.OpCodes",true).GetField(opcode,BindingFlags.Public|BindingFlags.Static).GetValue(null);
            foreach(var method in typeof(ILCursor).GetMethods())
            {
                if(method.Name!="Emit")continue;var p=method.GetParameters();
                if(p.Length!=(operand==null?1:2) || p[0].ParameterType!=op.GetType() || (operand!=null && !p[1].ParameterType.IsInstanceOfType(operand)))continue;
                method.Invoke(cursor,operand==null?new[]{op}:new[]{op,operand});return;
            }
            throw new MissingMethodException("ILCursor.Emit "+opcode);
        }
        private void PatchDamage(ILContext ctx,bool projectile)
        {
            var instructions=(IList)Get(Get(ctx,"Body"),"Instructions");object preRaise=null,native=null;
            int raises=0,invokes=0;
            foreach(object i in instructions)
            {if(Get(i,"Operand")==null)continue;if(Raise(i)){raises++;if(preRaise==null)preRaise=i;}if(NativeInvoke(i)){invokes++;native=i;}}
            if(preRaise==null)throw new InvalidOperationException("Missing Pre raise");
            object pre=LoadedLocal(ctx,Get(preRaise,"Previous"));
            Type expected=projectile?typeof(UnitTakeDamageByProjectileEventArgs):typeof(UnitTakeDamageByMeleeEventArgs);
            if((string)Get(Get(pre,"VariableType"),"FullName")!=expected.FullName)throw new InvalidOperationException("Wrong damage Pre type");
            if(raises!=2 || invokes!=1)throw new InvalidOperationException("Unreviewed SE damage producer shape");
            object type=Import(ctx,typeof(Capture));var variableType=type.GetType().Assembly.GetType("Mono.Cecil.Cil.VariableDefinition",true);
            object capture=Activator.CreateInstance(variableType,new[]{type});((IList)Get(Get(ctx,"Body"),"Variables")).Add(capture);
            Get(ctx,"Body").GetType().GetProperty("InitLocals").SetValue(Get(ctx,"Body"),true,null);
            var cursor=new ILCursor(ctx);cursor.Index=instructions.IndexOf(preRaise)+1;Emit(cursor,pre,"Ldarg_0");Emit(cursor,pre,"Ldloc",pre);
            if(projectile)cursor.EmitDelegate<Func<NativePointer<GameUnitManager>,object,Capture>>((manager,args)=>BeforeProjectile((IntPtr)manager.Pointer,(UnitTakeDamageByProjectileEventArgs)args));
            else cursor.EmitDelegate<Func<NativePointer<GameUnitManager>,object,Capture>>((manager,args)=>BeforeMelee((IntPtr)manager.Pointer,(UnitTakeDamageByMeleeEventArgs)args));
            Emit(cursor,capture,"Stloc",capture);cursor.Index=instructions.IndexOf(native)+1;
            // The native Int64 return stays on the stack; our void callback consumes
            // only the added Capture local and runs before all Post callbacks.
            Emit(cursor,capture,"Ldloc",capture);cursor.EmitDelegate<Action<Capture>>(AfterDamage);
        }
        private void PatchSpawn(ILContext ctx)
        {
            var instructions=(IList)Get(Get(ctx,"Body"),"Instructions");int invokes=0;object native=null;
            foreach(object i in instructions)if(Get(i,"Operand")!=null && NativeInvoke(i)){invokes++;native=i;}
            if(invokes!=1)throw new InvalidOperationException("Unreviewed projectile spawn producer");
            var cursor=new ILCursor(ctx);
            cursor.Index=instructions.IndexOf(native)+1;
            Emit(cursor,Import(ctx,typeof(object)),"Dup");Emit(cursor,Import(ctx,typeof(object)),"Ldarg_0");
            cursor.EmitDelegate<Action<long,NativePointer<GameProjectile>>>((result,manager)=>AfterSpawn(result,(IntPtr)manager.Pointer));
        }
        private Capture SnapshotVictim(int victim)
        {
            if(!controller.CaptureVictim(victim,out BoarPackPolicy.Actor actor,out uint health))return null;
            ulong epoch=epochs.Begin(victim,actor.Global); // even unknown attackers invalidate an overlapping proof
            return new Capture{Victim=actor,Before=health,Epoch=epoch};
        }
        private Capture Snapshot(int victim,int attacker)
        {
            var capture=SnapshotVictim(victim);if(capture==null)return null;
            uint source=BoarNativeController.SourceGlobal(attacker);
            if(source==0)return null;
            capture.Attacker=attacker;capture.AttackerGlobal=source;return capture;
        }
        private Capture BeforeMelee(IntPtr manager,UnitTakeDamageByMeleeEventArgs args)
        {
            lock(sync)
            {
            if(!Ready || !controller.MatchesManager(manager) || args.SkipOriginalFunction)return null;
            try{return Snapshot(args.DamagedUnitId,args.AttackingUnitId);}catch(Exception ex){Fault(ex);return null;}
            }
        }
        private Capture BeforeProjectile(IntPtr manager,UnitTakeDamageByProjectileEventArgs args)
        {
            lock(sync)
            {
            if(!Ready || !controller.MatchesManager(manager) || args.SkipOriginalFunction)return null;
            try
            {
                var capture=SnapshotVictim(args.AttackedUnitId);if(capture==null)return null;
                if(args.ProjectileId<25 || args.ProjectileId>=6000 || !GameProjectileManagerAPI.Instance.TryGetProjectileById(args.ProjectileId,out GameProjectile* p) || p==null ||
                    p->r_GlobalId==0 || !shots.TryGetValue(args.ProjectileId,out var origin) || origin.ShotGlobal!=p->r_GlobalId || origin.Source!=p->r_SourceUnitId ||
                    origin.SourceGlobal!=BoarNativeController.SourceGlobal(origin.Source))return null;
                capture.Attacker=origin.Source;capture.AttackerGlobal=origin.SourceGlobal;return capture;
            }
            catch(Exception ex){Fault(ex);return null;}
            }
        }
        private void AfterDamage(Capture capture)
        {
            lock(sync)
            {
            if(!Ready || capture==null)return;
            if(!epochs.Current(capture.Victim.Id,capture.Victim.Global,capture.Epoch)){evidence.Count("boar_damage_interference");return;}
            try
            {
                if(controller.Outcome(capture.Victim,out uint after) && controller.ConfirmDamage(capture.Victim,capture.Attacker,capture.AttackerGlobal,capture.Before,after))
                {
                    evidence.Unit("damage",capture.Victim.Id,capture.Victim.Global,"key=boar attacker="+capture.Attacker+" attacker_global="+capture.AttackerGlobal+" before="+capture.Before+" after="+after+" pack="+capture.Victim.Pack);
                    if(notes++<32)log.LogInfo("BOAR_PACK_DAMAGE victim="+capture.Victim.Id+" global="+capture.Victim.Global+" attacker="+capture.Attacker+" before="+capture.Before+" after="+after);
                }
            }
            catch(Exception ex){Fault(ex);}
            }
        }
        private void AfterSpawn(long result,IntPtr manager)
        {
            lock(sync)
            {
            if(!Ready || manager==IntPtr.Zero || result<25 || result>=6000)return;
            try
            {
                if(manager!=(IntPtr)GameGlobalsManager.Instance.GameProjectilesManagerVA)return;
                int id=(int)result;
                if(!GameProjectileManagerAPI.Instance.TryGetProjectileById(id,out GameProjectile* p) || p==null || p->r_GlobalId==0)return;
                uint global=BoarNativeController.SourceGlobal(p->r_SourceUnitId);
                if(global!=0)shots[id]=new Origin{ShotGlobal=p->r_GlobalId,Source=p->r_SourceUnitId,SourceGlobal=global};
                else shots.Remove(id);
            }
            catch(Exception ex){Fault(ex);}
            }
        }
        internal void Reset(){lock(sync){shots.Clear();epochs.Clear();}}
        internal byte[] Save()
        {
            lock(sync)using(var stream=new MemoryStream())using(var writer=new BinaryWriter(stream))
            {writer.Write("BoarShotOrigins/2");writer.Write(shots.Count);foreach(var pair in shots){writer.Write(pair.Key);writer.Write(pair.Value.ShotGlobal);writer.Write(pair.Value.Source);writer.Write(pair.Value.SourceGlobal);}writer.Flush();return stream.ToArray();}
        }
        internal void Load(byte[] bytes)
        {
            var pending=new Dictionary<int,Origin>();if(bytes==null || bytes.Length>1024*1024)throw new InvalidDataException("Boar shot metadata size");
            using(var stream=new MemoryStream(bytes,false))using(var reader=new BinaryReader(stream))
            {
                if(reader.ReadString()!="BoarShotOrigins/2")throw new InvalidDataException("Boar shot schema");
                int count=reader.ReadInt32();if(count<0 || count>5975)throw new InvalidDataException("Boar shot count");
                for(int i=0;i<count;i++){int slot=reader.ReadInt32();var origin=new Origin{ShotGlobal=reader.ReadUInt32(),Source=reader.ReadInt32(),SourceGlobal=reader.ReadUInt32()};if(slot<25 || slot>=6000 || origin.ShotGlobal==0 || origin.Source<=0 || origin.Source>=10000 || origin.SourceGlobal==0 || pending.ContainsKey(slot))throw new InvalidDataException("Boar shot identity");pending.Add(slot,origin);}
                if(stream.Position!=stream.Length)throw new InvalidDataException("Boar shot trailing bytes");
            }
            lock(sync){shots.Clear();foreach(var pair in pending)shots.Add(pair.Key,pair.Value);}
        }
        public void Dispose(){if(disposed)return;lock(sync){disposed=true;for(int i=hooks.Count-1;i>=0;i--)hooks[i].Dispose();hooks.Clear();shots.Clear();}}
    }
}
