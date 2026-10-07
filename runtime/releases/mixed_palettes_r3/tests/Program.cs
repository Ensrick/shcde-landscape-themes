using System;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using LandscapeThemes;

static class Program
{
    static int passed;
    static void Check(bool value, string description) { if (!value) throw new Exception(description); Console.WriteLine("PASS " + description); passed++; }
    static void Main()
    {
        var map = new PaletteMap();
        var mixed = new PaletteMap();
        mixed.Select("byzantine");
        foreach(var cell in new[]{(10,10),(11,10),(10,11)}) mixed.Place('G',cell.Item1,cell.Item2,0,mixed.Selected);
        mixed.Place('T',11,11,2,mixed.Selected); mixed.Place('B',12,11,34,mixed.Selected);
        byte[] greek = mixed.Save();int mixedRevision=mixed.Revision;
        mixed.Select("desert");
        Check(greek.SequenceEqual(mixed.Save()) && mixed.Revision==mixedRevision,"unified landscape selection preserves all ground/object/building bytes");
        mixed.Place('G',12,10,0,mixed.Selected);mixed.Place('T',12,12,2,mixed.Selected);mixed.Place('B',13,11,34,mixed.Selected);
        var mixedReload = new PaletteMap();mixedReload.Load(mixed.Save());
        Check(mixedReload.Resolve('G',10,10,0,"desert")=="byzantine" && mixedReload.Resolve('G',12,10,0,"byzantine")=="desert" && mixedReload.Resolve('G',11,11,0,"desert")=="desert","adjacent landscapes survive reload; unpainted and skipped neighbours keep legacy ground");
        Check(mixedReload.Resolve('T',11,11,2,"desert")=="byzantine" && mixedReload.Resolve('T',12,12,2,"byzantine")=="desert" && mixedReload.Resolve('B',12,11,34,"desert")=="byzantine" && mixedReload.Resolve('B',13,11,34,"byzantine")=="desert","objects and houses coexist independently of terrain and selected menu");
        mixedReload.Select("desert");mixedReload.Place('G',10,10,0,mixedReload.Selected);
        Check(mixedReload.Resolve('G',10,10,0,"byzantine")=="desert" && mixedReload.Resolve('G',11,10,0,"desert")=="byzantine","same-semantic-type repaint changes only the explicitly repainted cell");
        mixedReload.Remove('B',12,11);mixedReload.Place('B',12,11,34,"desert");
        Check(mixedReload.Resolve('B',12,11,34,"byzantine")=="desert" && mixedReload.Resolve('G',12,11,0,"byzantine")=="byzantine","demolition/rebuild resets building style while preserving ground underneath");
        Check(map.Resolve('T', 30, 50, 2, "byzantine") == "byzantine", "legacy map defaults survive missing explicit metadata");
        map.Place('T', 30, 50, 2, "desert"); map.Place('T', 31, 50, 2, "byzantine");
        byte[] initial = map.Save(); int revision = map.Revision;
        map.Select("byzantine"); map.Select("desert");
        Check(map.Revision == revision && initial.SequenceEqual(map.Save()), "menu selection cannot repaint or modify saved placements");
        var loaded = new PaletteMap(); loaded.Load(initial);
        Check(loaded.Resolve('T', 30, 50, 2, "byzantine") == "desert" && loaded.Resolve('T', 31, 50, 2, "desert") == "byzantine", "native palm and oak coexist through serialization");
        Check(loaded.Resolve('T', 31, 50, 3, "desert") == "desert", "different semantic species cannot inherit stale tree identity");
        loaded.Remove('T',31,50); loaded.Place('T',31,50,2,"desert");
        Check(loaded.Resolve('T',31,50,2,"byzantine") == "desert", "delete and same-coordinate native replant clear old oak");
        map.Place('T',32,50,2,map.Resolve('T',31,50,2,"desert"));
        Check(map.Resolve('T',32,50,2,"desert") == "byzantine", "descendant uses parent appearance independently of selected menu");
        map.Place('G',31,50,0,"desert");map.Place('B',31,50,12,"byzantine");
        Check(map.Resolve('G',31,50,0,"byzantine") == "desert" && map.Resolve('B',31,50,12,"desert") == "byzantine", "terrain building and tree namespaces cannot collide");
        map.Place('T',100,100,2,"future_palette");var future = new PaletteMap();future.Load(map.Save());
        Check(future.Resolve('T',100,100,2,"byzantine") == "desert" && future.Save().SequenceEqual(map.Save()), "unknown catalogue IDs preserved with visible native fallback");
        byte[] valid = map.Save(); bool rejected=false;
        try { map.Load(valid.Take(valid.Length-1).ToArray()); } catch (EndOfStreamException) { rejected=true; }
        Check(rejected && map.Save().SequenceEqual(valid), "truncated load is atomic and cannot corrupt existing map");
        rejected=false;try { map.Load(valid.Concat(new byte[]{1}).ToArray()); } catch (InvalidDataException) { rejected=true; }
        Check(rejected, "trailing bytes rejected");
        rejected=false;try { map.Place('T',-1,4,2,"desert"); } catch (ArgumentOutOfRangeException) { rejected=true; }
        Check(rejected, "invalid coordinates rejected");
        Parallel.For(0,1000,i => { map.Place('G',i%400,i/400,0,i%2==0?"desert":"byzantine"); new PaletteMap().Load(map.Save()); });
        Check(map.Count>=1000,"concurrent save callbacks cannot tear placement metadata");
        map.Clear();Check(map.Count==0 && map.Selected=="desert", "new/load/unload reset selection and identities");
        map.Place('T',10,10,2,"future_palette"); map.CaptureDefault('T',10,10,2,"byzantine");
        map.CaptureDefault('T',11,10,2,"desert"); map.CaptureDefault('T',11,10,2,"byzantine");
        Check(map.Resolve('T',11,10,2,"byzantine")=="desert" && System.Text.Encoding.UTF8.GetString(map.Save()).Contains("future_palette"),"ground change snapshot preserves existing/unknown appearances");
        var playback = new FallPlayback();
        Check(playback.Sample(101,0)==0 && playback.Sample(101,1)==0,"fall starts at upright pose and cannot predict unobserved progress");
        Check(playback.Sample(102,2)==0 && playback.Sample(102,3)>0 && playback.Sample(102,3)<7,"intermediate poses behind observed native progress");
        Check(playback.Sample(102,200)==7,"unchanged native image bounds visual progress");
        for(int step=2;step<8;step++) { playback.Sample(101+step,step*2); playback.Sample(101+step,step*2+2); }
        Check(playback.Sample(108,20)==48 && playback.Sample(109,20)==-1,"settled endpoint and immediate harvest handoff");
        Check(playback.Sample(101,21)==0,"reused coordinate resets next tree fall");
        var small=new FallPlayback();small.Sample(140,0);
        for(int step=1;step<6;step++) { small.Sample(140+step,step*2);small.Sample(140+step,step*2+2); }
        Check(small.Sample(145,20)==195 && small.Sample(146,20)==-1,"sapling six-phase fall has full endpoint and harvest handoff");
        Check(!FallPlayback.Decode(100,out _,out _,out _) && !FallPlayback.Decode(117,out _,out _,out _) && !FallPlayback.Decode(138,out _,out _,out _),"wind and harvesting indices never mistaken for falling");
        var clock=new TreeRenderClock();clock.Read(10,0,false);double moving=clock.Read(10,.025,false);
        Check(moving>10 && moving<11 && clock.Read(10,5,true)==moving && clock.Read(10,6,true)==moving,"render clock freezes during pause and never advances beyond one tick");
        Check(clock.Read(10,6.001,false)>=moving && clock.Read(11,6.02,false)>=11 && clock.Read(0,7,false)<1,"clock resume stays monotonic and a new map resets it");
        Console.WriteLine("PALETTE_TESTS_OK " + passed);
    }
}
