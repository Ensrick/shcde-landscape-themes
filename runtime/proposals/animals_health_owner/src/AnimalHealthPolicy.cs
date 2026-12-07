using System;
using APIShared;
using APIShared.GameModes;
using APIShared.Health;
using APIShared.Modifiers;
using SHCDESE.Interop;

namespace LandscapeAnimals
{
    // Consumer-owned classification/settings; APIShared alone owns health writes,
    // generation freezing, fraction rounding and the original-basis save archive.
    // Register exactly once during LibraryLoaded, before the first mission. Handles
    // and lifecycle callbacks remain process-rooted even after a failed setup.
    internal sealed class AnimalHealthPolicy
    {
        internal readonly object Sync = new object();
        internal readonly AnimalRecords Records = new AnimalRecords(44, 87);
        private readonly GameplayModActivationProfile profile;
        private HealthModifierHandle handle;
        private bool ready, stopped;

        private AnimalHealthPolicy(string owner)
        {
            profile = new GameplayModActivationProfile(owner, "Landscape animal health",
                GameplayModAllowedContext.CustomGame | GameplayModAllowedContext.MapEditor |
                GameplayModAllowedContext.Campaign | GameplayModAllowedContext.StandaloneMission |
                GameplayModAllowedContext.VanillaTrail | GameplayModAllowedContext.CustomTrail |
                GameplayModAllowedContext.CoopTrail | GameplayModAllowedContext.SandsOfTime |
                GameplayModAllowedContext.CustomizedVanillaTrail | GameplayModAllowedContext.CustomizedCustomTrail |
                GameplayModAllowedContext.CustomizedCoopTrail | GameplayModAllowedContext.CustomizedSandsOfTime,
                allowRealMultiplayer: false);
        }

        internal static bool TryRegister(string owner, out AnimalHealthPolicy policy, out string reason)
        {
            policy = null;
            if (!HealthModifiers.IsAvailable) { reason = HealthModifiers.UnavailableReason; return false; }
            if (!ApiShared.ForMod(owner).TryGetMissionLifecycle(out var missions, out var diagnostic))
            { reason = "Animal HP lifecycle unavailable: " + diagnostic; return false; }
            // Replaying Start cannot recover a generation already frozen by the HP owner.
            if (missions.Current != null)
            { reason = "Animal HP registration must precede the first ready mission."; return false; }
            var candidate = new AnimalHealthPolicy(owner);
            if (!HealthModifiers.TryRegister(owner, "animals/health", candidate.Contribute,
                out candidate.handle, out reason)) return false;
            if (!missions.TryRegisterObserver("animals/health", candidate.Start, candidate.End,
                candidate.Initializing, out diagnostic))
            {
                candidate.Stop();
                reason = "Animal HP lifecycle registration refused: " + diagnostic;
                return false;
            }
            policy = candidate; reason = string.Empty; return true;
        }

        // Completing art/metadata startup never enables an already-running mission.
        // Only a later successful Start may select this policy for new generations.
        internal void SetRuntimeReady() { lock (Sync) { if (!stopped) ready = true; } }
        internal void Suspend() { handle.SetEnabled(false); }
        internal void Stop() { lock (Sync) { stopped = true; ready = false; handle.SetEnabled(false); } }
        private void Start(MissionLifecycleNotification notification)
        {
            lock (Sync)
                handle.SetEnabled(!stopped && ready && !notification.IsReplay && notification.Context != null &&
                    GameplayModModePolicy.IsAllowed(profile, notification.Context.Mode, out _));
        }
        private void RetireMetadata()
        {
            lock (Sync) { handle.SetEnabled(false); Records.Clear(); }
        }
        private void End(MissionLifecycleNotification notification) => RetireMetadata();
        private void Initializing(MissionLifecycleNotification notification)
        {
            if (notification.Phase == MissionInitializationPhase.BeforeLoad) RetireMetadata();
        }

        private ValueModifierContribution Contribute(HealthModifierContext context)
        {
            // No native/Unity/network lookup or write: only the completed immutable
            // context and already prepared metadata. Nondefault bases keep authority.
            if (context.Kind != HealthObjectKind.Unit || context.GlobalId == 0 ||
                context.OriginalMaximumHealth != 12000) return ValueModifierContribution.None;
            if (context.UnitType == eChimps.CHIMP_TYPE_HYENA)
                return ValueModifierContribution.FixedValue(5000m);
            if (context.UnitType != eChimps.CHIMP_TYPE_LION) return ValueModifierContribution.None;
            // AnimalRecords publishes immutable values in a thread-safe lookup.
            // Reads never take the render/save writer's Sync monitor. Writers/load
            // replacement remain Sync-owned; lifecycle disables HP before clearing.
            return Records.TryGet(context.GlobalId, (int)context.UnitType, out var record) && record.Greek
                ? ValueModifierContribution.FixedValue(20000m) : ValueModifierContribution.None;
        }
    }
}
