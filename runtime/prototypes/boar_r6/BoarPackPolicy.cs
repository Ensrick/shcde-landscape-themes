using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;

namespace LandscapeAnimals
{
    // Shipping decision core. Native adapter must prove accepted close-melee provenance
    // or actual HP loss before Alert. No renderer proximity or client-time decisions.
    internal sealed class BoarPackPolicy
    {
        internal readonly struct Actor
        {
            internal readonly int Id, X, Y;
            internal readonly uint Global;
            internal readonly ulong Pack;
            internal Actor(int id, uint global, ulong pack, int x, int y)
            { Id=id; Global=global; Pack=pack; X=x; Y=y; }
            internal bool Valid => Id>0 && Id<10000 && Global!=0 && Pack!=0 && X>=0 && X<800 && Y>=0 && Y<800;
        }
        internal readonly struct Enemy
        {
            internal readonly int Id, X, Y;
            internal readonly uint Global;
            internal readonly bool Alive, Human;
            internal Enemy(int id,uint global,int x,int y,bool alive,bool human)
            { Id=id;Global=global;X=x;Y=y;Alive=alive;Human=human; }
            internal bool Valid => Id>0 && Id<10000 && Global!=0 && Alive && X>=0 && X<800 && Y>=0 && Y<800;
        }
        private sealed class Engagement
        {
            internal int TargetId, OriginX, OriginY;
            internal uint TargetGlobal;
            internal long Deadline;
        }
        private readonly Dictionary<ulong,Engagement> groups=new Dictionary<ulong,Engagement>();
        private readonly int duration, leash;
        private long lastTick=-1;
        private long nextPrune;
        internal BoarPackPolicy(int durationTicks=400,int leashTiles=8)
        {
            if(durationTicks<1 || durationTicks>100000 || leashTiles<1 || leashTiles>200)throw new ArgumentOutOfRangeException();
            duration=durationTicks;leash=leashTiles;
        }
        private bool Clock(long tick)
        {
            if(tick<0 || tick>long.MaxValue-duration || tick<lastTick){Clear();return false;}
            lastTick=tick;
            if(tick>=nextPrune)
            {
                foreach(ulong key in groups.Where(p=>tick>=p.Value.Deadline).Select(p=>p.Key).ToArray())groups.Remove(key);
                nextPrune=tick+duration;
            }
            return true;
        }
        internal bool Alert(Actor source,Enemy target,long tick,bool verifiedTrigger,bool walkingContact=true)
        {
            if(!Clock(tick) || !verifiedTrigger || !source.Valid || !target.Valid || (walkingContact && !target.Human) || source.Global==target.Global || source.Id==target.Id)return false;
            if(!groups.ContainsKey(source.Pack) && groups.Count>=10000)return false;
            if(!groups.TryGetValue(source.Pack,out var e) || tick>=e.Deadline || e.TargetGlobal!=target.Global || e.TargetId!=target.Id)
                e=new Engagement{TargetId=target.Id,TargetGlobal=target.Global,OriginX=source.X,OriginY=source.Y};
            e.Deadline=tick+duration;groups[source.Pack]=e;return true;
        }
        internal int Target(Actor member,long tick,Func<int,Enemy> lookup)
        {
            if(!Clock(tick) || !member.Valid || !groups.TryGetValue(member.Pack,out var e))return 0;
            Enemy target=lookup(e.TargetId);
            if(tick>=e.Deadline || !target.Valid || target.Global!=e.TargetGlobal || target.Id!=e.TargetId)
            {groups.Remove(member.Pack);return 0;}
            if(!Within(target.X,target.Y,e) || !Within(member.X,member.Y,e))return 0;
            return target.Id;
        }
        internal bool Allows(Actor member,Enemy candidate,long tick,Func<int,Enemy> lookup)
            => candidate.Valid && Target(member,tick,lookup)==candidate.Id && lookup(candidate.Id).Global==candidate.Global;
        private bool Within(int x,int y,Engagement e)
        {long dx=x-e.OriginX,dy=y-e.OriginY;return dx*dx+dy*dy<=(long)leash*leash;}
        internal void RemovePack(ulong pack)=>groups.Remove(pack);
        internal void Clear(){groups.Clear();lastTick=-1;nextPrune=0;}
        internal byte[] Save()
        {
            using(var stream=new MemoryStream())using(var writer=new BinaryWriter(stream))
            {
                writer.Write("BoarPacks/1");writer.Write(duration);writer.Write(leash);writer.Write(groups.Count);
                foreach(var pair in groups.OrderBy(p=>p.Key))
                {writer.Write(pair.Key);writer.Write(pair.Value.TargetId);writer.Write(pair.Value.TargetGlobal);writer.Write(pair.Value.OriginX);writer.Write(pair.Value.OriginY);writer.Write(pair.Value.Deadline);}
                writer.Flush();return stream.ToArray();
            }
        }
        internal void Load(byte[] bytes)
        {
            if(bytes==null || bytes.Length>1024*1024)throw new InvalidDataException("Boar pack metadata size");
            var pending=new Dictionary<ulong,Engagement>();
            using(var stream=new MemoryStream(bytes,false))using(var reader=new BinaryReader(stream))
            {
                if(reader.ReadString()!="BoarPacks/1" || reader.ReadInt32()!=duration || reader.ReadInt32()!=leash)throw new InvalidDataException("Boar policy/schema mismatch");
                int count=reader.ReadInt32();if(count<0 || count>10000)throw new InvalidDataException("Boar pack count");
                for(int i=0;i<count;i++)
                {
                    ulong pack=reader.ReadUInt64();var e=new Engagement{TargetId=reader.ReadInt32(),TargetGlobal=reader.ReadUInt32(),OriginX=reader.ReadInt32(),OriginY=reader.ReadInt32(),Deadline=reader.ReadInt64()};
                    if(pack==0 || e.TargetId<=0 || e.TargetId>=10000 || e.TargetGlobal==0 || e.OriginX<0 || e.OriginX>=800 || e.OriginY<0 || e.OriginY>=800 || e.Deadline<0 || pending.ContainsKey(pack))throw new InvalidDataException("Boar pack identity");
                    pending.Add(pack,e);
                }
                if(stream.Position!=stream.Length)throw new InvalidDataException("Boar metadata trailing bytes");
            }
            groups.Clear();foreach(var pair in pending)groups.Add(pair.Key,pair.Value);lastTick=-1;nextPrune=0;
        }
    }
}
