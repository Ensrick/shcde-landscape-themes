using BepInEx.Logging;
using RedBird.Abstractions.Hooks;
using RedBird.Abstractions.Hooks.Transaction;
using RedBird.Backends.NativeX64;
using RedBird.Core.Memory;
using RedBird.X64.Assembly;
using RedBird.X64.Hooks;
using RedBird.X64.Hooks.Context;
using RedBird.X64.Hooks.Transaction;
using SHCDESE.API.LowLevel;
using System;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;

namespace LandscapeThemes
{
    // Exact accepted cell observation, including same-type repaint and cleanup.
    // The native 3x3 helper's arguments name the CENTER, never its neighbours.
    internal sealed unsafe class TerrainPlacementObserver : IDisposable
    {
        internal const string NativeHash = "fbcb93195fc7efca9bdac5204852efdd76f9818f59a6711750d77c9cef2831e2";
        private const int RefreshRva = 0xd90d0, ZeroPaintRva = 0x707db;
        private static readonly byte[] RefreshBytes = { 0x48,0x89,0x5c,0x24,0x08,0x48,0x89,0x6c,0x24,0x10,0x48,0x89,0x74,0x24,0x18 };
        private static readonly byte[] ZeroPaintBytes = { 0x66,0x83,0xa4,0x5f,0x40,0x5f,0xf0,0x00,0xdf,0x41,0x8d,0x47,0xff,0x83,0xf8,0x3f };
        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        private delegate void Refresh(IntPtr context, int tileY, int tileId);
        [DllImport("kernel32.dll", CharSet=CharSet.Unicode)]
        private static extern uint GetModuleFileName(IntPtr module, StringBuilder name, int size);
        private readonly DetourHandle<Refresh> refresh = new DetourHandle<Refresh>();
        private readonly HookHandle<X64InlineHook> zero = new HookHandle<X64InlineHook>();
        private readonly Refresh refreshCallback;
        private readonly ContextHookDelegate zeroCallback;
        private readonly HookTransaction transaction;
        private readonly PlacementPalettes palettes;
        private readonly ManualLogSource log;
        private bool warned, faulted;
        private SharedTileRefresh sharedRefresh;
        internal TerrainPlacementObserver(ManualLogSource log, PlacementPalettes palettes, CrusaderLibraryLoadContext context)
        {
            this.log = log; this.palettes = palettes;
            var path = new StringBuilder(32768);
            if (GetModuleFileName(context.ModuleHandle, path, path.Capacity)==0) throw new InvalidOperationException("Native module path unavailable");
            using (var file = File.OpenRead(path.ToString())) using (var sha = SHA256.Create())
                if (BitConverter.ToString(sha.ComputeHash(file)).Replace("-", "").ToLowerInvariant()!=NativeHash)
                    throw new InvalidOperationException("Unverified game DLL: terrain placement observer not installed");
            Guard(context, ZeroPaintRva, ZeroPaintBytes);
            refreshCallback = OnRefresh; zeroCallback = OnZeroPaint;
            transaction = new HookTransaction(context.Region, null, new HookTransactionOptions
            {
                FailureMode = TransactionFailureMode.RollbackAndThrow,
                Backend = new NativeDetourBackend(new NativeDetourOptions { SuspendThreadsDuringPatch = false }), OwnsHooks = true
            });
            try
            {
                sharedRefresh = SharedTileRefresh.TryPrepare(SharedTileRefresh.FindProvider(), ObserveRefresh);
                if (sharedRefresh == null)
                {
                    // APIShared absent or predating this surface: retain the exact old guarded path.
                    Guard(context, RefreshRva, RefreshBytes);
                    transaction.AddDetour(refresh, HookTarget.FromRva(RefreshRva), refreshCallback);
                }
                transaction.AddContextHook(zero, HookTarget.FromRva(ZeroPaintRva), zeroCallback,
                    new ContextHookOptions { Registers = X64SmartCPUContextRegs.All, ErrorMode = CallbackErrorMode.LogAndContinue });
                RuntimeDiagnostics.Event("native", "guarded", "hash="+NativeHash);
                if (!transaction.Commit().IsCompleteSuccess || (sharedRefresh == null && !refresh.IsInstalled) || !zero.IsInstalled)
                    throw new InvalidOperationException("Accepted-cell observers did not install");
            }
            catch (Exception startup)
            {
                try { Dispose(); }
                catch (Exception cleanup) { ThemeRuntime.RetainFailedPart(this); throw new ThemeCleanupFailure("Terrain observer startup and rollback failed.",startup,cleanup); }
                throw;
            }
        }
        private static void Guard(CrusaderLibraryLoadContext context, int rva, byte[] bytes)
        {
            if (context.Memory.Length < rva+bytes.Length || !context.Memory.Slice(rva,bytes.Length).SequenceEqual(bytes))
                throw new InvalidOperationException("Native terrain observer snapshot mismatch");
            var live = new byte[bytes.Length]; Marshal.Copy(IntPtr.Add(context.ModuleHandle,rva),live,0,live.Length);
            if (!live.SequenceEqual(bytes)) throw new InvalidOperationException("Native terrain observer site already patched");
        }
        internal void Activate()
        {
            if (faulted) throw new InvalidOperationException("The terrain observer is retired.");
            sharedRefresh?.Enable();
        }
        private void ObserveRefresh(int y, int id)
        {
            // A captured APIShared snapshot may outlive disposal. The concrete owner,
            // not PlacementPalettes.Current, controls this callback's lifetime.
            if (!faulted) try { RuntimeDiagnostics.Count("native_refresh"); palettes.AcceptTerrainCell(y,id); } catch (Exception ex) { Warn(ex); }
        }
        private void OnRefresh(IntPtr context, int y, int id)
        {
            ObserveRefresh(y,id); // Preserve legacy pre-refresh behavior when the broker is absent.
            refresh.Original(context,y,id);
        }
        private void OnZeroPaint(NativePointer<X64SmartCPUContext> context)
        {
            if (faulted) return;
            try
            {
                var registers = context.Pointer;
                // Accepted surface writes (grass/oasis/sand/stone) with property
                // zero skip the native refresh. This is AFTER all rejection checks.
                if (registers != null && (uint)registers->R13==0)
                    { RuntimeDiagnostics.Count("native_zero"); palettes.AcceptTerrainCell((int)registers->R12,(int)registers->RBP); }
            }
            catch (Exception ex) { Warn(ex); }
        }
        private void Warn(Exception ex) { if (warned) return; warned=true; log.LogError("Terrain palette observation failed; native brush retained. "+ex); }
        public void Dispose()
        {
            faulted=true;
            Exception nativeFailure = null, sharedFailure = null;
            try { transaction?.Dispose(); } catch (Exception error) { nativeFailure = error; }
            try { sharedRefresh?.Dispose(); sharedRefresh = null; } catch (Exception error) { sharedFailure = error; }
            if (nativeFailure != null || sharedFailure != null)
            {
                ThemeRuntime.RetainFailedPart(this);
                if (nativeFailure == null) throw sharedFailure;
                if (sharedFailure == null) throw nativeFailure;
                throw new AggregateException("Terrain observer retirement failed.", nativeFailure, sharedFailure);
            }
            ThemeRuntime.ForgetFailedPart(this);
        }
    }
}
