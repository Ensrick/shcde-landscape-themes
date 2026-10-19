using System;
using System.IO;
using System.Text.Json;

internal static class StartupProgram
{
    private static int Main(string[] args)
    {
        if(args.Length!=1)throw new ArgumentException("Supply one fresh owned result path.");
        if(File.Exists(args[0]))throw new InvalidOperationException("Fresh result required.");
        var result=Probe.Run();
        File.WriteAllText(args[0],JsonSerializer.Serialize(result,new JsonSerializerOptions { IncludeFields=true,WriteIndented=true })+"\n");
        Console.WriteLine("STARTUP_TRANSACTION_CHECKS passed="+result.Passed+" rows="+result.Rows.Count+" native=false game=false");
        return result.Passed?0:1;
    }
}
