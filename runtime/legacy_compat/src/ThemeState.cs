using BepInEx.Logging;
using SHCDESE.API;
using System;
using System.Text;
using System.Threading;

namespace LandscapeThemes
{
    /// <summary>
    /// The theme the current map asks for, stored in the map (and in save games) through the
    /// Script Extender's ModSaveDataAPI. The callbacks can run off the Unity thread, so they only
    /// set a flag; ThemeApplier does the Unity work.
    /// </summary>
    internal sealed class ThemeState : IDisposable
    {
        internal const string SaveKey = "LandscapeThemes";
        private const string Header = "LandscapeThemes/1 ";
        private const string DesertName = "desert";
        private readonly ManualLogSource log;
        private readonly string themeName;
        private int themed; // 0 = Desert, 1 = the theme. Interlocked: written from native callbacks.
        private int revision;
        private ThemeMapLifecycle lifecycle;
        private readonly object startupGate = new object();
        private bool registered, installing, disposed;

        internal ThemeState(ManualLogSource log, string themeName)
        {
            this.log = log ?? throw new ArgumentNullException(nameof(log));
            this.themeName = themeName;
        }

        internal bool Themed => Volatile.Read(ref themed) == 1;
        internal int Revision => Volatile.Read(ref revision);

        internal string CurrentName => Themed ? themeName : DesertName;

        internal void Set(bool value, string reason)
        {
            int next = value ? 1 : 0;
            Interlocked.Increment(ref revision);
            if (Interlocked.Exchange(ref themed, next) != next)
                log.LogInfo($"Theme for this map: {CurrentName} ({reason}).");
        }

        internal void Install()
        {
            lock (startupGate)
            {
                if (disposed) throw new ObjectDisposedException(nameof(ThemeState));
                if (installing) throw new InvalidOperationException("Theme startup is already in progress.");
                if (lifecycle != null) return;
                if (registered) throw new InvalidOperationException("Prior theme cleanup is incomplete.");
                installing = true;
                try { InstallOwned(); }
                catch (Exception startup)
                {
                    try { DisposeOwned(); }
                    catch (Exception cleanup)
                    { throw new AggregateException("Theme startup and rollback failed.", startup, cleanup); }
                    throw;
                }
                finally { installing = false; }
            }
        }

        private void InstallOwned()
        {
            // Save always writes a full payload (also for Desert), so an older themed entry in the
            // file cannot survive. Missing metadata skips Load entirely: lifecycle
            // hooks reset before every load/new-map entry, not just at unload.
            registered = ModSaveDataAPI.Instance.RegisterModDataHandler(SaveKey,
                context =>
                {
                    string name = CurrentName;
                    log.LogInfo($"Saving theme '{name}' into {(context.IsMapEditorSave ? "editor map" : "save")} {context.FilePath}.");
                    return Encoding.UTF8.GetBytes(Header + name);
                },
                (bytes, context) =>
                {
                    string text = bytes == null ? "" : Encoding.UTF8.GetString(bytes);
                    if (!text.StartsWith(Header, StringComparison.Ordinal))
                    {
                        Set(false, "unreadable saved theme data, kept Desert");
                        log.LogWarning($"Saved theme data in {context.FilePath} is not '{Header}<name>'; Desert kept.");
                        return;
                    }
                    string name = text.Substring(Header.Length).Trim();
                    if (string.Equals(name, themeName, StringComparison.Ordinal)) Set(true, "loaded from " + context.FilePath);
                    else if (string.Equals(name, DesertName, StringComparison.Ordinal)) Set(false, "loaded from " + context.FilePath);
                    else
                    {
                        Set(false, "unknown saved theme, kept Desert");
                        log.LogWarning($"Map {context.FilePath} asks for unknown theme '{name}'; Desert kept.");
                    }
                },
                () => Set(false, "map unloaded"));
            if (!registered)
                throw new InvalidOperationException($"Save handler '{SaveKey}' is already registered.");
            lifecycle = new ThemeMapLifecycle(log, this);
        }

        public void Dispose()
        {
            lock (startupGate)
            {
                if (installing) throw new InvalidOperationException("Cannot dispose a theme during its startup callback.");
                DisposeOwned();
            }
        }

        private void DisposeOwned()
        {
            if (disposed) return;
            System.Collections.Generic.List<Exception> failures = null;
            if (lifecycle != null)
            {
                try { lifecycle.Dispose(); lifecycle = null; }
                catch (Exception failure)
                { (failures ??= new System.Collections.Generic.List<Exception>()).Add(failure); }
            }
            if (registered)
            {
                // The successful registration owns this exclusive namespaced key. A rejected
                // duplicate must never unregister another instance's handler.
                try { ModSaveDataAPI.Instance.UnregisterModDataHandler(SaveKey); registered = false; }
                catch (Exception failure)
                { (failures ??= new System.Collections.Generic.List<Exception>()).Add(failure); }
            }
            disposed = lifecycle == null && !registered;
            if (failures != null) { ThemeRuntime.RetainFailedPart(this); throw new AggregateException("Theme startup cleanup failed.", failures); }
            ThemeRuntime.ForgetFailedPart(this);
        }
    }
}
