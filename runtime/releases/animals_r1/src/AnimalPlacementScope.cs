using System;

namespace LandscapeAnimals
{
    internal sealed class AnimalPlacementScope : IDisposable
    {
        [ThreadStatic] private static AnimalPlacementScope current;
        private readonly AnimalPlacementScope parent;
        private readonly bool eligible, greek;
        private bool disposed;
        internal AnimalPlacementScope(bool eligible, bool greek)
        { parent = current; this.eligible = eligible; this.greek = greek; current = this; }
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
