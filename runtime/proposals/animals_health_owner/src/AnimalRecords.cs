using System;
using System.Collections.Generic;
using System.Collections.Concurrent;
using System.IO;
using System.Linq;
using System.Text;

namespace LandscapeAnimals
{
    // Persistent native GLOBAL identity, never screen coordinates or a pooled renderer/slot.
    internal sealed class AnimalRecords
    {
        internal const string Header = "LandscapeAnimals/2\n";
        internal readonly struct Record
        {
            internal readonly uint Global;
            internal readonly int Type;
            internal readonly bool Greek;
            internal readonly int Variant;
            internal Record(uint global, int type, bool greek, int variant)
            { Global = global; Type = type; Greek = greek; Variant = variant; }
        }
        private readonly int deer, wolf, bear;
        // The health provider reads immutable Record values without the render/save
        // monitor. All mutation/save/load entrypoints remain owned by AnimalRuntime
        // and AnimalHealthPolicy.Sync. A load publishes only while HP is disabled.
        private readonly ConcurrentDictionary<uint, Record> records = new ConcurrentDictionary<uint, Record>();
        private bool deerPoolStarted;
        private int nextDeer;
        internal int Count => records.Count;
        internal AnimalRecords(int deerCarrier, int wolfCarrier, int bearCarrier = 45)
        {
            if (deerCarrier < 0 || deerCarrier > ushort.MaxValue || wolfCarrier < 0 || wolfCarrier > ushort.MaxValue || deerCarrier == wolfCarrier || bearCarrier < 0 || bearCarrier > ushort.MaxValue || bearCarrier == deerCarrier || bearCarrier == wolfCarrier)
                throw new ArgumentException("Distinct native animal carriers required");
            deer = deerCarrier; wolf = wolfCarrier; bear = bearCarrier;
        }
        internal bool Handles(int type) => type == deer || type == wolf || type == bear;
        internal Record Place(uint global, int type, bool greek, int requestedVariant = -1)
        {
            if (global == 0 || !Handles(type)) throw new ArgumentException("Invalid animal identity");
            if (records.TryGetValue(global, out Record old))
            {
                // Duplicate post notifications must not advance the variant pool or restyle.
                if (old.Type != type) throw new InvalidOperationException("Global identity type collision");
                return old;
            }
            if (requestedVariant < -1 || requestedVariant > 2 || (type == deer && requestedVariant > 1) || (type == wolf && requestedVariant == 1) || (type == bear && requestedVariant > 0) || (!greek && requestedVariant > 0)) throw new ArgumentException("Invalid requested animal variant");
            int variant = 0;
            if (greek && type == deer)
            {
                if (!deerPoolStarted)
                {
                    // Stable visual-only pseudorandom first pick, then exhaust the two-entry bag.
                    uint mixed = global * 2654435761u;
                    nextDeer = (int)((mixed ^ (mixed >> 16)) & 1u);
                    deerPoolStarted = true;
                }
                variant = nextDeer; nextDeer ^= 1;
            }
            if (requestedVariant >= 0) variant = requestedVariant;
            if (variant < 0 || variant > 2 || (type == deer && variant > 1) || (type == bear && variant != 0) || (type == wolf && variant == 1) || (!greek && variant != 0)) throw new ArgumentException("Invalid species variant");
            var record = new Record(global, type, greek, variant);
            if (!records.TryAdd(global, record)) throw new InvalidOperationException("Global identity collision");
            return record;
        }
        internal bool TryGet(uint global, int type, out Record record)
        {
            if (records.TryGetValue(global, out record) && record.Type == type) return true;
            record = default; return false;
        }
        internal void Remove(uint global) => records.TryRemove(global, out _);
        internal void Clear() { records.Clear(); deerPoolStarted = false; nextDeer = 0; }
        internal byte[] Save()
        {
            using (var buffer = new MemoryStream())
            using (var writer = new BinaryWriter(buffer, Encoding.UTF8))
            {
                writer.Write(Encoding.ASCII.GetBytes(Header));
                writer.Write(deer); writer.Write(wolf); writer.Write(bear); writer.Write(deerPoolStarted); writer.Write(nextDeer);
                writer.Write(records.Count);
                foreach (Record r in records.Values.OrderBy(r => r.Global))
                { writer.Write(r.Global); writer.Write(r.Type); writer.Write(r.Greek); writer.Write(r.Variant); }
                writer.Flush(); return buffer.ToArray();
            }
        }
        internal void Load(byte[] bytes)
        {
            if (bytes == null || bytes.Length > 16 * 1024 * 1024) throw new InvalidDataException("Animal metadata size");
            var pending = new Dictionary<uint, Record>();
            bool started; int next;
            using (var buffer = new MemoryStream(bytes, false))
            using (var reader = new BinaryReader(buffer, Encoding.UTF8))
            {
                if (Encoding.ASCII.GetString(reader.ReadBytes(Header.Length)) != Header || reader.ReadInt32() != deer || reader.ReadInt32() != wolf || reader.ReadInt32() != bear)
                    throw new InvalidDataException("Animal schema/carrier mismatch");
                byte startedByte = reader.ReadByte(); next = reader.ReadInt32();
                if (startedByte > 1 || next < 0 || next > 1 || (startedByte == 0 && next != 0)) throw new InvalidDataException("Animal pool state");
                started = startedByte != 0;
                int count = reader.ReadInt32(); if (count < 0 || count > 100000) throw new InvalidDataException("Animal count");
                for (int i = 0; i < count; i++)
                {
                    uint global = reader.ReadUInt32(); int type = reader.ReadInt32(); byte style = reader.ReadByte(); int variant = reader.ReadInt32();
                    if (global == 0 || !Handles(type) || style > 1 || variant < 0 || variant > 2 || (type == deer && variant > 1) ||
                        (type == wolf && variant == 1) || (type == bear && variant != 0) || (style == 0 && variant != 0) ||
                        (type == deer && style == 1 && !started) || pending.ContainsKey(global))
                        throw new InvalidDataException("Invalid animal record");
                    pending.Add(global, new Record(global, type, style != 0, variant));
                }
                if (buffer.Position != buffer.Length) throw new InvalidDataException("Trailing animal metadata");
            }
            records.Clear(); foreach (var pair in pending)
                if (!records.TryAdd(pair.Key, pair.Value)) throw new InvalidOperationException("Global identity collision");
            deerPoolStarted = started; nextDeer = next;
        }
    }
}
