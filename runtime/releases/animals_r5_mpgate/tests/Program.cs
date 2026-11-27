using System;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;

namespace LandscapeAnimals
{
    // FWP-U-36a offline regression for the production AnimalSessionGate (compiled unchanged).
    // Boundary: FakeTables stands in for GameUnitManagerAPI's four Hyena table calls; the network
    // predicate is a plain bool here. These cases cannot prove the live Director/lobby flags, native
    // table addresses or peer determinism; those need a two-peer session.
    internal static class Program
    {
        private static int pass, fail;

        private sealed class FakeTables : IHyenaTables
        {
            internal int Health = AnimalSessionGate.NativeHealth;
            internal readonly Dictionary<int, int> Melee = new Dictionary<int, int>();
            internal int Sets;
            public int GetDefaultHealth() => Health;
            public void SetDefaultHealth(int value) { Health = value; Sets++; }
            public int GetMelee(int target) => Melee.TryGetValue(target, out int v) ? v : 0;
            public void SetMelee(int target, int value) { Melee[target] = value; Sets++; }
        }

        private static readonly KeyValuePair<int, int>[] Baselines =
        {
            new KeyValuePair<int, int>(0, 100), new KeyValuePair<int, int>(22, 100), new KeyValuePair<int, int>(25, 1000),
            new KeyValuePair<int, int>(-1, 100), new KeyValuePair<int, int>(90, 100), new KeyValuePair<int, int>(30, 0),
        };

        private static FakeTables Native()
        {
            var t = new FakeTables();
            foreach (var e in Baselines) t.Melee[e.Key] = e.Value;
            return t;
        }

        private static void Check(bool condition, string name)
        {
            if (condition) pass++; else { fail++; Console.WriteLine("FAIL " + name); }
        }

