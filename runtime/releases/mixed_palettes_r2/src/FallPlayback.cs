using System;
namespace LandscapeThemes
{
    // Visual-only interpolation behind observed native progress. Never mutates
    // vegetation, prolongs a fall or predicts beyond its current native image.
    internal sealed class FallPlayback
    {
        private int step = -1, band = -1;
        private double changed, interval = 1, from, target, last;
        internal static bool Decode(int image, out int age, out int phase, out int count)
        {
            int[] starts = { 101, 118, 130, 140 }, counts = { 8, 8, 8, 6 };
            for (int i = 0; i < starts.Length; i++)
                if (image >= starts[i] && image < starts[i] + counts[i])
                { age = i; phase = image - starts[i]; count = counts[i]; return true; }
            age = phase = count = 0; return false;
        }
        private double Value(double tick) => from + (target - from) * Math.Min(1, Math.Max(0, (tick - changed) / interval));
        internal int Sample(int image, double tick)
        {
            if (!Decode(image, out int age, out int next, out int count)) { step = -1; return -1; }
            if (step < 0 || band != age || next < step || tick < last)
            {
                band = age; step = next; changed = tick; interval = 1;
                from = target = next * 48.0 / (count - 1);
            }
            else if (next != step)
            {
                from = Value(tick); interval = Math.Max(.25, tick - changed);
                target = next * 48.0 / (count - 1); changed = tick; step = next;
            }
            last = tick; return age * 49 + (int)Math.Round(Value(tick));
        }
    }
    // Extrapolate at most ONE observed simulation tick for rendering, holding
    // on pause. Native fall phase bounds and the harvest handoff remain authoritative.
    internal sealed class TreeRenderClock
    {
        private long seen = -1;
        private double at, period = .05, held;
        internal double Read(long tick, double realTime, bool paused)
        {
            if (tick != seen)
            {
                if (seen >= 0 && tick > seen && realTime > at) period = Math.Max(.001, (realTime - at) / (tick - seen));
                seen = tick; at = realTime; held = tick;
            }
            if (paused) { at = realTime; return held; }
            held = Math.Max(held, tick + Math.Min(.999, Math.Max(0, (realTime - at) / period)));
            return held;
        }
    }
}
