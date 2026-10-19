"""Two bounded checks of the production observer rollback tail; no native/game calls.

Only the unchanged pre-acquisition module/hash/live-byte guard is replaced with
an explicit already-validated boundary. Acquisition/rollback/Dispose/callback
bodies come from the actual selected source, never a hand-written mirror.
"""
from pathlib import Path
import argparse,hashlib,json,subprocess,time

PREFIX_SHA256='9bca93eae56ef869f66f60f4b44b18a573a378a9a168a7046530e5289890a4f7'
def digest(b):return hashlib.sha256(b).hexdigest()
def ref(p):
    p=Path(p);b=p.read_bytes();return {'path':str(p),'sha256':digest(b),'bytes':len(b)}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source-root',type=Path,required=True)
    ap.add_argument('--frozen-root',type=Path,required=True)
    ap.add_argument('--pwsh',type=Path,required=True)
    ap.add_argument('--work',type=Path,required=True)
    a=ap.parse_args();t=Path(__file__).parent
    if a.work.exists():raise ValueError('Fresh owned work directory required')
    a.work.mkdir(parents=True)
    paths=[a.pwsh,t/'run_startup_observer.ps1',t/'StartupBoundaries.cs',t/'StartupChecks.cs',t/'StartupObserverChecks.cs']
    paths += [a.source_root/(n+'.cs') for n in ['ThemeMapLifecycle','ThemeState','PlacementPalettes','TileSwap','TreeSwap','ThemePlugin','ThemeRuntime','TerrainPlacementObserver']]
    paths += [a.frozen_root/(n+'.cs') for n in ['PaletteMap','VegetationIdentity','FallPlayback','TerrainPlacementObserver']]
    before=[ref(p) for p in paths]
    boundary=(t/'StartupBoundaries.cs').read_text(encoding='utf8')
    start=boundary.index('    internal class TerrainPlacementObserver:IDisposable')
    end=boundary.index('    internal static class RuntimeDiagnostics',start)
    boundary=boundary[:start]+boundary[end:]
    substitutions=[('public struct NativePointer<T> { }','public unsafe struct NativePointer<T> where T:unmanaged { public T* Pointer; }'),('public class CrusaderLibraryLoadContext {}','public class CrusaderLibraryLoadContext { public IntPtr ModuleHandle;public ReadOnlySpan<byte> Memory=>new byte[0];public object Region; }')]
    for old,new in substitutions:
        if boundary.count(old)!=1:raise ValueError('Boundary definition changed; review the finite adapter')
        boundary=boundary.replace(old,new)
    bp=a.work/'observer-boundaries.cs';bp.write_text(boundary,encoding='utf8')
    rows=[]
    for label,source,expected in [('old',a.frozen_root/'TerrainPlacementObserver.cs',1),('current',a.source_root/'TerrainPlacementObserver.cs',0)]:
        body=source.read_text(encoding='utf8');start=body.index('            var path =');end=body.index('            refreshCallback =',start)
        prefix=body[start:end]
        if digest(prefix.encode())!=PREFIX_SHA256:raise ValueError('Pre-acquisition native guard prefix changed; review explicitly')
        adapter=a.work/(label+'-observer.cs');adapter.write_text(body[:start]+'            Probe.Hit("prevalidated-native-boundary");\n'+body[end:],encoding='utf8')
        output=a.work/(label+'-result.json');log=a.work/(label+'-command.log')
        argv=[str(a.pwsh),'-NoProfile','-NonInteractive','-File',str(t/'run_startup_observer.ps1'),'-SourceRoot',str(a.source_root),'-FrozenRoot',str(a.frozen_root),'-TestRoot',str(t),'-Boundary',str(bp),'-Adapter',str(adapter),'-Output',str(output)]
        start=time.monotonic()
        with log.open('xb') as f:r=subprocess.run(argv,stdout=f,stderr=subprocess.STDOUT,timeout=30,creationflags=subprocess.CREATE_NO_WINDOW)
        if log.stat().st_size>1024**2:raise ValueError('1MiB diagnostic log bound')
        if r.returncode!=expected:raise ValueError('Unexpected '+label+' controlled check exit; see '+str(log))
        data=json.loads(output.read_bytes());failed=sum(not x['Passed'] for x in data['Rows'])
        if len(data['Rows'])!=11 or failed!=(6 if label=='old' else 0):raise ValueError('Exact old RED/current GREEN boundary regression changed')
        rows.append({'label':label,'argv':argv,'exitCode':r.returncode,'elapsedSeconds':time.monotonic()-start,'result':ref(output),'adapter':ref(adapter),'log':ref(log)})
    if before!=[ref(p) for p in paths]:raise ValueError('Source/input changed')
    result={'schema':'l20_maintained_observer_tail_controls/1','passed':True,'nativeExecuted':False,'gameExecuted':False,'guardExecuted':False,'sourceAndDependenciesStable':True,'inputs':before,'commands':rows}
    out=a.work/'RESULT.json';out.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(ref(out)))
if __name__=='__main__':main()
