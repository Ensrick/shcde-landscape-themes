// Controlled boundary doubles, not Unity emulation. Actual ThemeArt/TerrainArt are linked.
// Image bytes encode only test dimensions; this harness does not validate PNGs or a GPU.
using System;
using System.Collections.Generic;
namespace BepInEx.Logging {
    public sealed class ManualLogSource {
        public readonly List<string> Messages = new List<string>();
        public bool ThrowOnInfo;
        public void LogWarning(object value) => Messages.Add("warning " + value);
        public void LogError(object value) => Messages.Add("error " + value);
        public void LogInfo(object value) { if(ThrowOnInfo) throw new Exception("test sink failure"); Messages.Add("info " + value); }
    }
}
namespace Enums { public enum GM { GM_MACRO_LAND = 55 } }
public sealed class spriteLoader {
    public static spriteLoader instance;
    public bool spritesLoaded;
    public int Lookups;
    public readonly Dictionary<(int, int), UnityEngine.Sprite> Frames = new();
    public UnityEngine.Sprite GetGMSprite(Enums.GM gm, int id) {
        Lookups++; Frames.TryGetValue(((int)gm, id), out var sprite); return sprite;
    }
}
namespace UnityEngine {
    public enum HideFlags { HideAndDontSave }
    public enum FilterMode { Bilinear }
    public enum TextureWrapMode { Clamp }
    public enum TextureFormat { RGBA32 }
    public enum SpriteMeshType { FullRect }
    public class Object {
        public string name;
        public HideFlags hideFlags;
        public bool Destroyed;
        public static void Destroy(Object value) { if (value != null) value.Destroyed = true; }
    }
    public class Texture : Object { public FilterMode filterMode; public TextureWrapMode wrapMode; }
    public class Texture2D : Texture {
        public int width, height;
        public static bool RescaleLast;
        public Texture2D(int w, int h, TextureFormat format, bool mip) { width=w; height=h; }
        public Rect[] PackTextures(Texture2D[] textures, int padding, int maximum, bool readable) {
            width=maximum; height=maximum;
            var rects=new Rect[textures.Length];
            for(int i=0;i<textures.Length;i++) rects[i]=new Rect(0,(float)(i*64)/height,(float)textures[i].width/width,(float)textures[i].height/height);
            if (RescaleLast && rects.Length>1) rects[^1].width *= .5f;
            return rects;
        }
        public void Apply(bool mip, bool unreadable) { }
    }
    public static class ImageConversion {
        public static bool LoadImage(Texture2D tex, byte[] bytes, bool unreadable) {
            if(bytes.Length!=8) return false;
            tex.width=BitConverter.ToInt32(bytes,0); tex.height=BitConverter.ToInt32(bytes,4); return true;
        }
    }
    public struct Vector2 {
        public float x,y;
        public Vector2(float x,float y) { this.x=x;this.y=y; }
        public static Vector2 Scale(Vector2 a,Vector2 b)=>new(a.x*b.x,a.y*b.y);
        public static Vector2 operator -(Vector2 a,Vector2 b)=>new(a.x-b.x,a.y-b.y);
        public float sqrMagnitude=>x*x+y*y;
    }
    public struct Rect {
        public float x,y,width,height;
        public Rect(float x,float y,float w,float h) { this.x=x;this.y=y;width=w;height=h; }
        public Vector2 size=>new(width,height);
    }
    public static class Mathf { public static int RoundToInt(float n)=>(int)Math.Round(n); public static float Round(float n)=>(float)Math.Round(n); }
    public class Sprite : Object {
        public Texture2D texture; public Rect rect; public Vector2 pivot; public float pixelsPerUnit;
        public static Sprite Create(Texture2D texture,Rect rect,Vector2 pivot,float ppu,int extrude,SpriteMeshType mesh) =>
            new() { texture=texture,rect=rect,pivot=Vector2.Scale(pivot,rect.size),pixelsPerUnit=ppu };
    }
}
