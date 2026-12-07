using System;
using System.Collections.Generic;
using System.Reflection;
using BepInEx;
using BepInEx.Bootstrap;

namespace LandscapeThemes
{
    // Optional APIShared surface binding only: no implementation sources, hooks or
    // provider callbacks are copied into this consumer. Absence preserves the old path.
    internal sealed class SharedTileRefresh : IDisposable
    {
        private IDisposable registration;
        private Action<bool> setEnabled;

        internal static Assembly FindProvider()
        {
            if (!Chainloader.PluginInfos.TryGetValue("APIShared_Serp", out PluginInfo provider)) return null;
            return provider.Instance?.GetType().Assembly;
        }

        internal static SharedTileRefresh TryPrepare(Assembly provider, Action<int,int> post)
        {
            if (provider == null) return null;
            Type broker = provider.GetType("APIShared.Pathfinding.TileRefreshBroker", false);
            Type handle = provider.GetType("APIShared.Pathfinding.TileRefreshRegistration", false);
            Type callback = provider.GetType("APIShared.Pathfinding.TileRefreshHandler", false);
            // Old releases have no tile-refresh surface. A partial or malformed new
            // surface is refused; it must not trigger a competing legacy entry detour.
            if (broker == null && handle == null && callback == null) return null;
            MethodInfo invoke = callback?.GetMethod("Invoke");
            MethodInfo enable = handle?.GetMethod("SetEnabled", new[] { typeof(bool) });
            MethodInfo register = broker?.GetMethod("TryRegister", BindingFlags.Public|BindingFlags.Static,
                null, handle == null || callback == null ? Type.EmptyTypes : new[] {
                    typeof(string), typeof(string), typeof(int), callback,
                    handle.MakeByRefType(), typeof(string).MakeByRefType() }, null);
            ParameterInfo[] parameters = invoke?.GetParameters();
            if (post == null || handle == null || callback == null ||
                !typeof(IDisposable).IsAssignableFrom(handle) || !typeof(Delegate).IsAssignableFrom(callback) ||
                invoke == null || parameters == null || invoke.ReturnType != typeof(void) || parameters.Length != 2 ||
                parameters[0].ParameterType != typeof(int) || parameters[1].ParameterType != typeof(int) ||
                enable == null || enable.ReturnType != typeof(void) || enable.IsStatic ||
                register == null || register.ReturnType != typeof(bool) ||
                !register.GetParameters()[4].IsOut || !register.GetParameters()[5].IsOut)
                throw new InvalidOperationException("The optional shared tile-refresh contract differs.");

            var pending = new SharedTileRefresh();
            var arguments = new object[] { ThemePlugin.Guid, "terrain-palettes", 0,
                Delegate.CreateDelegate(callback, post.Target, post.Method), null, null };
            try
            {
                bool accepted = (bool)register.Invoke(null, arguments);
                pending.registration = arguments[4] as IDisposable;
                if (!accepted || pending.registration == null)
                    throw new InvalidOperationException("Shared tile-refresh registration refused: " +
                        (arguments[5] as string ?? "no registration handle"));
                pending.setEnabled = (Action<bool>)Delegate.CreateDelegate(typeof(Action<bool>), pending.registration, enable);
                return pending; // APIShared returns an initially disabled registration.
            }
            catch (Exception failure)
            {
                Exception startup = failure is TargetInvocationException target && target.InnerException != null
                    ? target.InnerException : failure;
                try { pending.Dispose(); }
                catch (Exception cleanup)
                {
                    ThemeRuntime.RetainFailedPart(pending);
                    throw new ThemeCleanupFailure("Shared tile-refresh preparation and rollback failed.", startup, cleanup);
                }
                throw new InvalidOperationException("Shared tile-refresh preparation failed.", startup);
            }
        }

        internal void Enable()
        {
            if (registration == null || setEnabled == null)
                throw new InvalidOperationException("Shared tile-refresh registration is retired.");
            setEnabled(true);
        }

        public void Dispose()
        {
            if (registration == null) { ThemeRuntime.ForgetFailedPart(this); return; }
            List<Exception> failures = null;
            try { setEnabled?.Invoke(false); }
            catch (Exception error) { failures = new List<Exception> { error }; }
            try { registration.Dispose(); registration = null; setEnabled = null; }
            catch (Exception error)
            {
                if (failures == null) failures = new List<Exception>();
                failures.Add(error);
            }
            if (failures != null) throw new AggregateException("Shared tile-refresh retirement failed.", failures);
            ThemeRuntime.ForgetFailedPart(this);
        }
    }
}
