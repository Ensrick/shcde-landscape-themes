using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Security.Cryptography;
using BepInEx.Logging;
using SHCDESE.API;

namespace LandscapeAnimals
{
    // Bounded per-identity evidence, separate from gameplay decisions.
    internal sealed class AnimalEvidence
    {
        private readonly ManualLogSource log;
        private readonly string level,version,hash;
        private readonly Dictionary<string,int> samples=new Dictionary<string,int>();
        private readonly Dictionary<string,long> counts=new Dictionary<string,long>();
        private long nextSummary;
        internal AnimalEvidence(ManualLogSource logger,string mode)
        {
            log=logger;level=mode;
            if(level!="Summary" && level!="PerUnit" && level!="Trace")throw new ArgumentException("StatEvidence must be Summary, PerUnit or Trace");
            var assembly=typeof(AnimalEvidence).Assembly;
            version=assembly.GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion ?? assembly.GetName().Version.ToString();
            using(var algorithm=SHA256.Create())using(var stream=File.OpenRead(assembly.Location))hash=BitConverter.ToString(algorithm.ComputeHash(stream)).Replace("-","").ToLowerInvariant();
        }
        internal void Line(string kind,string details)
        {
            long tick=-1;try{tick=GameTimeManagerAPI.Instance.GetElapsedMapTicks();}catch{ /* diagnostic must not throw through a native callback */ }
            log.LogInfo("BZSTAT schema=1 kind="+kind+" plugin=LandscapeAnimals version="+version+" dll_sha256="+hash+
                " tick="+tick+" utc="+DateTime.UtcNow.ToString("o",CultureInfo.InvariantCulture)+" "+details);
        }
        internal void Count(string name){counts.TryGetValue(name,out long old);counts[name]=old+1;}
        internal void Unit(string stage,int id,uint global,string details)
        {
            Count(stage);if(level=="Summary")return;
            string key=stage+":"+id+":"+global;
            if(!samples.TryGetValue(key,out int count) && samples.Count>=60000){Count("identity_cap");if(counts["identity_cap"]==1)Line("summary","key=animals capped=true reason=identity_stream_cap limit=60000");return;}
            int limit=level=="Trace"?64:8;samples[key]=Math.Min(count+1,limit+1);
            string unitKey=details.StartsWith("key=boar ",StringComparison.Ordinal)?"boar":"animals";
            if(unitKey=="boar")details=details.Substring("key=boar ".Length);
            if(count<limit)Line("sight","key="+unitKey+" stage="+stage+" id="+id+" global="+global+" "+details);
            else if(count==limit)Line("summary","key=animals stage="+stage+" id="+id+" global="+global+" capped=true limit="+limit);
        }
        internal void Profile(string source,int frames)
        {
            Line("registry","key=animals writer=AnimalRuntime fields=palette,variant,sprite,material,r_MaxHealth,r_CurrentHealth,r_CurrentSpeed hook=place,draw,scan formula=R5_defaults_preserved composition=explicit_custom_configs_win source="+source);
            Line("registry","key=boar writer=BoarNativeController fields=r_AIState,targets,path,timer,reacquisition hook=195170,197b20,190780,181240,156dc0 formula=verified_contact_or_HP_loss_then_same_pack composition=exclusive_native_entries source="+source);
            Line("profile","key=animals source="+source+" art_frames="+frames+" ppu=80 tone=R5 sat=1.10 contrast=1.06 native_hyena_hp="+GameUnitManagerAPI.Instance.GetDefaultHealth((SHCDESE.Interop.eChimps)87));
            Line("profile","key=boar source="+source+" carrier=87 variant=2 editor_slot=camel trigger=native_close_melee_or_actual_damage pack_identity=tribe_slot_and_global lease_ticks=400 leash_tiles=8");
        }
        internal void Poll(bool faulted)
        {
            long tick=GameTimeManagerAPI.Instance.GetElapsedMapTicks();if(tick<nextSummary && tick>=nextSummary-400)return;
            nextSummary=tick+400;
            foreach(var item in counts)Line("counter","key=animals reason="+item.Key+" count="+item.Value+" state="+(faulted?"faulted":"active"));
            Line("summary","key=animals tracked_streams="+samples.Count+" state="+(faulted?"faulted":"active"));
        }
        internal void Reset(){samples.Clear();counts.Clear();nextSummary=0;}
    }
}
