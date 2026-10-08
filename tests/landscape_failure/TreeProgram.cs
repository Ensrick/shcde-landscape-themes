using System;
using System.IO;
using System.Linq;
using System.Text.Json;
using LandscapeThemes;
using SHCDESE.API;
using SHCDESE.EventAPI;
using SHCDESE.Interop;
using SHCDESE.Interop.Enums;

static class TreeProgram
{
    static int passed,failed;
    static JsonElement cases;
    static void Check(bool b,string text){if(!b)throw new Exception(text);}
    static GameVegetation Read(JsonElement s)=>new GameVegetation {
        r_AliveState=s.GetProperty("alive").GetUInt16(),r_VegetationType=(VegetationType)s.GetProperty("type").GetUInt16(),
        r_GlobalId=s.GetProperty("global").GetUInt32(),r_TilePositionX=s.GetProperty("x").GetUInt16(),r_TilePositionY=s.GetProperty("y").GetUInt16()};
    static void Put(JsonElement c){GameVegetationManagerAPI.Entries[c.GetProperty("returnedSlot").GetInt32()]=Read(c.GetProperty("actual"));GameVegetationManagerAPI.Entries[c.GetProperty("preceding").GetProperty("slot").GetInt32()]=Read(c.GetProperty("preceding"));}
    static void Create(int id,EventHookPhase phase=EventHookPhase.Post,int? x=null){
        var v=GameVegetationManagerAPI.Entries[id];
        VegetationR3EventHooks.OnVegetationCreate.Raise(new VegCreate{Phase=phase,ReturnValue=id,TileX=(ushort)(x??v.r_TilePositionX),TileY=v.r_TilePositionY,VegetationType=v.r_VegetationType});
    }
    static PlacementPalettes Fresh(){
        VegetationR3EventHooks.OnVegetationCreate.Clear();VegetationR3EventHooks.OnVegetationDelete.Clear();
        BuildingR3EventHooks.OnBuildingSpawn.Clear();BuildingR3EventHooks.OnBuildingDelete.Clear();
        GameVegetationManagerAPI.Reset();TreeFixture.Hooks.Clear();TreeFixture.Edit=null;TreeFixture.Growth=null;TreeFixture.EditorCalls=TreeFixture.GrowthCalls=0;
        ThemeButton.InEditor=true;RuntimeDiagnostics.Counts.Clear();
        return new PlacementPalettes(new BepInEx.Logging.ManualLogSource(),new ThemeState(),new SHCDESE.API.LowLevel.CrusaderLibraryLoadContext());
    }
    static void Test(string name,Action<PlacementPalettes> run){var p=Fresh();try{run(p);passed++;Console.WriteLine("PASS "+name);}catch(Exception ex){failed++;Console.WriteLine("FAIL "+name+": "+ex.Message);}}
    static void Place(PlacementPalettes p,JsonElement c,string palette){Put(c);p.Map.Select(palette);TreeFixture.Edit=()=>Create(c.GetProperty("returnedSlot").GetInt32());Check(TreeFixture.Place()==9001,"native return changed");}
    static int Main(string[] args){
        using var j=JsonDocument.Parse(File.ReadAllText(args[0]));cases=j.RootElement.GetProperty("cases");
        foreach(var c in cases.EnumerateArray()) Test("actual native slot "+c.GetProperty("returnedSlot"),p=>{
            Place(p,c,PaletteMap.Byzantine);var v=Read(c.GetProperty("actual"));
            Check(p.ThemedTree(v.r_TilePositionX,v.r_TilePositionY,70),"new tree style missing: API preceding slot rejected");
            Check(TreeFixture.EditorCalls==1&&p.Map.Count==1,"native forwarding/record count");
        });
        Test("native delete removes actual tree, preserves neighbour",p=>{
            Put(cases[1]);var v=GameVegetationManagerAPI.Entries[7];
            p.Map.Place('T',v.r_TilePositionX,v.r_TilePositionY,2,PaletteMap.Byzantine);p.Map.Place('T',222,223,2,PaletteMap.Byzantine);
            GameVegetationManagerAPI.Entries[6]=new GameVegetation{r_AliveState=1,r_GlobalId=32,r_VegetationType=VegetationType.Palm,r_TilePositionX=222,r_TilePositionY=223};
            VegetationR3EventHooks.OnVegetationDelete.Raise(new VegDelete{Phase=EventHookPhase.Pre,VegetationId=7});
            Check(!p.ThemedTree(v.r_TilePositionX,v.r_TilePositionY,70)&&p.ThemedTree(222,223,70),"delete read preceding tree");
        });
        Test("growth inherits parent instead of current menu",p=>{
            Put(cases[1]);var v=GameVegetationManagerAPI.Entries[7];p.Map.Place('T',v.r_TilePositionX,v.r_TilePositionY,2,PaletteMap.Byzantine);
            GameVegetationManagerAPI.Entries[8]=new GameVegetation{r_AliveState=1,r_GlobalId=12,r_VegetationType=VegetationType.Palm,r_TilePositionX=300,r_TilePositionY=301};
            p.Map.Select(PaletteMap.Desert);TreeFixture.Growth=()=>Create(8);
            Check(TreeFixture.Grow(7)==8001&&TreeFixture.GrowthCalls==1,"growth native return/cadence");Check(p.ThemedTree(300,301,70),"offspring lost parent style");
        });
        Test("mixed trees persist and selection preserves existing placements",p=>{
            Place(p,cases[0],PaletteMap.Byzantine);var a=Read(cases[0].GetProperty("actual"));
            Place(p,cases[1],PaletteMap.Desert);var b=Read(cases[1].GetProperty("actual"));
            byte[] before=p.Map.Save();p.Map.Select(PaletteMap.Byzantine);Check(before.SequenceEqual(p.Map.Save()),"selection rewrote map");
            ModSaveDataAPI.Instance.Load(ModSaveDataAPI.Instance.Save(null),null);
            Check(p.ThemedTree(a.r_TilePositionX,a.r_TilePositionY,70)&&!p.ThemedTree(b.r_TilePositionX,b.r_TilePositionY,70),"mixed styles not restored");
        });
        Test("pre event cannot record",p=>{Put(cases[1]);p.Map.Select(PaletteMap.Byzantine);TreeFixture.Edit=()=>Create(7,EventHookPhase.Pre);TreeFixture.Place();Check(p.Map.Count==0,"pre recorded");});
        Test("failed zero return cannot record",p=>{p.Map.Select(PaletteMap.Byzantine);TreeFixture.Edit=()=>VegetationR3EventHooks.OnVegetationCreate.Raise(new VegCreate{Phase=EventHookPhase.Post,ReturnValue=0});TreeFixture.Place();Check(p.Map.Count==0,"failed spawn recorded");});
        Test("blocked editor placement cannot recolor existing tree",p=>{Put(cases[1]);var v=Read(cases[1].GetProperty("actual"));p.Map.Place('T',v.r_TilePositionX,v.r_TilePositionY,2,PaletteMap.Desert);p.Map.Select(PaletteMap.Byzantine);TreeFixture.Place();Check(!p.ThemedTree(v.r_TilePositionX,v.r_TilePositionY,70),"blocked placement repainted");});
        Test("map loading excludes create records",p=>{Put(cases[1]);p.BeginMap();p.Map.Select(PaletteMap.Byzantine);TreeFixture.Edit=()=>Create(7);TreeFixture.Place();Check(p.Map.Count==0,"loading recorded");p.EndMap();});
        Test("mismatched coordinates exclude record",p=>{Put(cases[1]);p.Map.Select(PaletteMap.Byzantine);TreeFixture.Edit=()=>Create(7,x:999);TreeFixture.Place();Check(p.Map.Count==0,"mismatch recorded");});
        Test("huge native return fails closed without exception",p=>{TreeFixture.Edit=()=>VegetationR3EventHooks.OnVegetationCreate.Raise(new VegCreate{Phase=EventHookPhase.Post,ReturnValue=long.MaxValue});TreeFixture.Place();Check(p.Map.Count==0,"invalid ID recorded");});
        Test("deleted slot cannot record even with old coordinates",p=>{Put(cases[1]);GameVegetationManagerAPI.Entries[7].r_AliveState=0;TreeFixture.Edit=()=>Create(7);TreeFixture.Place();Check(p.Map.Count==0,"dead slot recorded");});
        Test("exception restores editor scope and forwards once",p=>{p.Map.Select(PaletteMap.Byzantine);TreeFixture.Edit=()=>throw new Exception("injected native boundary");try{TreeFixture.Place();}catch(System.Reflection.TargetInvocationException){}Put(cases[1]);Create(7);var v=Read(cases[1].GetProperty("actual"));Check(!p.ThemedTree(v.r_TilePositionX,v.r_TilePositionY,70)&&TreeFixture.EditorCalls==1,"editor scope leaked");});
        Test("legacy native palm remains native",p=>{Put(cases[1]);Create(7);var v=Read(cases[1].GetProperty("actual"));Check(!p.ThemedTree(v.r_TilePositionX,v.r_TilePositionY,70),"legacy palm changed");});
        Test("tree fix preserves ground records",p=>{p.Map.Place('G',120,140,0,PaletteMap.Byzantine);p.Map.Place('G',121,140,0,PaletteMap.Desert);Place(p,cases[1],PaletteMap.Byzantine);Check(p.ThemedGround(120,140)&&!p.ThemedGround(121,140),"tree affected ground");});
        Test("production placed tree final sprite and material assignment",p=>{
            Place(p,cases[1],PaletteMap.Byzantine);var v=Read(cases[1].GetProperty("actual"));TreeRenderFixture.Setup(v.r_TilePositionX,v.r_TilePositionY,out var m,out var art);
            TreeRenderFixture.Draw(m);Check(m.Pixie(42).sprRenderer.sprite.name.StartsWith("byzantine:"),"actual world draw stayed native");
            Check((string)m.Pixie(42).sprRenderer.sharedMaterial=="private-tree"&&TreeRenderFixture.NativeDraws==1&&TreeRenderFixture.NativeBodyDraws==1,"forwarding/material failed");
        });
        Test("world identity uses logical tile at all four rotations",p=>{
            Place(p,cases[1],PaletteMap.Byzantine);var v=Read(cases[1].GetProperty("actual"));TreeRenderFixture.Setup(v.r_TilePositionX,v.r_TilePositionY,out var m,out var art);
            foreach(Enums.Dircs d in Enum.GetValues<Enums.Dircs>()){m.Rotation=d;TreeRenderFixture.Draw(m);Check(m.Pixie(42).sprRenderer.sprite.name.EndsWith(d.ToString()),"rotation routing failed");}
            Check(art.Calls.All(c=>c.Item3==v.r_TilePositionX&&c.Item4==v.r_TilePositionY),"display coordinates mistaken for identity");
        });
        Test("world native tree is protected while ghost selection is Byzantine",p=>{
            Place(p,cases[1],PaletteMap.Desert);var v=Read(cases[1].GetProperty("actual"));p.Map.Select(PaletteMap.Byzantine);var swap=TreeRenderFixture.Setup(v.r_TilePositionX,v.r_TilePositionY,out var m,out var art);
            TreeRenderFixture.Draw(m);swap.Update();Check(m.Pixie(42).sprRenderer.sprite.name=="native:70:1","world tree followed ghost/menu");
            var ghost=new UnityEngine.SpriteRenderer();TreeFixture.Hooks["SetBodySprite"].DynamicInvoke(ghost,70,1,0,false,0,0);Check(ghost.sprite.name.StartsWith("byzantine:"),"ghost failed independent selection");
        });
        Test("missing tree art preserves original final sprite",p=>{
            Place(p,cases[1],PaletteMap.Byzantine);var v=Read(cases[1].GetProperty("actual"));TreeRenderFixture.Setup(v.r_TilePositionX,v.r_TilePositionY,out var m,out var art);art.Loaded=false;
            TreeRenderFixture.Draw(m);Check(m.Pixie(42).sprRenderer.sprite.name=="native:70:1","missing art changed native output");
        });
        Test("native harvest image and shadow handoff preserved",p=>{
            Place(p,cases[1],PaletteMap.Byzantine);var v=Read(cases[1].GetProperty("actual"));TreeRenderFixture.Setup(v.r_TilePositionX,v.r_TilePositionY,out var m,out var art);
            TreeRenderFixture.Draw(m,117);Check(m.Pixie(42).sprRenderer.sprite.name.StartsWith("byzantine:70:117:"),"harvest image lost");
            TreeFixture.Hooks["addUpdateFly"].DynamicInvoke(m,10042,40,41,40,41,0f,70,117,0,0,0,0,0,0);
            var c=m.Fly(10042).sprRenderer.color;Check(c.r==0&&c.g==0&&c.b==0&&c.a==1,"shadow tint/alpha changed");
        });
        Console.WriteLine("TREE_PLACEMENT passed="+passed+" failed="+failed);return failed==0?0:1;
    }
}
