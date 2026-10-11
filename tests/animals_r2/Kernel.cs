using System;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using LandscapeAnimals;

static class Kernel
{
    static int checks;
    static void Check(bool ok, string message) { if (!ok) throw new Exception(message); checks++; Console.WriteLine("PASS " + message); }
    static void Reject(Action action, string message)
    { try { action(); } catch (Exception ex) when (ex is ArgumentException || ex is InvalidDataException || ex is EndOfStreamException || ex is InvalidOperationException) { Check(true, message); return; } throw new Exception("Accepted " + message); }
    static void Main()
    {
        var map = new AnimalRecords(52, 95);
        var first = map.Place(1001, 52, true);
        var native = map.Place(1002, 52, false);
        Check(map.Place(1001, 52, false).Greek && !map.Place(1002, 52, true).Greek, "placement style immutable across later selector/capture changes");
        Check(first.Variant != map.Place(1003, 52, true).Variant, "deer/stag both occur before reuse; desert does not consume Greek bag");
        map.Place(1003, 52, true);
        Check(first.Variant == map.Place(1004, 52, true).Variant, "duplicate create notification does not consume variant");
        Reject(() => map.Place(1001, 95, true), "global-ID carrier collision");
        Check(!map.TryGet(1001, 95, out _) && !map.TryGet(2001, 52, out _), "wrong type and recycled native slot/new global cannot inherit Greek style");
        Check(map.Place(1005, 95, true).Variant == 0, "wolf carrier has one visual variant");
        Reject(() => map.Place(0, 52, true), "zero identity");
        Reject(() => map.Place(1008, 90, true), "unrelated wildlife/dogs excluded");
        Reject(() => new AnimalRecords(52,95,95), "bear carrier collision");
        Reject(() => map.Place(9001,52,true,2), "boar variant forbidden on deer carrier");
        Check(map.Place(9002,45,true).Greek, "bear metadata retained separately from native lion");
        Reject(() => map.Place(9003,45,true,1), "invalid bear variant");
        var saved = map.Save(); var loaded = new AnimalRecords(52, 95); loaded.Load(saved);
        Check(saved.SequenceEqual(loaded.Save()), "deterministic metadata round-trip");
        Check(map.Place(1006, 52, true).Variant == loaded.Place(1006, 52, true).Variant, "variant pool continuation after reload");
        var before = loaded.Save();
        Reject(() => loaded.Load(saved.Take(saved.Length - 1).ToArray()), "truncated metadata");
        Check(before.SequenceEqual(loaded.Save()), "failed parse leaves no partial animal map");
        Reject(() => loaded.Load(saved.Concat(new byte[]{1}).ToArray()), "trailing metadata");
        Reject(() => new AnimalRecords(52, 90).Load(saved), "carrier migration requires an explicit schema migration");
        loaded.Remove(1001); Check(!loaded.TryGet(1001, 52, out _) && loaded.TryGet(1002, 52, out _), "deleting an animal preserves neighbours");
        loaded.Clear(); Check(loaded.Count == 0 && !loaded.TryGet(1002, 52, out _), "map unload/reset cannot leak animal styles");
        Check(!AnimalPlacementScope.TryGet(out _), "no automatic Greek styling outside placement");
        using (new AnimalPlacementScope(true, true))
        {
            Check(AnimalPlacementScope.TryGet(out bool greek) && greek, "outer scope includes native/mirrored creation");
            using (new AnimalPlacementScope(false, false)) Check(!AnimalPlacementScope.TryGet(out _), "ineligible nested placement cannot inherit a style");
            Check(AnimalPlacementScope.TryGet(out greek) && greek, "nested scope restores caller");
            Check(Task.Run(() => !AnimalPlacementScope.TryGet(out _)).GetAwaiter().GetResult(), "placement scope isolated from simulation/other threads");
        }
        try { using (new AnimalPlacementScope(true, true)) throw new IOException("failed native placement"); } catch (IOException) { }
        Check(!AnimalPlacementScope.TryGet(out _), "native exception unwinds scope");
        var table = new AnimalFrameTable();
        string row = "52\t91\t1\t0\t0\tdeer.png\t0\t0\t80\t90\t0.5\t0.3";
        table.Load(AnimalFrameTable.Header + "\n" + row);
        Check(table.TryGet(52,91,1,false,0,out var frame) && frame.Width == 80 && frame.PivotY == .3f, "exact 1-based native frame, crop and anchor");
        Check(!table.TryGet(52,91,2,false,0,out _) && !table.TryGet(52,91,1,true,0,out _) && !table.TryGet(52,91,1,false,1,out _) && !table.TryGet(95,222,1,false,0,out _), "unknown image/alt/stag/wolf never guesses an idle or another bank");
        foreach (string bad in new[]{row.Replace("deer.png","../deer.png"),row.Replace("deer.png","C:\\deer.png"),row.Replace("\t80\t90", "\t0\t90"),row.Replace("0.5\t0.3","NaN\t0.3"),row+"\n"+row})
            Reject(() => table.Load(AnimalFrameTable.Header + "\n" + bad), "unsafe/corrupt frame table");
        Check(table.Count == 1 && table.TryGet(52,91,1,false,0,out _), "invalid frame table preserves previous valid table transactionally");
        Console.WriteLine("ANIMAL_KERNEL_OK " + checks + "; no game/Unity/native library loaded");
    }
}
