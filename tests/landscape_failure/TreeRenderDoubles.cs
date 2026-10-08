// Renderer/cache boundary only. Full production TreeSwap is compiled and its
// real hook replacements invoked. No GPU, PNG decoding or detour execution.
using System;
using System.Collections.Generic;
using UnityEngine;
namespace UnityEngine {
    public class Sprite { public string name;public Sprite(string n){name=n;} }
    public class SpriteRenderer { public Sprite sprite;public object sharedMaterial;public Color color=new(1,1,1,1); }
    public struct Color { public float r,g,b,a;public Color(float r,float g,float b,float a){this.r=r;this.g=g;this.b=b;this.a=a;} }
    public static class Mathf {public static float Clamp01(float x)=>Math.Min(1,Math.Max(0,x));}
    public static class Time {public static float unscaledTime=>0;}
}
namespace Enums {public enum Dircs {North,East,South,West} }
public class GameSprite {public SpriteRenderer sprRenderer=new();public int mapX,mapY,objectID,transparency,type,state,colour;}
public class Pixie:GameSprite{} public class Fly:GameSprite{} public class Org:GameSprite{}
public class TestTile {public int gameMapX,gameMapY;}
public class GameMap {
    public static GameMap instance;public Enums.Dircs Rotation;public TestTile Tile;
    private readonly Dictionary<int,Pixie> pixies=new();private readonly Dictionary<int,Fly> flies=new();private readonly Dictionary<int,Org> orgs=new();
    public Enums.Dircs CurrentRotation()=>Rotation;
    public TestTile getMapTile(int x,int y)=>Tile;
    public Pixie Pixie(int id)=>pixies[id];public Fly Fly(int id)=>flies[id];
    public void addUpdatePixie(int id,int x,int y,int tx,int ty,float h,int file,int image,bool hi,int transparency,int delay,int colour){
        TreeRenderFixture.NativeDraws++;if(!pixies.TryGetValue(id,out var p))pixies[id]=p=new Pixie();Set(p,id,x,y,file,image,colour,transparency);
    }
    public void addUpdateFly(int id,int x,int y,int tx,int ty,float h,int file,int image,int colour,int transparency,int delay,int kind,int info,int data){
        TreeRenderFixture.NativeDraws++;if(!flies.TryGetValue(id,out var p))flies[id]=p=new Fly();Set(p,id,x,y,file,image,colour,transparency);
    }
    public void addUpdateOrg(int id,int x,int y,float h,int file,int image,int colour,int transparency){
        TreeRenderFixture.NativeDraws++;if(!orgs.TryGetValue(id,out var p))orgs[id]=p=new Org();Set(p,id,x,y,file,image,colour,transparency);
    }
    private static void Set(GameSprite p,int id,int x,int y,int file,int image,int colour,int transparency){
        p.mapX=x;p.mapY=y;p.objectID=id;p.type=file;p.state=image;p.colour=colour;p.transparency=transparency;
        TreeFixture.Hooks["SetBodySprite"].DynamicInvoke(p.sprRenderer,file,image,colour,false,0,transparency);
    }
}
public static class SpriteMapping {
    public static Sprite getBodyImage(int file,int image)=>new("native:"+file+":"+image);
    public static void SetBodySprite(SpriteRenderer r,int file,int image,int colour,bool alt,int chopFeet,int transparency){
        TreeRenderFixture.NativeBodyDraws++;r.sprite=getBodyImage(file,image);r.sharedMaterial="native";r.color=new(1,1,1,(32-transparency)/32f);
    }
}
namespace SHCDESE.API {
    public class GameTimeManagerAPI {public static readonly GameTimeManagerAPI Instance=new();public Provider GetFrameProvider()=>new();public class Provider {public long CurrentGameTick=>0;public bool IsPaused=>false;} }
    public class GamePlayerManagerAPI {public static readonly GamePlayerManagerAPI Instance=new();public bool IsLocalPaused()=>false;}
}
namespace LandscapeThemes {
    internal class TreeArt {
        internal bool Loaded=true;internal object Material="private-tree";
        internal readonly List<(int,int,int,int,Enums.Dircs)> Calls=new();
        internal static bool IsTreeGroup(int gm)=>gm==29||gm==30||gm==70;
        internal bool TryLoad()=>Loaded;
        internal Sprite Get(int gm,int image,int x,int y,Enums.Dircs rotation){Calls.Add((gm,image,x,y,rotation));return Loaded?new Sprite("byzantine:"+gm+":"+image+":"+rotation):null;}
        internal Sprite GetFall(int image,int x,int y,Enums.Dircs rotation)=>Loaded?new Sprite("byzantine-fall:"+image):null;
    }
    internal class OliveArt {internal bool Loaded=true;internal bool TryLoad()=>Loaded;internal Sprite Get(int image)=>new("olive:"+image);}
    internal class ThemeArt {internal bool TryLoad()=>true;internal readonly Dictionary<Sprite,Sprite> GroundForward=new();}
}
internal static class TreeRenderFixture {
    internal static int NativeDraws,NativeBodyDraws;
    internal static void Draw(GameMap m,int image=1)=>TreeFixture.Hooks["addUpdatePixie"].DynamicInvoke(m,42,40,41,40,41,0f,70,image,false,0,0,0);
    internal static LandscapeThemes.TreeSwap Setup(int x,int y,out GameMap m,out LandscapeThemes.TreeArt art){
        NativeDraws=NativeBodyDraws=0;m=new GameMap{Tile=new TestTile{gameMapX=x,gameMapY=y}};GameMap.instance=m;art=new();
        return new LandscapeThemes.TreeSwap(new BepInEx.Logging.ManualLogSource(),new LandscapeThemes.ThemeState(),art,new LandscapeThemes.OliveArt(),new LandscapeThemes.ThemeArt());
    }
}
