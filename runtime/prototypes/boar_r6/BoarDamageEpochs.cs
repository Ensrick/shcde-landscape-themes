using System;
namespace LandscapeAnimals
{
    // Invalidate an outer HP comparison when another observed damage invocation
    // enters for that same exact victim. No thread stack or exceptional-exit leak.
    internal sealed class BoarDamageEpochs
    {
        private readonly uint[] globals=new uint[10000];
        private readonly ulong[] epochs=new ulong[10000];
        internal ulong Begin(int id,uint global)
        {
            if(id<=0 || id>=globals.Length || global==0)throw new ArgumentOutOfRangeException();
            if(globals[id]!=global){globals[id]=global;epochs[id]=0;}
            if(epochs[id]==ulong.MaxValue)throw new InvalidOperationException("Boar damage epoch exhausted");
            return ++epochs[id];
        }
        internal bool Current(int id,uint global,ulong epoch)=>id>0 && id<globals.Length && epoch!=0 && globals[id]==global && epochs[id]==epoch;
        internal void Clear(){Array.Clear(globals,0,globals.Length);Array.Clear(epochs,0,epochs.Length);}
    }
}
