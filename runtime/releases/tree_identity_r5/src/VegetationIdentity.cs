using SHCDESE.API;
using SHCDESE.Interop;
using System;
using System.Runtime.InteropServices;

namespace LandscapeThemes
{
    // Native spawn/delete/growth use a ZERO-based array slot (slot zero is reserved).
    // SE TryGetVegetationById instead subtracts one: never pass a native slot to it.
    // The existing TerrainPlacementObserver pins the native DLL before these hooks.
    // Read-only snapshots: no native identity, resources or simulation are changed.
    internal static class VegetationIdentity
    {
        internal static void ValidateLayout()
        {
            if (Marshal.SizeOf(typeof(GameVegetation)) != 156 ||
                Marshal.OffsetOf(typeof(GameVegetationManager), "VegetationArray").ToInt64() != 24 ||
                Marshal.OffsetOf(typeof(GameVegetation), "r_AliveState").ToInt64() != 0x50 ||
                Marshal.OffsetOf(typeof(GameVegetation), "r_VegetationType").ToInt64() != 0x52 ||
                Marshal.OffsetOf(typeof(GameVegetation), "r_GlobalId").ToInt64() != 0x58 ||
                Marshal.OffsetOf(typeof(GameVegetation), "r_TilePositionX").ToInt64() != 0x6e ||
                Marshal.OffsetOf(typeof(GameVegetation), "r_TilePositionY").ToInt64() != 0x70)
                throw new InvalidOperationException("Unsupported vegetation slot layout");
            RuntimeDiagnostics.Event("tree_identity", "layout_guarded", "slot=zero_based reserved=0 stride=156");
        }
        internal static bool TryGet(long nativeSlot, out GameVegetation value)
        {
            value = default;
            var entries = GameVegetationManagerAPI.Instance.GetVegetationAsSpan();
            if (nativeSlot <= 0 || nativeSlot >= entries.Length) return false;
            value = entries[(int)nativeSlot];
            return (int)value.r_AliveState != 0 && value.r_GlobalId != 0 &&
                value.r_TilePositionX < GameTileManagerAPI.MAX_WIDTH &&
                value.r_TilePositionY < GameTileManagerAPI.MAX_HEIGHT &&
                (int)value.r_VegetationType > 0 && (int)value.r_VegetationType <= 19;
        }
    }
}
