using System;
using System.Collections.Generic;
using System.Reflection;
using System.Reflection.Emit;

// Controlled surface/registration leaf, not APIShared's broker algorithm. The public
// surface matches 4a56669b TileRefreshBroker.cs (blob d448f47ba22a28dad89ac12c6274f6661d3b6bda).
// RawSnapshot deliberately represents a callback captured before disable/disposal.
namespace BepInEx.Bootstrap
{
    public static class Chainloader
    {
        public static readonly Dictionary<string,BepInEx.PluginInfo> PluginInfos = new();
    }
}
namespace APIShared.Pathfinding
{
    public delegate void TileRefreshHandler(int tileY, int tileId);
    public static class TileRefreshBroker
    {
        public static long CallbackFailures => 0;
        public static bool TryRegister(string ownerGuid,string registrationId,int order,TileRefreshHandler post,
            out TileRefreshRegistration registration,out string reason)
        {
            TileRefreshProviderFixture.RegisterCalls++;
            TileRefreshProviderFixture.Owner=ownerGuid;
            TileRefreshProviderFixture.Id=registrationId;
            TileRefreshProviderFixture.Order=order;
            TileRefreshProviderFixture.RawSnapshot=post;
            if(TileRefreshProviderFixture.ThrowRegister) throw Probe.StartupError;
            if(TileRefreshProviderFixture.Refuse)
            {
                registration=TileRefreshProviderFixture.RefusedHandle ? new TileRefreshRegistration() : null;
                TileRefreshProviderFixture.Last=registration;
                reason="controlled shared registration refusal";
                return false;
            }
            registration=TileRefreshProviderFixture.AcceptWithoutHandle ? null : new TileRefreshRegistration();
            TileRefreshProviderFixture.Last=registration;
            reason=string.Empty;
            TileRefreshProviderFixture.OnRegister?.Invoke();
            return true;
        }
    }
    public sealed class TileRefreshRegistration : IDisposable
    {
        internal bool Enabled,Closed;
        public void SetEnabled(bool enabled)
        {
            TileRefreshProviderFixture.EnableCalls++;
            if(enabled && TileRefreshProviderFixture.FailEnable) throw Probe.StartupError;
            if(!enabled && TileRefreshProviderFixture.FailDisable) throw Probe.CleanupError;
            if(!Closed) Enabled=enabled;
            if(enabled) TileRefreshProviderFixture.OnEnable?.Invoke();
        }
        public void Dispose()
        {
            TileRefreshProviderFixture.DisposeCalls++;
            if(TileRefreshProviderFixture.FailDispose) throw Probe.CleanupError;
            Enabled=false;Closed=true;
        }
    }
}
public sealed class TileRefreshBoundaryPlugin : BepInEx.BaseUnityPlugin { }
public static class TileRefreshProviderFixture
{
    public static bool Refuse,RefusedHandle,ThrowRegister,AcceptWithoutHandle,FailEnable,FailDisable,FailDispose;
    public static int RegisterCalls,EnableCalls,DisposeCalls,Order,BrushCalls;
    public static string Owner,Id;
    public static Action OnRegister,OnEnable;
    public static Action<int,int> BrushAction;
    public static APIShared.Pathfinding.TileRefreshHandler RawSnapshot;
    public static APIShared.Pathfinding.TileRefreshRegistration Last;
    public static void Reset()
    {
        BepInEx.Bootstrap.Chainloader.PluginInfos.Clear();
        Refuse=RefusedHandle=ThrowRegister=AcceptWithoutHandle=FailEnable=FailDisable=FailDispose=false;
        RegisterCalls=EnableCalls=DisposeCalls=Order=BrushCalls=0;Owner=Id=null;
        OnRegister=OnEnable=null;BrushAction=null;RawSnapshot=null;Last=null;
    }
    public static void UseCurrent() => BepInEx.Bootstrap.Chainloader.PluginInfos.Add("APIShared_Serp",
        new BepInEx.PluginInfo { Instance=new TileRefreshBoundaryPlugin() });
    public static void UseSurfaceAbsent(bool partial)
    {
        // A distinct managed assembly supplies an old or malformed provider's TYPE surface.
        // It never loads APIShared/game/native assemblies and cannot start a broker.
        var assembly=AssemblyBuilder.DefineDynamicAssembly(new AssemblyName("L20Boundary"+Guid.NewGuid().ToString("N")),AssemblyBuilderAccess.Run);
        var module=assembly.DefineDynamicModule("boundary");
        if(partial) module.DefineType("APIShared.Pathfinding.TileRefreshBroker",TypeAttributes.Public|TypeAttributes.Abstract|TypeAttributes.Sealed).CreateType();
        var plugin=module.DefineType("BoundaryPlugin",TypeAttributes.Public,typeof(BepInEx.BaseUnityPlugin));
        plugin.DefineDefaultConstructor(MethodAttributes.Public);
        var instance=(BepInEx.BaseUnityPlugin)Activator.CreateInstance(plugin.CreateType());
        BepInEx.Bootstrap.Chainloader.PluginInfos.Add("APIShared_Serp",new BepInEx.PluginInfo { Instance=instance });
    }
    public static void DeliverPost(int y,int id)
    {
        // This models only delivery eligibility of this one controlled registration.
        // Native Original ordering is supplied by the brush leaf, not duplicated here.
        if(Last!=null && Last.Enabled && !Last.Closed) RawSnapshot(y,id);
    }
}
