using System;
using System.IO;
using BepInEx;
using LandscapeFramework.Game;

namespace GreekLandscape;

[BepInPlugin(GreekIdentity.Plugin,GreekIdentity.Name,"0.1.0")]
[BepInDependency(GreekIdentity.Framework,GreekIdentity.MinimumFrameworkVersion)]
public sealed class GreekPlugin : BaseUnityPlugin
{
    private static bool initialized;
    private void Awake()
    {
        if(initialized)return;
        initialized=true; // process lifetime: destroying the Unity shell is not unload
        bool preview=Config.Bind("Development","EnableEditorPreview",false,
            "Register a supplied Greek editor presentation pack. Framework0.3.1 cannot paint third-party landscapes yet.").Value;
        string directory=Config.Bind("Content","EditorPackDirectory",Path.Combine(Path.GetDirectoryName(Info.Location)!,"Greek"),
            "Directory containing the Greek landscape.json and its verified graphics. Originals are not moved.").Value;
        var version=typeof(LandscapeFrameworkApi).Assembly.GetName().Version;
        if(version==null || version<new Version(0,3,1,0))
        { Logger.LogError("GREEK_SETUP state=unsupported_framework required=0.3.1 world_ready=false");return; }
        RegistrationResult result=GreekRegistration.Attempt(preview,directory,LandscapeFrameworkApi.TryRegisterEditorPack);
        Logger.LogInfo("GREEK_SETUP state="+result.State+" name=Greek template="+GreekIdentity.Template+" framework="+version+" world_ready=false reason="+result.Reason);
    }
}
