using System;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;

namespace LandscapeAnimals
{
    // FWP-U-36a offline regression for the production AnimalSessionGate (compiled unchanged).
    // Boundary: FakeTables stands in for GameUnitManagerAPI's four Hyena table calls; the network
    // reading is built by hand from the native flag combinations the game sets (sources in
    // AnimalNetworkReading). These cases cannot prove the live Director/lobby flags, native table
    // addresses or peer determinism; those need a live run and, for multiplayer, a two-peer session.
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

        // Native flag combinations (see AnimalNetworkReading for where the game sets each flag).
        private static AnimalNetworkReading Read(bool mpGame, bool simRunning, bool lobby, bool unreadable = false) =>
            new AnimalNetworkReading { MultiplayerGame = mpGame, MatchRunning = simRunning, LobbyPresent = lobby, Unreadable = unreadable };
        private static readonly AnimalNetworkReading MainMenu = Read(false, false, false);       // G0 frontend, no lobby
        private static readonly AnimalNetworkReading SinglePlayerMap = Read(false, true, false); // campaign/mission/editor
        private static readonly AnimalNetworkReading SkirmishWithLobby = Read(false, true, true); // S5: skirmish keeps its local MPLobby
        private static readonly AnimalNetworkReading FrontendLobby = Read(false, false, true);   // pre-game lobby screen, no match
        private static readonly AnimalNetworkReading MpLoading = Read(true, false, true);        // after GO!, before the synced start
        private static readonly AnimalNetworkReading MpMatch = Read(true, true, true);           // synced MP match running
        private static readonly AnimalNetworkReading FlagsDropped = Read(false, true, false);    // both MP flags lost mid-match (defensive)

        private static FakeTables Native()
        {
            var t = new FakeTables();
            foreach (var e in Baselines) t.Melee[e.Key] = e.Value;
            return t;
        }

        private static bool Greek(FakeTables t) => t.Health == 5000 && t.Melee[0] == 50 && t.Melee[22] == 50 && t.Melee[25] == 500;
        private static bool NativeValues(FakeTables t) => t.Health == 12000 && t.Melee[0] == 100 && t.Melee[22] == 100 && t.Melee[25] == 1000;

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

            // 2. Multiplayer match first: no table write at all, no projectile override.
            var t = Native();
            var r = gate.Scan(MpMatch, true, t);
            Check(t.Sets == 0, "multiplayer scan writes nothing");
            Check(!r.BalanceAllowed && r.Mode == AnimalGateMode.Multiplayer && r.ModeChanged, "multiplayer blocks balance");
            Check(!gate.SinglePlayerConfirmed, "multiplayer keeps projectile override off");
            for (int i = 0; i < 100; i++) gate.Scan(MpMatch, true, t);
            Check(t.Sets == 0 && NativeValues(t), "100 multiplayer scans leave native tables");

            // 3. Singleplayer applies exactly the 0.2.3.1 values and confirms singleplayer.
            gate = new AnimalSessionGate(Baselines); t = Native();
            r = gate.Scan(SinglePlayerMap, true, t);
            Check(r.BalanceAllowed && gate.SinglePlayerConfirmed, "singleplayer allows balance and projectile override");
            Check(Greek(t), "singleplayer applies 5000 HP and half melee");
            Check(t.Melee[-1] == 100 && t.Melee[90] == 100 && t.Melee[30] == 0, "out-of-range and zero baselines untouched");
            Check(r.AppliedHealth == 1 && r.AppliedMelee == 3 && gate.OwnsHealth && gate.OwnedMelee == 3, "ledger owns the four writes");
            int sets = t.Sets;
            gate.Scan(SinglePlayerMap, true, t);
            Check(t.Sets == sets, "repeated singleplayer scan does not rewrite");

            // 4. Opening a lobby in the frontend after singleplayer restores the native tables.
            r = gate.Scan(FrontendLobby, true, t);
            Check(NativeValues(t), "frontend lobby restores native tables");
            Check(r.RestoredHealth == 1 && r.RestoredMelee == 3 && !gate.OwnsHealth && gate.OwnedMelee == 0, "ownership released");
            Check(!gate.SinglePlayerConfirmed && !r.BalanceAllowed, "projectile override off after restore");
            sets = t.Sets; gate.Scan(FrontendLobby, true, t);
            Check(t.Sets == sets, "second lobby scan is idempotent");

