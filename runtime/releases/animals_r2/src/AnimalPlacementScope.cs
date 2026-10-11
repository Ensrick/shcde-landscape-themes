using System;

namespace LandscapeAnimals
{
    internal sealed class AnimalPlacementScope : IDisposable
    {
        [ThreadStatic] private static AnimalPlacementScope current;
        private readonly AnimalPlacementScope parent;
        private readonly bool eligible, greek;
        internal readonly int Variant;
        internal static int RequestedVariant => current?.Variant ?? -1;
        private bool disposed;
        internal AnimalPlacementScope(bool eligible, bool greek, int variant = -1)
        { parent = current; this.eligible = eligible; this.greek = greek; Variant = variant; current = this; }
        internal static bool TryGet(out bool greek)
        {
            greek = current?.greek ?? false;
            return current != null && current.eligible;
        }
        public void Dispose()
        {
            if (disposed) return;
            if (current != this) throw new InvalidOperationException("Animal placement scope order");
            current = parent; disposed = true;
        }
    }
}
