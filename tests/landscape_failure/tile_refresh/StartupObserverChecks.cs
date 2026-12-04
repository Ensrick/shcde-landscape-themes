using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using LandscapeThemes;
using RedBird.Core.Memory;

namespace RedBird.Abstractions.Hooks {public sealed class HookTarget {public static HookTarget FromRva(int r)=>new();}}
namespace RedBird.Abstractions.Hooks.Transaction {public enum TransactionFailureMode {RollbackAndThrow}}
namespace RedBird.Backends.NativeX64 {public sealed class NativeDetourOptions {public bool SuspendThreadsDuringPatch;}public sealed class NativeDetourBackend {public NativeDetourBackend(NativeDetourOptions o){}}}
namespace RedBird.X64.Assembly {public sealed class BoundaryMarker{}}
namespace RedBird.X64.Hooks {public sealed class X64InlineHook{}}
namespace RedBird.X64.Hooks.Context {
 public struct X64SmartCPUContext {public ulong R13,R12,RBP;}
 public delegate void ContextHookDelegate(NativePointer<X64SmartCPUContext> c);
 public enum X64SmartCPUContextRegs{All}public enum CallbackErrorMode{LogAndContinue}
 public sealed class ContextHookOptions {public X64SmartCPUContextRegs Registers;public CallbackErrorMode ErrorMode;}
}
namespace RedBird.X64.Hooks.Transaction {
 public sealed class DetourHandle<T> where T:Delegate {public T Original;public bool IsInstalled=>NativeObserverFixture.Active!=0;}
 public sealed class HookHandle<T> {public bool IsInstalled=>NativeObserverFixture.Active!=0;}
 public sealed class HookTransactionOptions {public RedBird.Abstractions.Hooks.Transaction.TransactionFailureMode FailureMode;public object Backend;public bool OwnsHooks;}
 public sealed class CommitResult {public bool IsCompleteSuccess=true;}
 public sealed class HookTransaction:IDisposable {
  private int added;
  public HookTransaction(object region,object logger,HookTransactionOptions options){Probe.Hit("native-transaction");}
  public void AddDetour<T>(DetourHandle<T> handle,RedBird.Abstractions.Hooks.HookTarget target,T callback) where T:Delegate {
   added++;NativeObserverFixture.DetourAdds++;handle.Original=(T)Delegate.CreateDelegate(typeof(T),typeof(NativeObserverFixture).GetMethod("NativeRefresh"));NativeObserverFixture.Callback=callback;Probe.Hit("native-add-refresh");
  }
  public void AddContextHook(HookHandle<RedBird.X64.Hooks.X64InlineHook> h,RedBird.Abstractions.Hooks.HookTarget t,RedBird.X64.Hooks.Context.ContextHookDelegate d,RedBird.X64.Hooks.Context.ContextHookOptions o){added++;NativeObserverFixture.ZeroAdds++;Probe.Hit("native-add-zero");}
  public CommitResult Commit(){NativeObserverFixture.Active=added;Probe.Hit("native-commit");return new();}
  public void Dispose(){NativeObserverFixture.DisposeCalls++;if(NativeObserverFixture.FailDispose)throw Probe.CleanupError;NativeObserverFixture.Active=0;}
 }
}
public static class NativeObserverFixture {
 public static int Active,DisposeCalls,RefreshCalls,DetourAdds,ZeroAdds;public static bool FailDispose;public static Delegate Callback;public static Action BeforeNativeRefresh;
 public static void NativeRefresh(IntPtr p,int y,int id){BeforeNativeRefresh?.Invoke();RefreshCalls++;}
}
public static class NativeObserverProbe {
 public sealed class Row {public string Name;public bool Passed;public int ActiveNativeBoundaryHooks,RetainedRoots;}
 public sealed class Result {public bool Passed;public bool NativeGuardExecuted=false,NativeDetourExecuted=false,GameExecuted=false;public string Scope="Actual production acquisition/activation/Dispose/callback bodies with two explicitly pinned test-only native-guard substitutions and controlled transaction backend.";public List<Row> Rows=new();}
 private static readonly BindingFlags F=BindingFlags.NonPublic|BindingFlags.Public|BindingFlags.Static;
 private static IList Roots=>(IList)typeof(ThemeRuntime).GetField("failedParts",F).GetValue(null);
 private static bool Contains(Exception e,Exception wanted){if(Object.ReferenceEquals(e,wanted))return true;if(e is AggregateException a)foreach(var inner in a.InnerExceptions)if(Contains(inner,wanted))return true;return e.InnerException!=null&&Contains(e.InnerException,wanted);}
 private static void Reset(){Probe.Failure=null;Probe.Errors.Clear();NativeObserverFixture.Active=NativeObserverFixture.DisposeCalls=NativeObserverFixture.RefreshCalls=0;NativeObserverFixture.FailDispose=false;NativeObserverFixture.Callback=null;Roots.Clear();RuntimeDiagnostics.Counts.Clear();}
 public static Result Run(){var result=new Result();Action<string,bool> check=(name,ok)=>result.Rows.Add(new(){Name=name,Passed=ok,ActiveNativeBoundaryHooks=NativeObserverFixture.Active,RetainedRoots=Roots.Count});
  foreach(string point in new[]{"native-transaction","native-add-refresh","native-add-zero","native-commit"}){
   Reset();Probe.Failure=point;Exception error=null;try{new TerrainPlacementObserver(new(),null,new());}catch(Exception e){error=e;}
   check(point+" rollback preserves original and removes owned boundary hooks",Object.ReferenceEquals(error,Probe.StartupError)&&NativeObserverFixture.Active==0);
  }
  Reset();Probe.Failure="native-commit";NativeObserverFixture.FailDispose=true;Exception combined=null;try{new TerrainPlacementObserver(new(),null,new());}catch(Exception e){combined=e;}
  check("failed native rollback preserves original plus cleanup error identities",Contains(combined,Probe.StartupError)&&Contains(combined,Probe.CleanupError));
  check("failed native rollback retains owner/delegate/transaction roots",Roots.Count==1&&NativeObserverFixture.Active==2&&NativeObserverFixture.Callback!=null);
  NativeObserverFixture.Callback.DynamicInvoke(IntPtr.Zero,1,1);check("faulted retained refresh forwards once without palette observation",NativeObserverFixture.RefreshCalls==1&&!RuntimeDiagnostics.Counts.ContainsKey("native_refresh"));
  NativeObserverFixture.FailDispose=false;var retained=Roots.Count>0?Roots[0] as IDisposable:null;retained?.Dispose();check("explicit retry releases retained native boundary transaction",retained!=null&&Roots.Count==0&&NativeObserverFixture.Active==0);
  Reset();var installed=new TerrainPlacementObserver(new(),null,new());NativeObserverFixture.FailDispose=true;Exception close=null;try{installed.Dispose();}catch(Exception e){close=e;}
  check("normal shutdown detach failure remains rooted and visible",Object.ReferenceEquals(close,Probe.CleanupError)&&Roots.Count==1&&NativeObserverFixture.Active==2);
  NativeObserverFixture.Callback.DynamicInvoke(IntPtr.Zero,1,1);check("normal shutdown failed detach also remains native-forwarding",NativeObserverFixture.RefreshCalls==1&&!RuntimeDiagnostics.Counts.ContainsKey("native_refresh"));
  NativeObserverFixture.FailDispose=false;installed.Dispose();check("shutdown retry completes pending native boundary release",Roots.Count==0&&NativeObserverFixture.Active==0);
  result.Passed=true;foreach(var row in result.Rows)result.Passed&=row.Passed;Reset();return result;
 }
}