            // 5. A foreign writer that changed an owned entry keeps its value.
            gate = new AnimalSessionGate(Baselines); t = Native();
            gate.Scan(SinglePlayerMap, true, t);
            t.Health = 7777; t.Melee[22] = 33;
            r = gate.Scan(MpMatch, true, t);
            Check(t.Health == 7777 && t.Melee[22] == 33, "foreign values survive the restore");
            Check(t.Melee[0] == 100 && t.Melee[25] == 1000 && r.RestoredHealth == 0 && r.RestoredMelee == 2, "own values restored");
            Check(!gate.OwnsHealth && gate.OwnedMelee == 0, "ownership dropped for foreign-changed entries");

            // 6. A foreign custom value present before the first scan is never touched.
            gate = new AnimalSessionGate(Baselines); t = Native(); t.Health = 9000; t.Melee[25] = 400;
            gate.Scan(SinglePlayerMap, true, t); gate.Scan(MpMatch, true, t);
            Check(t.Health == 9000 && t.Melee[25] == 400, "pre-existing custom config keeps authority");

            // 7. World change: next world loads from native tables and must be reconfirmed.
            gate = new AnimalSessionGate(Baselines); t = Native();
            gate.Scan(SinglePlayerMap, true, t);
            r = gate.WorldChanging(t);
            Check(NativeValues(t) && r.RestoredHealth == 1 && r.RestoredMelee == 3, "world change restores");
            Check(!gate.SinglePlayerConfirmed && gate.Mode == AnimalGateMode.Unknown && !r.HasReading, "world change closes the projectile gate");
            r = gate.Scan(SinglePlayerMap, true, t);
            Check(t.Health == 5000 && gate.SinglePlayerConfirmed && r.ModeChanged, "singleplayer world reapplies");
            gate.WorldChanging(t);
            r = gate.Scan(MpMatch, true, t);
            Check(t.Health == 12000 && t.Sets == 16 && !gate.SinglePlayerConfirmed, "SP -> load -> MP never carries Greek tables");

            // 8. Landscape not ready in singleplayer: tables untouched (0.2.3.1 order), flag published.
            gate = new AnimalSessionGate(Baselines); t = Native();
            r = gate.Scan(SinglePlayerMap, false, t);
            Check(t.Sets == 0 && !r.BalanceAllowed && gate.SinglePlayerConfirmed, "not ready: no table write");

            // 9. Fault closes everything; world change still restores what was owned.
            gate = new AnimalSessionGate(Baselines); t = Native();
            gate.Scan(SinglePlayerMap, true, t);
            gate.Fault();
            Check(!gate.SinglePlayerConfirmed && gate.Mode == AnimalGateMode.Faulted, "fault closes the gate");
            sets = t.Sets; r = gate.Scan(SinglePlayerMap, true, t);
            Check(t.Sets == sets && !r.BalanceAllowed && !gate.SinglePlayerConfirmed, "faulted scan writes nothing");
            r = gate.WorldChanging(t);
            Check(t.Health == 12000 && r.Mode == AnimalGateMode.Faulted && !gate.SinglePlayerConfirmed, "faulted world change restores and stays faulted");

            // 10. The projectile flag read from another thread never sees "confirmed" after a world change.
            gate = new AnimalSessionGate(Baselines); t = Native();
            gate.Scan(SinglePlayerMap, true, t);
            gate.WorldChanging(t);
            bool seen = false;
            Task.Run(() => { for (int i = 0; i < 100000; i++) if (gate.SinglePlayerConfirmed) seen = true; }).Wait();
            Check(!seen, "other thread sees the closed flag");

            // 0.2.3.3 cases (the 0.2.3.2 regression of run-20261127-131804: LogOutput.log 2723/3209/3263).
            // 11. SP skirmish with the lingering native lobby object: SinglePlayer, balance on.
            gate = new AnimalSessionGate(Baselines); t = Native();
            r = gate.Scan(SkirmishWithLobby, true, t);
            Check(r.Mode == AnimalGateMode.SinglePlayer && r.BalanceAllowed && gate.SinglePlayerConfirmed, "skirmish lobby object: SinglePlayer balance on");
            Check(Greek(t) && r.AppliedHealth == 1 && r.AppliedMelee == 3, "skirmish lobby object: Greek tables applied");
            Check(r.HasReading && r.Reading.LobbyPresent && !r.LobbyCounted && !r.MultiplayerLatched, "skirmish lobby object is read but not counted");
            for (int i = 0; i < 100; i++) r = gate.Scan(SkirmishWithLobby, true, t);
            Check(r.Mode == AnimalGateMode.SinglePlayer && !r.ModeChanged && gate.SinglePlayerConfirmed && Greek(t), "100 skirmish scans stay SinglePlayer");

