using BepInEx.Logging;
using SHCDESE.API.LowLevel;
using System;
using System.Collections.Generic;
using System.IO;

namespace LandscapeThemes
{
    // One startup owner. Failed detach roots are retained for the process lifetime;
    // another startup is refused until an explicit successful Dispose resolves them.
    internal sealed class ThemeRuntime : IDisposable
    {
        private static readonly List<IDisposable> failedParts=new List<IDisposable>();
        private ThemeState state;
        private PlacementPalettes palettes;
        private IDisposable tiles,driver;
        private TreeSwap trees;
        private bool faulted;
        internal static void RetainFailedPart(IDisposable part)
        { if(!failedParts.Contains(part))failedParts.Add(part); }
        internal static void ForgetFailedPart(IDisposable part) { failedParts.Remove(part); }
        internal static ThemeRuntime Create(ManualLogSource log,string directory,CrusaderLibraryLoadContext context)
        {
            if(failedParts.Count!=0)throw new InvalidOperationException("A previous landscape startup still owns resources after cleanup failure.");
            var pending=new ThemeRuntime();
            try
            {
                var theme=new ThemeArt(log,"byzantine",Path.Combine(directory,"byzantine"));
                pending.state=new ThemeState(log,theme.Name);pending.state.Install();
                pending.palettes=new PlacementPalettes(log,pending.state,context);
                pending.tiles=TileSwap.Install(log);TileSwap.Configure(theme,pending.palettes);
                var applier=new ThemeApplier(log,pending.state,theme,pending.palettes);
                try { pending.trees=new TreeSwap(log,pending.state,new TreeArt(log,Path.Combine(directory,"byzantine","trees")),
                    new OliveArt(log,Path.Combine(directory,"byzantine","terrain","olive_atlas.png")),theme); }
                catch(ThemeCleanupFailure) { throw; }
                catch(Exception ex) { log.LogError("Trees could not start; ground themes remain available. "+ex); }
                // Legacy ThemeButton creation/Update stays retired. Framework owns the selector.
                pending.driver=ThemeDriver.Run(()=>
                {
                    if(pending.faulted)return;
                    applier.Update();pending.trees?.Update();
                    RuntimeDiagnostics.Tick(pending.palettes.Map.Selected,pending.palettes.Map.Count,pending.palettes.Map.Revision,
                        pending.palettes.MapEpoch,pending.palettes.Loading,theme.Loaded);
                });
                RuntimeDiagnostics.Event("startup","hooks_installed");
                log.LogInfo("Landscape hooks installed; art readiness is separate and the legacy selector remains retired.");
                return pending;
            }
            catch(Exception startup)
            {
                try { pending.Dispose(); }
                catch(Exception cleanup) { RetainFailedPart(pending);throw new ThemeCleanupFailure("Landscape startup and rollback failed.",startup,cleanup); }
                throw;
            }
        }
        public void Dispose()
        {
            faulted=true;
            var failures=new List<Exception>();
            if(driver!=null)try { driver.Dispose();driver=null; } catch(Exception ex) { failures.Add(ex); }
            if(trees!=null)try { trees.Dispose();trees=null; } catch(Exception ex) { failures.Add(ex); }
            if(tiles!=null)try { tiles.Dispose();tiles=null; } catch(Exception ex) { failures.Add(ex); }
            if(palettes!=null)try { palettes.Dispose();palettes=null; } catch(Exception ex) { failures.Add(ex); }
            if(state!=null)try { state.Dispose();state=null; } catch(Exception ex) { failures.Add(ex); }
            if(failures.Count!=0) { RetainFailedPart(this);throw new AggregateException("Landscape cleanup failed.",failures); }
            ForgetFailedPart(this);
        }
    }
    internal sealed class ThemeCleanupFailure : AggregateException
    { internal ThemeCleanupFailure(string message,Exception startup,Exception cleanup):base(message,startup,cleanup) {} }
}