        private static int Main()
        {
            // 1. Baseline filter keeps 0..89 with positive baselines only (0.2.3.1 rule).
            var gate = new AnimalSessionGate(Baselines);
            Check(gate.MeleeEntries == 3, "filter keeps exactly three entries");
            Check(!gate.SinglePlayerConfirmed && gate.Mode == AnimalGateMode.Unknown, "new gate is closed");

            // 2. Multiplayer first: no table write at all, no projectile override.
            var t = Native();
            var r = gate.Scan(true, true, t);
            Check(t.Sets == 0, "multiplayer scan writes nothing");
            Check(!r.BalanceAllowed && r.Mode == AnimalGateMode.Multiplayer && r.ModeChanged, "multiplayer blocks balance");
            Check(!gate.SinglePlayerConfirmed, "multiplayer keeps projectile override off");
            for (int i = 0; i < 100; i++) gate.Scan(true, true, t);
            Check(t.Sets == 0 && t.Health == 12000 && t.Melee[22] == 100, "100 multiplayer scans leave native tables");

            // 3. Singleplayer applies exactly the 0.2.3.1 values and confirms singleplayer.
            gate = new AnimalSessionGate(Baselines); t = Native();
            r = gate.Scan(false, true, t);
            Check(r.BalanceAllowed && gate.SinglePlayerConfirmed, "singleplayer allows balance and projectile override");
            Check(t.Health == 5000 && t.Melee[0] == 50 && t.Melee[22] == 50 && t.Melee[25] == 500, "singleplayer applies 5000 HP and half melee");
            Check(t.Melee[-1] == 100 && t.Melee[90] == 100 && t.Melee[30] == 0, "out-of-range and zero baselines untouched");
            Check(r.AppliedHealth == 1 && r.AppliedMelee == 3 && gate.OwnsHealth && gate.OwnedMelee == 3, "ledger owns the four writes");
            int sets = t.Sets;
            gate.Scan(false, true, t);
            Check(t.Sets == sets, "repeated singleplayer scan does not rewrite");

            // 4. Entering multiplayer (lobby) after singleplayer restores the native tables.
            r = gate.Scan(true, true, t);
            Check(t.Health == 12000 && t.Melee[0] == 100 && t.Melee[22] == 100 && t.Melee[25] == 1000, "multiplayer restores native tables");
            Check(r.RestoredHealth == 1 && r.RestoredMelee == 3 && !gate.OwnsHealth && gate.OwnedMelee == 0, "ownership released");
            Check(!gate.SinglePlayerConfirmed && !r.BalanceAllowed, "projectile override off after restore");
            sets = t.Sets; gate.Scan(true, true, t);
            Check(t.Sets == sets, "second multiplayer scan is idempotent");

            // 5. A foreign writer that changed an owned entry keeps its value.
            gate = new AnimalSessionGate(Baselines); t = Native();
            gate.Scan(false, true, t);
            t.Health = 7777; t.Melee[22] = 33;
            r = gate.Scan(true, true, t);
            Check(t.Health == 7777 && t.Melee[22] == 33, "foreign values survive the restore");
            Check(t.Melee[0] == 100 && t.Melee[25] == 1000 && r.RestoredHealth == 0 && r.RestoredMelee == 2, "own values restored");
            Check(!gate.OwnsHealth && gate.OwnedMelee == 0, "ownership dropped for foreign-changed entries");

            // 6. A foreign custom value present before the first scan is never touched.
            gate = new AnimalSessionGate(Baselines); t = Native(); t.Health = 9000; t.Melee[25] = 400;
            gate.Scan(false, true, t); gate.Scan(true, true, t);
            Check(t.Health == 9000 && t.Melee[25] == 400, "pre-existing custom config keeps authority");

            // 7. World change: next world loads from native tables and must be reconfirmed.
            gate = new AnimalSessionGate(Baselines); t = Native();
            gate.Scan(false, true, t);
            r = gate.WorldChanging(t);
            Check(t.Health == 12000 && t.Melee[22] == 100 && r.RestoredHealth == 1 && r.RestoredMelee == 3, "world change restores");
            Check(!gate.SinglePlayerConfirmed && gate.Mode == AnimalGateMode.Unknown, "world change closes the projectile gate");
            r = gate.Scan(false, true, t);
            Check(t.Health == 5000 && gate.SinglePlayerConfirmed && r.ModeChanged, "singleplayer world reapplies");
            gate.WorldChanging(t);
            r = gate.Scan(true, true, t);
            Check(t.Health == 12000 && t.Sets == 16 && !gate.SinglePlayerConfirmed, "SP -> load -> MP never carries Greek tables");

            // 8. Landscape not ready in singleplayer: tables untouched (0.2.3.1 order), flag published.
            gate = new AnimalSessionGate(Baselines); t = Native();
            r = gate.Scan(false, false, t);
            Check(t.Sets == 0 && !r.BalanceAllowed && gate.SinglePlayerConfirmed, "not ready: no table write");

            // 9. Fault closes everything; world change still restores what was owned.
            gate = new AnimalSessionGate(Baselines); t = Native();
            gate.Scan(false, true, t);
            gate.Fault();
            Check(!gate.SinglePlayerConfirmed && gate.Mode == AnimalGateMode.Faulted, "fault closes the gate");
            sets = t.Sets; r = gate.Scan(false, true, t);
            Check(t.Sets == sets && !r.BalanceAllowed && !gate.SinglePlayerConfirmed, "faulted scan writes nothing");
            r = gate.WorldChanging(t);
            Check(t.Health == 12000 && r.Mode == AnimalGateMode.Faulted && !gate.SinglePlayerConfirmed, "faulted world change restores and stays faulted");

            // 10. The projectile flag read from another thread never sees "confirmed" after a world change.
            gate = new AnimalSessionGate(Baselines); t = Native();
            gate.Scan(false, true, t);
            gate.WorldChanging(t);
            bool seen = false;
            Task.Run(() => { for (int i = 0; i < 100000; i++) if (gate.SinglePlayerConfirmed) seen = true; }).Wait();
            Check(!seen, "other thread sees the closed flag");

            Console.WriteLine((fail == 0 ? "PASS " : "FAIL ") + pass + "/" + (pass + fail) + " FWP-U-36a gate checks");
            return fail == 0 ? 0 : 1;
        }
    }
}
