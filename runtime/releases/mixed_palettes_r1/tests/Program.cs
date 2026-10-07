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
        Console.WriteLine("PALETTE_TESTS_OK " + passed);
    }
}