            // 12. Real MP match: Multiplayer while loading and while running, latched for the world.
            gate = new AnimalSessionGate(Baselines); t = Native();
            gate.Scan(MainMenu, true, t);
            r = gate.Scan(MpLoading, true, t);
            Check(r.Mode == AnimalGateMode.Multiplayer && NativeValues(t) && r.MultiplayerLatched, "GO! pressed (MP flag, no sim): Multiplayer, tables restored");
            gate.WorldChanging(t);
            Check(!gate.MultiplayerLatched, "world change clears the latch");
            r = gate.Scan(MpLoading, true, t);
            Check(r.Mode == AnimalGateMode.Multiplayer && !gate.SinglePlayerConfirmed, "MP world before synced start: Multiplayer");
            sets = t.Sets;
            r = gate.Scan(MpMatch, true, t);
            Check(r.Mode == AnimalGateMode.Multiplayer && !r.BalanceAllowed && t.Sets == sets, "MP match running: Multiplayer, no write");
            r = gate.Scan(Read(true, true, false), true, t);
            Check(r.Mode == AnimalGateMode.Multiplayer && t.Sets == sets, "MP match without lobby object: Multiplayer");
            r = gate.Scan(FlagsDropped, true, t);
            Check(r.Mode == AnimalGateMode.Multiplayer && r.MultiplayerLatched && t.Sets == sets && !gate.SinglePlayerConfirmed, "MP flags dropped mid-match: still Multiplayer (latched)");

            // 13. Pre-game lobby in the frontend: networked, not latched, next SP world is SinglePlayer.
            gate = new AnimalSessionGate(Baselines); t = Native();
            gate.Scan(MainMenu, true, t);
            r = gate.Scan(FrontendLobby, true, t);
            Check(r.Mode == AnimalGateMode.Multiplayer && r.LobbyCounted && !r.MultiplayerLatched && NativeValues(t), "pre-game lobby: networked, tables native");
            Check(!gate.SinglePlayerConfirmed, "pre-game lobby: projectile override off");
            gate.WorldChanging(t);
            r = gate.Scan(SkirmishWithLobby, true, t);
            Check(r.Mode == AnimalGateMode.SinglePlayer && Greek(t), "lobby screen -> SP skirmish load: SinglePlayer balance on");

            // 14. World-change Unknown re-scans to SinglePlayer (the S5 sequence, corrected).
            gate = new AnimalSessionGate(Baselines); t = Native();
            r = gate.Scan(MainMenu, true, t);
            Check(r.Mode == AnimalGateMode.SinglePlayer && r.AppliedHealth == 1 && r.AppliedMelee == 3, "G0 menu scan: SinglePlayer (log line 2723)");
            r = gate.WorldChanging(t);
            Check(r.Mode == AnimalGateMode.Unknown && r.RestoredHealth == 1 && r.RestoredMelee == 3 && NativeValues(t), "world change: Unknown, restored (log line 3209)");
            r = gate.Scan(SkirmishWithLobby, true, t);
            Check(r.Mode == AnimalGateMode.SinglePlayer && r.ModeChanged && r.BalanceAllowed && Greek(t) && gate.SinglePlayerConfirmed,
                "first scan after the skirmish load: SinglePlayer balance on (was Multiplayer at log line 3263)");
            gate.WorldChanging(t);
            r = gate.Scan(SkirmishWithLobby, false, t);
            Check(r.Mode == AnimalGateMode.SinglePlayer && t.Sets == 16 && gate.SinglePlayerConfirmed, "bridge not ready yet: SinglePlayer, no write");
            r = gate.Scan(SkirmishWithLobby, true, t);
            Check(r.AppliedHealth == 1 && r.AppliedMelee == 3 && !r.ModeChanged && Greek(t), "bridge ready on a later scan: balance switches on");

            // 15. Unreadable state: networked for that scan, not latched; the next good reading decides.
            gate = new AnimalSessionGate(Baselines); t = Native();
            gate.Scan(SinglePlayerMap, true, t);
            r = gate.Scan(Read(false, true, false, unreadable: true), true, t);
            Check(r.Mode == AnimalGateMode.Multiplayer && NativeValues(t) && !gate.MultiplayerLatched, "unreadable: Multiplayer, restored, no latch");
            r = gate.Scan(SinglePlayerMap, true, t);
            Check(r.Mode == AnimalGateMode.SinglePlayer && Greek(t), "unreadable then readable SP: SinglePlayer again");

            Console.WriteLine((fail == 0 ? "PASS " : "FAIL ") + pass + "/" + (pass + fail) + " FWP-U-36a gate checks (0.2.3.3)");
            return fail == 0 ? 0 : 1;
        }
    }
}
