using System.Collections.Generic;
using System.Threading;

namespace LandscapeAnimals
{
    // The four global Hyena table operations the balance pass uses. The game adapter
    // (AnimalRuntime.HyenaTables) forwards them to GameUnitManagerAPI; tests use a fake.
    internal interface IHyenaTables
    {
        int GetDefaultHealth();
        void SetDefaultHealth(int value);
        int GetMelee(int target);
        void SetMelee(int target, int value);
    }

    internal enum AnimalGateMode { Unknown, SinglePlayer, Multiplayer, Faulted }

    internal struct AnimalGateResult
    {
        internal bool BalanceAllowed, ModeChanged;
        internal AnimalGateMode Mode;
        internal int AppliedHealth, AppliedMelee, RestoredHealth, RestoredMelee;
    }

    // FWP-U-36a. 0.2.3.1 and earlier wrote the global Hyena default HP and melee table, per-unit
    // HP/speed and Greek-bear projectile damage in every game, including multiplayer, where a peer
    // without the plugin (or one that never ran a singleplayer map) keeps the native values. This gate:
    //  - allows balance writes only after a main-thread scan of the current world found neither a
    //    multiplayer game nor a Steam lobby; the projectile callback reads only that published flag,
    //    which every world change clears (fail closed: unknown means no override);
    //  - records exactly which global table entries it wrote and the value it wrote, and restores the
    //    native baseline at every world change and whenever multiplayer is seen, but only where the
    //    table still holds its own value (a later foreign writer keeps its value; ownership is dropped).
    // Known limit: a foreign writer that stores exactly the value this gate wrote is indistinguishable
    // by reading and is restored with it.
    internal sealed class AnimalSessionGate
    {
        internal const int NativeHealth = 12000, GreekHealth = 5000;
        private readonly int[] targets, baselines;
        private readonly bool[] meleeOwned;
        private bool healthOwned;
        private int singlePlayer; // 1 only after a main-thread scan of the current world confirmed singleplayer
        private AnimalGateMode mode = AnimalGateMode.Unknown;

        internal AnimalSessionGate(IEnumerable<KeyValuePair<int, int>> meleeBaselines)
        {
            var t = new List<int>(); var b = new List<int>();
            foreach (KeyValuePair<int, int> entry in meleeBaselines)
            {
                // Same filter as 0.2.3.1: native unit types 0..89 with a positive baseline.
                if (entry.Key < 0 || entry.Key >= 90 || entry.Value <= 0) continue;
                t.Add(entry.Key); b.Add(entry.Value);
            }
            targets = t.ToArray(); baselines = b.ToArray(); meleeOwned = new bool[targets.Length];
        }

        internal AnimalGateMode Mode => mode;
        internal int MeleeEntries => targets.Length;
        internal bool SinglePlayerConfirmed => Volatile.Read(ref singlePlayer) == 1;
        internal bool OwnsHealth => healthOwned;
        internal int OwnedMelee { get { int n = 0; foreach (bool o in meleeOwned) if (o) n++; return n; } }

        // Main thread, once per balance scan. tablesReady=false keeps the 0.2.3.1 rule that the
        // global tables are applied only after the landscape bridge is ready.
        internal AnimalGateResult Scan(bool networked, bool tablesReady, IHyenaTables tables)
        {
            var result = new AnimalGateResult();
            if (mode == AnimalGateMode.Faulted) { Volatile.Write(ref singlePlayer, 0); result.Mode = mode; return result; }
            if (networked)
            {
                Volatile.Write(ref singlePlayer, 0);
                Restore(tables, ref result);
                result.ModeChanged = mode != AnimalGateMode.Multiplayer;
                mode = AnimalGateMode.Multiplayer;
                result.Mode = mode;
                return result;
            }
            result.ModeChanged = mode != AnimalGateMode.SinglePlayer;
            mode = AnimalGateMode.SinglePlayer;
            result.Mode = mode;
            if (tablesReady)
            {
                // Apply only untouched native defaults. Explicit custom configs retain authority.
                if (tables.GetDefaultHealth() == NativeHealth)
                { tables.SetDefaultHealth(GreekHealth); healthOwned = true; result.AppliedHealth++; }
                for (int i = 0; i < targets.Length; i++)
                    if (tables.GetMelee(targets[i]) == baselines[i])
                    { tables.SetMelee(targets[i], baselines[i] / 2); meleeOwned[i] = true; result.AppliedMelee++; }
                result.BalanceAllowed = true;
            }
            Volatile.Write(ref singlePlayer, 1);
            return result;
        }

        // Main thread, at the start of every map/save/editor load: the next world starts from the
        // native tables and must be confirmed singleplayer again before any override.
        internal AnimalGateResult WorldChanging(IHyenaTables tables)
        {
            Volatile.Write(ref singlePlayer, 0);
            var result = new AnimalGateResult();
            if (mode != AnimalGateMode.Faulted) mode = AnimalGateMode.Unknown;
            Restore(tables, ref result);
            result.Mode = mode;
            return result;
        }

        // A table operation threw: no further writes, no projectile override.
        internal void Fault() { Volatile.Write(ref singlePlayer, 0); mode = AnimalGateMode.Faulted; }

        private void Restore(IHyenaTables tables, ref AnimalGateResult result)
        {
            if (healthOwned)
            {
                healthOwned = false;
                if (tables.GetDefaultHealth() == GreekHealth) { tables.SetDefaultHealth(NativeHealth); result.RestoredHealth++; }
            }
            for (int i = 0; i < targets.Length; i++)
            {
                if (!meleeOwned[i]) continue;
                meleeOwned[i] = false;
                if (tables.GetMelee(targets[i]) == baselines[i] / 2) { tables.SetMelee(targets[i], baselines[i]); result.RestoredMelee++; }
            }
        }
    }
}
