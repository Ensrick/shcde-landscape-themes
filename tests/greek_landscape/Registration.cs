using System;
using System.IO;
using GreekLandscape;
internal static class Program
{
    static int checks;
    static void Check(bool yes,string note){if(!yes)throw new Exception(note);checks++;}
    static void Main()
    {
        string directory=Path.Combine(Path.GetTempPath(),"greek-registration-"+Guid.NewGuid().ToString("N"));Directory.CreateDirectory(directory);
        try
        {
            int calls=0;string? owner=null,received=null;
            bool Register(string id,string path,out string reason){calls++;owner=id;received=path;reason="";return true;}
            Check(GreekRegistration.Attempt(false,directory,Register).State=="prepared" && calls==0,"default never registers incomplete menu");
            Check(GreekRegistration.Attempt(true,directory,Register).State=="waiting_for_pack" && calls==0,"missing pack preserves native controls");
            string manifest=Path.Combine(directory,"landscape.json");
            File.WriteAllText(manifest,"{\"schema\":1,\"id\":\"ensrick:greek\",\"label\":\"Greek\"}");
            var result=GreekRegistration.Attempt(true,directory,Register);
            Check(result.State=="editor_preview_registered" && calls==1 && owner==GreekIdentity.Plugin && received==directory,"exact public registration once");
            Check(!result.WorldReady,"presentation success is not painting readiness");
            File.WriteAllText(manifest,"{\"schema\":1,\"id\":\"sh1de:european\",\"label\":\"Greek\"}");
            Check(GreekRegistration.Attempt(true,directory,Register).State=="invalid_pack" && calls==1,"wrong identity rejected before framework");
            File.WriteAllText(manifest,"{\"schema\":1,\"id\":\"ensrick:greek\",\"label\":\"Byzantine\"}");
            Check(GreekRegistration.Attempt(true,directory,Register).State=="invalid_pack" && calls==1,"wrong label rejected");
            File.WriteAllText(manifest,"{\"schema\":2,\"id\":\"ensrick:greek\",\"label\":\"Greek\"}");
            Check(GreekRegistration.Attempt(true,directory,Register).State=="invalid_pack","unsupported schema");
            File.WriteAllText(manifest,"{\"schema\":1,\"id\":\"ensrick:greek\",\"label\":\"Greek\"}");
            bool Refuse(string id,string path,out string reason){reason="framework not initialized";return false;}
            Check(GreekRegistration.Attempt(true,directory,Refuse).State=="registration_refused","framework refusal retained");
            File.WriteAllText(manifest,"malformed");Check(GreekRegistration.Attempt(true,directory,Register).State=="invalid_pack","malformed metadata does not escape");
            File.WriteAllText(manifest,new string('x',1024*1024+1));Check(GreekRegistration.Attempt(true,directory,Register).State=="invalid_pack","oversized metadata refused");
            Console.WriteLine("GREEK_REGISTRATION_OK "+checks+"; public API boundary simulated, no game launch or painting claim");
        }
        finally{File.Delete(Path.Combine(directory,"landscape.json"));Directory.Delete(directory);}
    }
}
