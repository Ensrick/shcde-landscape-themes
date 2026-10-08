using BepInEx.Logging;
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.Linq;

namespace LandscapeThemes
{
    // Aggregate evidence only. No native memory reads, file writes or per-tile log output.
    // Instrumentation must not break forwarding if a logging sink fails.
    internal static class RuntimeDiagnostics
    {
        private static readonly object gate = new object();
        private static readonly Dictionary<string,long> counts = new Dictionary<string,long>(StringComparer.Ordinal);
        private static readonly Stopwatch clock = Stopwatch.StartNew();
        private static ManualLogSource log;
        private static bool enabled;
        private static string session, lastSnapshot;
        private static long sequence;
        private static double lastTick = double.NegativeInfinity;
        internal static void Configure(ManualLogSource logger, bool active)
        {
            lock (gate)
            {
                log=logger; enabled=active; counts.Clear(); sequence=0;
                session=Guid.NewGuid().ToString("N"); lastSnapshot=null; lastTick=double.NegativeInfinity;
            }
        }
        internal static void Count(string key, long amount=1)
        {
            lock (gate)
            {
                if (!enabled || amount<=0) return;
                counts.TryGetValue(key,out long current);
                counts[key]=current>long.MaxValue-amount ? long.MaxValue : current+amount;
            }
        }
        internal static void Event(string stage,string state,string details="")
        {
            lock (gate) Write(stage,state,details);
        }
        private static void Write(string stage,string state,string details)
        {
            if (log==null) return;
            try
            {
                log.LogInfo("LPD session="+session+" seq="+(++sequence).ToString(CultureInfo.InvariantCulture)+
                    " stage="+stage+" state="+state+(details.Length==0 ? "" : " "+details));
            }
            catch { /* diagnostics cannot alter native execution or rendering */ }
        }
        internal static void Tick(string selected,int records,int revision,int epoch,bool loading,bool artLoaded) =>
            TickAt(clock.Elapsed.TotalSeconds,selected,records,revision,epoch,loading,artLoaded);
        internal static void TickAt(double seconds,string selected,int records,int revision,int epoch,bool loading,bool artLoaded)
        {
            lock (gate)
            {
                if (!enabled || seconds-lastTick<5) return;
                lastTick=seconds;
                string body="selected="+selected+" records="+records+" revision="+revision+" epoch="+epoch+
                    " loading="+(loading?1:0)+" art_loaded="+(artLoaded?1:0)+
                    string.Concat(counts.OrderBy(p=>p.Key,StringComparer.Ordinal).Select(p=>" "+p.Key+"="+p.Value.ToString(CultureInfo.InvariantCulture)));
                if (body==lastSnapshot) return;
                lastSnapshot=body; Write("snapshot","observed",body);
            }
        }
    }
}
