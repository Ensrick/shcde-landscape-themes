using System;
using System.IO;
using System.Text.Json;

namespace GreekLandscape;

internal static class GreekIdentity
{
    internal const string Plugin = "Ensrick.GreekLandscape";
    internal const string Name = "Greek";
    internal const string Template = "ensrick:greek";
    internal const string Framework = "Ensrick.LandscapeFramework";
    internal const string MinimumFrameworkVersion = "0.3.1";
}

internal readonly struct RegistrationResult
{
    internal string State { get; }
    internal string Reason { get; }
    // 0.3.1's public consumer API registers presentation, not a world provider.
    internal bool WorldReady => false;
    internal RegistrationResult(string state,string reason){State=state;Reason=reason;}
}

internal static class GreekRegistration
{
    internal delegate bool RegisterEditorPack(string owner,string directory,out string reason);
    internal static RegistrationResult Attempt(bool preview,string directory,RegisterEditorPack register)
    {
        if(!preview)return new RegistrationResult("prepared","Menu preview is disabled; Greek world-provider support is not available in framework0.3.1.");
        try
        {
            string path=Path.Combine(directory,"landscape.json");
            if(!File.Exists(path))return new RegistrationResult("waiting_for_pack","A prepared Greek editor pack is required; no native tools were changed.");
            if(new FileInfo(path).Length>1024*1024)throw new FormatException("Greek editor definition exceeds1MiB.");
            using(var document=JsonDocument.Parse(File.ReadAllText(path)))
            {
                var root=document.RootElement;
                if(root.GetProperty("schema").GetInt32()!=1 || root.GetProperty("id").GetString()!=GreekIdentity.Template || root.GetProperty("label").GetString()!=GreekIdentity.Name)
                    throw new FormatException("Expected schema1, id ensrick:greek and label Greek.");
            }
            // The framework validates the graphics, GUI crops, safe paths and game
            // fingerprint. Never access its private registry or install our own hooks.
            if(!register(GreekIdentity.Plugin,directory,out string reason))return new RegistrationResult("registration_refused",reason);
            return new RegistrationResult("editor_preview_registered","Presentation registered only; painting requires the generic framework world-provider API.");
        }
        catch(Exception error){return new RegistrationResult("invalid_pack",error.Message);}
    }
}
