using System;
using System.Collections.Generic;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using BepInEx.Logging;
using LandscapeAnimals;
using MonoMod.RuntimeDetour;
using SHCDESE.API;
using SHCDESE.EventAPI;
using SHCDESE.EventAPI.Units;
using SHCDESE.Interop;
using SHCDESE.Interop.Enums;
using UnityEngine;

// Executes the actual AnimalRuntime source, not a model of its Tick implementation.
// Explicit doubles replace Unity time, reflective palette readiness, hooks/events,
// save registration and SE/native access. This is not native-layout or thread QA.
internal static unsafe class RuntimePoll
{
    private static readonly GameUnitManagerAPI Api = GameUnitManagerAPI.Instance;
    private static readonly List<object> Rows = new();
    private static readonly List<string> Failures = new();
    private static int checks;
    private const BindingFlags Private = BindingFlags.Instance | BindingFlags.NonPublic;
    private static void Check(bool value, string name)
    { checks++; if (!value) Failures.Add(name); }
    private static void Run(string name, Action action)
    {
        try { action(); Rows.Add(new { name, completed = true }); }
        catch (Exception e) { Failures.Add(name + ": " + e.GetBaseException().Message); Rows.Add(new { name, completed = false, error = e.GetBaseException().Message }); }
        Check(Hook.Active == 0 && SubscriptionCount() == 0, name + ": all controlled hooks/subscriptions released");
    }
    private static int SubscriptionCount() => Stream<UnitCreateEventArgs>.Active + Stream<UnitDeleteEventArgs>.Active +
        Stream<UnitTakeDamageByProjectileExEventArgs>.Active + Stream<UnitUnityVisualSpawnEventArgs>.Active + Stream<UnitUnityVisualRemoveEventArgs>.Active;
    private static AnimalRuntime Fresh()
    {
        Api.Reset(); Time.Now = 1; Time.Reads = 0; Time.Throw = false;
        LandscapeBridge.Available = true; LandscapeBridge.Throw = false; LandscapeBridge.Reads = 0;
        foreach (var pair in HyenaDefaults.Values) Api.Melee[pair.Key] = pair.Value;
        return new AnimalRuntime(new ManualLogSource(), new LandscapeBridge(), "nondeployable/fixture", false);
    }
    private static void ClearCounts() { Api.ClearCounts(); Time.Reads = 0; LandscapeBridge.Reads = 0; }
    private static void Call(AnimalRuntime runtime, string name)
        => typeof(AnimalRuntime).GetMethod(name, Private).Invoke(runtime, null);
    private static float Deadline(AnimalRuntime runtime)
        => (float)typeof(AnimalRuntime).GetField("nextScan", Private).GetValue(runtime);
    private static AnimalRecords Records(AnimalRuntime runtime)
        => (AnimalRecords)typeof(AnimalRuntime).GetField("records", Private).GetValue(runtime);
    private static void Seed(int id, uint global, int type, uint max = 12000, uint hp = 6000, int leader = 0)
    {
        GameUnit* unit = Api.Units + id - 1;
        unit->r_AliveState = AliveState.Alive; unit->r_GlobalId = global; unit->r_UnitChimp = (eChimps)type;
        unit->r_MaxHealth = max; unit->r_CurrentHealth = hp; unit->r_TribeLeaderUnitId = leader;
    }
    private static string State()
    {
        // Entire controlled 9999-slot view plus all default cells/speeds; no game memory.
        byte[] units = SHA256.HashData(new ReadOnlySpan<byte>(Api.Units, GameUnitManagerAPI.Slots * sizeof(GameUnit)));
        return Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(Convert.ToHexString(units) + ":" + Api.DefaultHealth + ":" + string.Join(",", Api.Melee) + ":" + string.Join(",", Api.Speeds))));
    }
    private static void PollDeadline()
    {
        using var runtime = Fresh();
        runtime.Tick(); Check(Deadline(runtime) == 1.5f, "first due tick sets half-second deadline");
        Check(Api.Spans == 1 && Api.ValidChecks == 9999 && Api.IdentityReads == 9999, "full 9999-slot reconciliation retained");
        ClearCounts(); Time.Now = 1.499f;
        for (int i = 0; i < 64; i++) runtime.Tick();
        Rows.Add(new { name = "not_due_metrics", calls = 64, readinessReads = LandscapeBridge.Reads, timeReads = Time.Reads, spans = Api.Spans });
        Check(LandscapeBridge.Reads == 0, "not-due polling avoids reflective readiness");
        Check(Time.Reads == 64 && Api.Spans == 0 && Api.DefaultReads == 0 && Api.MeleeReads == 0, "not-due polling avoids all native access");
        ClearCounts(); Time.Now = 1.5f; runtime.Tick();
        Check(Api.Spans == 1 && LandscapeBridge.Reads == 1 && Deadline(runtime) == 2f, "exact deadline is due and reconciles");
    }
    private static void NotDueFailure()
    {
        using var runtime = Fresh(); runtime.Tick(); ClearCounts();
        Time.Now = 1.1f; LandscapeBridge.Throw = true;
        bool threw = false; try { runtime.Tick(); } catch (InvalidOperationException) { threw = true; }
        Check(!threw && LandscapeBridge.Reads == 0, "not-due tick does not surface irrelevant palette fault");
        Check(Api.Spans == 0 && Api.DefaultReads == 0, "not-due palette fault cannot touch native boundary");
    }
    private static void DueReadinessAndErrors()
    {
        using var runtime = Fresh(); LandscapeBridge.Available = false; runtime.Tick();
        Check(Api.Spans == 0 && Api.DefaultReads == 0 && Deadline(runtime) == 0, "unready due tick has no writes or postponed deadline");
        LandscapeBridge.Throw = true; bool palette = false;
        try { runtime.Tick(); } catch (InvalidOperationException e) { palette = e.Message == "palette fault"; }
        Check(palette && Api.DefaultReads == 0 && Api.Spans == 0, "due palette exception retained for existing owner fault latch");
        LandscapeBridge.Throw = false; LandscapeBridge.Available = true; Time.Throw = true; bool time = false;
        try { runtime.Tick(); } catch (InvalidOperationException e) { time = e.Message == "time fault"; }
        Check(time && Api.DefaultReads == 0 && Api.Spans == 0, "time failure has no native effects");
        Time.Throw = false; Api.ThrowMelee = true; bool matrix = false;
        try { runtime.Tick(); } catch (InvalidOperationException e) { matrix = e.Message == "matrix fault"; }
        Check(matrix && Api.Spans == 0 && Api.DefaultHealth == 5000 && Deadline(runtime) == 1.5f, "existing partial-write and exception behavior remains explicit");
    }
    private static void DefaultsAndCustom()
    {
        using var runtime = Fresh(); runtime.Tick();
        Check(Api.DefaultHealth == 5000 && Api.DefaultWrites == 1, "untouched native hyena health changes once");
        int positive = 0;
        foreach (var pair in HyenaDefaults.Values) { Check(Api.Melee[pair.Key] == pair.Value / 2, "baseline matrix cell " + pair.Key); if (pair.Value > 0) positive++; }
        Check(Api.MeleeReads == 90 && Api.MeleeWrites == positive, "all 90 native defaults examined; only positive baselines written");
        Rows.Add(new { name = "defaults_state", digest = State(), positive, reads = Api.MeleeReads, writes = Api.MeleeWrites });
        Time.Now = 2; ClearCounts(); runtime.Tick();
        Check(Api.DefaultWrites == 0 && Api.MeleeWrites == 0 && Api.Spans == 1, "already adjusted defaults remain untouched while reconciliation continues");
        Call(runtime, "Reset"); Api.Reset(); foreach (var p in HyenaDefaults.Values) Api.Melee[p.Key] = p.Value;
        Api.DefaultHealth = 17000; Api.Melee[0] = 137; Api.Melee[1] = 0; Api.Melee[54] = 17;
        runtime.Tick();
        Check(Api.DefaultHealth == 17000 && Api.DefaultWrites == 0, "custom health retains authority");
        Check(Api.Melee[0] == 137 && Api.Melee[1] == 0 && Api.Melee[54] == 17 && Api.Melee[22] == 50 && Api.Melee[50] == 0 && Api.Melee[89] == 0, "positive/zero/custom matrix cells preserve authority and boundary");
        Rows.Add(new { name = "custom_state", digest = State() });
    }
    private static void AnimalsAndLifecycle()
    {
        using var runtime = Fresh();
        Seed(9999, 100, 87); Seed(2, 200, 45); Seed(3, 300, 45); Seed(4, 400, 22);
        Records(runtime).Place(200, 45, true); Api.Speeds[2] = 2; runtime.Tick();
        Check(Api.Units[9998].r_MaxHealth == 5000 && Api.Units[9998].r_CurrentHealth == 2500, "untagged native hyena at last slot reconciles proportionally");
        Check(Api.Units[1].r_MaxHealth == 20000 && Api.Units[1].r_CurrentHealth == 10000 && Api.Speeds[2] == 1, "Greek bear balance and speed apply");
        Check(Api.Units[2].r_MaxHealth == 12000 && Api.Units[3].r_MaxHealth == 12000, "untagged lion and unrelated soldier unchanged");
        Rows.Add(new { name = "animals_state", digest = State() });
        Time.Now = 2; Api.Speeds[2] = 2; Api.Units[1].r_MaxHealth = 12000; Api.Units[1].r_CurrentHealth = 6000; ClearCounts(); runtime.Tick();
        Check(Api.Speeds[2] == 1 && Api.Units[1].r_MaxHealth == 12000 && Api.MaxWrites == 0, "already-balanced identity still repairs speed without overwriting health");
        // A new identity in a reused native slot is still found without an event.
        Seed(9999, 101, 87); Time.Now = 3; runtime.Tick();
        Check(Api.Units[9998].r_MaxHealth == 5000, "reused last slot with new global identity reconciles");
        Call(runtime, "Begin"); Time.Throw = true; LandscapeBridge.Throw = true; ClearCounts(); runtime.Tick();
        Check(Time.Reads == 0 && LandscapeBridge.Reads == 0 && Api.Spans == 0 && Deadline(runtime) == 0 && Records(runtime).Count == 0, "map loading suspends polling and clears map identity/deadline");
        Call(runtime, "End"); Time.Throw = false; LandscapeBridge.Throw = false;
        Seed(9999, 101, 87); runtime.Tick();
        Check(Api.Units[9998].r_MaxHealth == 5000 && Api.Spans == 1, "post-load reset allows the same numeric identity on a new map");
        runtime.Dispose(); runtime.Dispose(); Time.Throw = true; LandscapeBridge.Throw = true; ClearCounts(); runtime.Tick();
        Check(Time.Reads == 0 && LandscapeBridge.Reads == 0 && Api.Spans == 0 && Hook.Active == 0 && SubscriptionCount() == 0, "disposed runtime is inert and cleanup idempotent");
    }
    private static void Offspring()
    {
        using var runtime = Fresh(); Seed(1, 700, 45); Seed(2, 701, 45, leader: 1); Seed(3, 702, 45, leader: 4); Seed(4, 703, 22);
        Records(runtime).Place(700, 45, true); runtime.Tick();
        Check(Records(runtime).TryGet(701, 45, out var child) && child.Greek && Api.Units[1].r_MaxHealth == 20000, "living verified parent preserves inherited Greek offspring reconciliation");
        Check(!Records(runtime).TryGet(702, 45, out _) && Api.Units[2].r_MaxHealth == 12000, "wrong-type parent cannot infer Greek appearance or balance");
        Rows.Add(new { name = "offspring_state", digest = State() });
    }
    private static void Allocations()
    {
        using var runtime = Fresh();
        // Warm actual Tick/JIT before measuring; neither loop seeds strings or reports.
        for (int i = 0; i < 32; i++) { Time.Now = 100 + i; runtime.Tick(); }
        ClearCounts(); const int n = 32; long before = GC.GetAllocatedBytesForCurrentThread();
        for (int i = 0; i < n; i++) { Time.Now = 1000 + i; runtime.Tick(); }
        long bytes = GC.GetAllocatedBytesForCurrentThread() - before;
        Rows.Add(new { name = "actual_tick_allocations", dueCalls = n, allocatedBytes = bytes, spans = Api.Spans, identityReads = Api.IdentityReads, meleeReads = Api.MeleeReads });
        Check(Api.Spans == n && Api.IdentityReads == 9999 * n && Api.MeleeReads == 90 * n, "allocation measure retains full reconciliation and exact 90 matrix reads");
        Check(bytes == 0, "steady-state due polling avoids enum-array/boxing allocations");
    }
    private static int Main()
    {
        try {
            Run("poll_deadline", PollDeadline); Run("not_due_fault", NotDueFailure); Run("due_errors", DueReadinessAndErrors);
            Run("defaults_custom", DefaultsAndCustom); Run("animals_lifecycle", AnimalsAndLifecycle); Run("offspring", Offspring); Run("allocations", Allocations);
            Console.WriteLine(JsonSerializer.Serialize(new { schema = "animals-actual-runtime-poll/1", checks, failures = Failures, rows = Rows,
                boundaries = "Actual AnimalRuntime/AnimalRecords/HyenaDefaults/AnimalPlacementScope; declared time/readiness, managed hooks/events and 9999-slot isolated native-view doubles; no game/MP/layout/thread acceptance" }, new JsonSerializerOptions { WriteIndented = true }));
            return Failures.Count == 0 ? 0 : 1;
        } finally { Api.Dispose(); }
    }
}
