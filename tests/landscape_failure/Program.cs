using System;
using System.IO;
using System.Linq;
using LandscapeThemes;
using UnityEngine;
using BepInEx.Logging;

static class Program {
    static int failures, passed;
    static void Require(bool value,string description) { if(!value) throw new Exception(description); }
    static void Test(string name,Action<Fixture> test) {
        using var f=new Fixture();
        try { test(f);passed++;Console.WriteLine("PASS "+name); }
        catch(Exception ex) { failures++;Console.WriteLine("FAIL "+name+": "+ex.Message); }
    }
    static int Main() {
        Test("loader exists before sprite arrays: no lookup, no permanent failure",f=>{
            var art=f.Art();f.Loader.spritesLoaded=false;
            Require(!art.TryLoad(),"premature load succeeded");
            Require(f.Loader.Lookups==0,"production loader looked up unavailable sprite arrays");
            Require(art.Available,"startup permanently poisoned art");
        });
        Test("premature call then actual sprites: same art object recovers",f=>{
            var art=f.Art();f.Loader.spritesLoaded=false;art.TryLoad();
            f.Ready();Require(art.TryLoad(),"art stays disabled after stock sprites arrive");
            Require(art.GroundForward.Count==2,"complete terrain was not published");
        });
        Test("absent loader then present ready loader recovers",f=>{
            var art=f.Art();spriteLoader.instance=null;Require(!art.TryLoad(),"null loader accepted");
            spriteLoader.instance=f.Loader;f.Ready();Require(art.TryLoad(),"null loader poisoned later readiness");
        });
        Test("ready loader with genuinely missing stock fails permanently",f=>{
            var art=f.Art();f.Loader.spritesLoaded=true;
            Require(!art.TryLoad()&&!art.Available,"missing stock silently accepted");
            Require(art.Forward.Count==0&&art.Reverse.Count==0,"failed mappings leaked");
        });
        Test("terrain failure does not publish successful macro subset",f=>{
            f.Ready();f.Loader.Frames.Remove((2,1));var art=f.Art();
            Require(!art.TryLoad(),"missing terrain accepted");
            Require(art.Forward.Count==0&&art.Reverse.Count==0&&art.GroundForward.Count==0,"partial mappings survive failed transaction");
        });
        Test("one missing macro among valid ones rejects incomplete package",f=>{
            f.Ready();f.SecondMacro();f.Loader.Frames.Remove((55,154));var art=f.Art();
            Require(!art.TryLoad()&&!art.Available,"missing macro was silently skipped");
        });
        Test("all macro atlas rectangles must retain dimensions",f=>{
            f.Ready();f.SecondMacro();Texture2D.RescaleLast=true;var art=f.Art();
            Require(art.TryLoad(),"unscaled per-frame fallback unavailable");
            Require(art.Forward.All(p=>p.Key.rect.width==p.Value.rect.width&&p.Key.rect.height==p.Value.rect.height),"macro geometry changed");
            Require(art.Forward[f.Loader.Frames[(55,153)]].texture.width==64&&art.Forward[f.Loader.Frames[(55,154)]].texture.width==64,
                "rescaled last frame was silently packed instead of fallback");
        });
        Test("geometry source mismatch rejects and clears ground maps",f=>{
            f.Ready();File.WriteAllText(Path.Combine(f.Root,"terrain","frames.tsv"),"2\t1\t2\t1\tunused\t63\t32\t0.5\t0\t64\n");
            var art=f.Art();Require(!art.TryLoad(),"source size mismatch accepted");
            Require(art.Forward.Count==0&&art.Reverse.Count==0,"failed native-source validation leaked macros");
        });
        Test("ready successful load is cached and geometry is preserved",f=>{
            f.Ready();var art=f.Art();Require(art.TryLoad(),"valid package failed");
            var original=art.Forward.Values.ToArray();Require(art.TryLoad(),"cached load failed");
            Require(original.SequenceEqual(art.Forward.Values),"cached call rebuilt art");
            Require(art.Forward.All(p=>p.Key.pivot.x==p.Value.pivot.x&&p.Key.pivot.y==p.Value.pivot.y&&p.Key.pixelsPerUnit==p.Value.pixelsPerUnit),"pivot/PPU drift");
        });
        Test("bad PNG fails closed without publishing partial macro maps",f=>{
            f.Ready();File.WriteAllBytes(Path.Combine(f.Root,"terrain","one.png"),new byte[]{0});var art=f.Art();
            Require(!art.TryLoad()&&art.Forward.Count==0,"corrupt terrain leaked successful macros");
        });
        Console.WriteLine($"RESULT passed={passed} failed={failures}; actual production art source, controlled Unity boundary; no live-game verification");
        return failures==0?0:1;
    }
    sealed class Fixture : IDisposable {
        internal readonly string Root=Path.Combine(Path.GetTempPath(),"landscape-art-regression-"+Guid.NewGuid().ToString("N"));
        internal readonly spriteLoader Loader=new();
        internal readonly ManualLogSource Log=new();
        internal Fixture() {
            Directory.CreateDirectory(Path.Combine(Root,"terrain"));Directory.CreateDirectory(Path.Combine(Root,"buildings"));
            File.WriteAllText(Path.Combine(Root,"frames.tsv"),"tile_land_macros\t153\tmacro.png\t64\t32\n");
            File.WriteAllText(Path.Combine(Root,"terrain","frames.tsv"),"2\t1\t0\t0\tone.png\t64\t32\t0.5\t0\t64\n");
            Pixels(Path.Combine(Root,"macro.png"));Pixels(Path.Combine(Root,"terrain","one.png"));
            spriteLoader.instance=Loader;Texture2D.RescaleLast=false;
        }
        static void Pixels(string path)=>File.WriteAllBytes(path,BitConverter.GetBytes(64).Concat(BitConverter.GetBytes(32)).ToArray());
        internal void Ready() { Loader.spritesLoaded=true;Loader.Frames[(55,153)]=Stock();Loader.Frames[(2,1)]=Stock(); }
        internal void SecondMacro() { File.AppendAllText(Path.Combine(Root,"frames.tsv"),"tile_land_macros\t154\tmacro.png\t64\t32\n");Loader.Frames[(55,154)]=Stock(); }
        static Sprite Stock()=>Sprite.Create(new Texture2D(64,32,TextureFormat.RGBA32,false),new Rect(0,0,64,32),new Vector2(.5f,0),64,0,SpriteMeshType.FullRect);
        internal ThemeArt Art()=>new(Log,"byzantine",Root);
        public void Dispose() {
            // No recursive deletion, per shared-checkout rule. Only exact fixture-owned leaves.
            foreach(string path in Directory.EnumerateFiles(Root,"*",SearchOption.AllDirectories)) File.Delete(path);
            Directory.Delete(Path.Combine(Root,"terrain"));Directory.Delete(Path.Combine(Root,"buildings"));Directory.Delete(Root);
            spriteLoader.instance=null;Texture2D.RescaleLast=false;
        }
    }
}
