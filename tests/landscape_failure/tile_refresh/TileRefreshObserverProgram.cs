using System;
using System.IO;
using System.Text.Json;
internal static class TileRefreshObserverProgram
{
    private static int Main(string[] args)
    {
        if(args.Length!=1 || !Path.IsPathRooted(args[0]))throw new ArgumentException("One fresh absolute owned result path required.");
        if(File.Exists(args[0]))throw new InvalidOperationException("Fresh result required.");
        TileRefreshProviderFixture.Reset();
        var legacy=NativeObserverProbe.Run();
        var current=TileRefreshConsumerChecks.Run();
        if(legacy.Rows.Count!=11 || current.Rows.Count!=17)throw new InvalidOperationException("Exact retained/new controlled case roster changed.");
        bool passed=legacy.Passed && current.Passed;
        foreach(var row in legacy.Rows)Console.WriteLine((row.Passed?"PASS ":"FAIL ")+row.Name);
        foreach(var row in current.Rows)Console.WriteLine((row.Passed?"PASS ":"FAIL ")+row.Name);
        var result=new { schema="landscape-shared-tile-refresh-consumer-checks/1",passed,
            legacyObserver=legacy,consumer=current,nativeGuardExecuted=false,nativeDetoursExecuted=false,
            gameExecuted=false,installed=false,scope="Actual adapter and observer with exactly two frozen test-only native-guard substitutions; actual parent/brush/AcceptTerrainCell source with controlled provider/hook/API/Unity/art leaves. Legacy-before-Original versus shared-after-Original is a contract contrast, not a reproduced old-product bug." };
        File.WriteAllText(args[0],JsonSerializer.Serialize(result,new JsonSerializerOptions { IncludeFields=true,WriteIndented=true })+"\n");
        Console.WriteLine("LANDSCAPE_TILE_REFRESH_CONSUMER passed="+passed+" legacy=11 consumer=17 guards=false native=false");
        return passed?0:1;
    }
}
