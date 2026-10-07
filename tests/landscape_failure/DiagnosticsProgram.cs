using System;
using System.Linq;
using System.Threading.Tasks;
using BepInEx.Logging;
using LandscapeThemes;
static class DiagnosticsProgram {
    static int passed;
    static ManualLogSource Fresh(bool enabled=true) { var log=new ManualLogSource();RuntimeDiagnostics.Configure(log,enabled);return log; }
    static void Check(bool value,string name) { if(!value) throw new Exception(name);passed++;Console.WriteLine("PASS "+name); }
    static void Tick(double t=0)=>RuntimeDiagnostics.TickAt(t,"desert",0,0,0,false,false);
    static int Main() {
        var log=Fresh();RuntimeDiagnostics.Count("brush_enter");Tick();
        Check(log.Messages.Single().Contains("brush_enter=1")&&log.Messages[0].Contains("art_loaded=0"),"snapshot reports counter and art readiness independently");
        RuntimeDiagnostics.Count("brush_enter");Tick(4.999);
        Check(log.Messages.Count==1,"aggregate log frequency bounded to five seconds");
        Tick(5);Tick(10);
        Check(log.Messages.Count==2&&log.Messages[1].Contains("brush_enter=2"),"changed counters publish; unchanged snapshots stay quiet");
        log=Fresh(false);RuntimeDiagnostics.Count("brush_enter");Tick();RuntimeDiagnostics.Event("art","failed");
        Check(log.Messages.Count==1&&log.Messages[0].Contains("state=failed"),"disabled high-frequency telemetry retains critical health events");
        log=Fresh();Parallel.For(0,10000,_=>RuntimeDiagnostics.Count("record_ground"));Tick();
        Check(log.Messages.Single().Contains("record_ground=10000"),"concurrent callbacks retain exact aggregate totals");
        log=Fresh();RuntimeDiagnostics.Count("record_ground",long.MaxValue);RuntimeDiagnostics.Count("record_ground");Tick();
        Check(log.Messages.Single().Contains("record_ground="+long.MaxValue),"counter overflow saturates instead of wrapping");
        log=Fresh();log.ThrowOnInfo=true;RuntimeDiagnostics.Event("art","failed");Tick();
        Check(true,"failed log sink does not escape diagnostics into native execution");
        Console.WriteLine("RESULT diagnostics passed="+passed);return 0;
    }
}
