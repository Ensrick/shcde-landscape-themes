using System;
using System.Collections.Generic;
using System.Linq;

namespace LandscapeAnimals.Prototypes;

// Decision kernel only. Native predator acquisition bypass is NOT yet bound.
// Adapter must feed confirmed collision overlap and authoritative simulation ticks.
public enum ThreatKind { Other, Worker, Soldier }
public readonly record struct Identity(uint Global, int Slot);
public readonly record struct Threat(Identity Id, ThreatKind Kind, bool Alive,
    bool Reachable, bool TouchesThisBoar, bool WithinRetaliationLeash);
public readonly record struct Decision(Identity? Target, string Reason);

public sealed class BoarContactPolicy
{
    private Identity? retaliate;
    private long expires;
    private long lastTick = -1;
    private readonly long retaliationTicks;
    public BoarContactPolicy(long retaliationTicks)
    {
        if (retaliationTicks <= 0 || retaliationTicks > 100000) throw new ArgumentOutOfRangeException(nameof(retaliationTicks));
        this.retaliationTicks = retaliationTicks;
    }
    public void Clear() { retaliate = null; expires = 0; lastTick = -1; }
    // Call only after confirmed successful positive damage, for a live attacker.
    // Do not broadcast aggression to unrelated packs or recruit by proximity alone.
    public void ConfirmDamage(Identity attacker, ThreatKind kind, int effectiveDamage, long tick)
    {
        if (attacker.Global == 0 || attacker.Slot <= 0 || kind == ThreatKind.Other || effectiveDamage <= 0 || tick < 0) return;
        if (lastTick > tick) { Clear(); return; } // map/timeline reset without relatching stale damage
        lastTick = tick;
        retaliate = attacker;
        expires = checked(tick + retaliationTicks);
    }
    public Decision Evaluate(bool ownedLiveBoar, long tick, IReadOnlyList<Threat> threats)
    {
        if (!ownedLiveBoar || tick < 0 || lastTick > tick)
        { Clear(); return new Decision(null, "disabled-or-reset"); }
        lastTick = tick;
        bool Valid(Threat t) => t.Id.Global != 0 && t.Id.Slot > 0 && t.Alive && t.Reachable && t.Kind != ThreatKind.Other;
        if (retaliate.HasValue)
        {
            var matches = threats.Where(t => t.Id == retaliate.Value).ToArray();
            if (tick < expires && matches.Length == 1 && Valid(matches[0]) && matches[0].WithinRetaliationLeash)
                return new Decision(matches[0].Id, "retaliate");
            retaliate = null;
        }
        // Stable ordering, no client RNG, no adoption of native arbitrary nearest target.
        // Duplicate identity snapshots reject that target rather than guessing.
        var contact = threats.Where(t => Valid(t) && t.TouchesThisBoar)
            .GroupBy(t => t.Id).Where(g => g.Count() == 1)
            .OrderBy(g => g.Key.Global).ThenBy(g => g.Key.Slot).FirstOrDefault();
        return contact == null ? new Decision(null, "peaceful") : new Decision(contact.Key, "body-contact");
    }
}
