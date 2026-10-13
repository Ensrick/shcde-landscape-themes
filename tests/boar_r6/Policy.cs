using System;
using System.IO;
using System.Collections.Generic;
using LandscapeAnimals;
internal static class Program
{
    static int checks;static void Check(bool value,string name){checks++;if(!value)throw new Exception(name);}
    static void Main()
    {
        var policy=new BoarPackPolicy(400,8);
        var a=new BoarPackPolicy.Actor(1,101,((ulong)21<<32)|11,100,100);
        var b=new BoarPackPolicy.Actor(2,102,a.Pack,101,100);
        var unrelated=new BoarPackPolicy.Actor(3,103,a.Pack+1,100,100);
        var enemy=new BoarPackPolicy.Enemy(10,1000,102,100,true,true);
        var seen=new Dictionary<int,BoarPackPolicy.Enemy>{{10,enemy}};
        Func<int,BoarPackPolicy.Enemy> lookup=id=>seen.TryGetValue(id,out var v)?v:default;
        Check(policy.Target(a,1,lookup)==0,"peaceful initially");
        Check(!policy.Alert(a,enemy,2,false),"unverified proximity/damage rejected");
        Check(policy.Target(b,2,lookup)==0,"unverified trigger cannot aggro group");
        Check(policy.Alert(a,enemy,3,true),"genuine contact or HP loss accepted");
        Check(policy.Target(a,3,lookup)==10,"triggering boar target");
        Check(policy.Target(b,3,lookup)==10,"same group alerted");
        Check(policy.Target(unrelated,3,lookup)==0,"unrelated tribe unaffected");
        Check(!policy.Alert(default,enemy,4,true),"invalid source");
        Check(!policy.Alert(a,new BoarPackPolicy.Enemy(11,101,102,100,true,true),4,true),"self global rejected");
        Check(!policy.Alert(a,new BoarPackPolicy.Enemy(11,1111,102,100,true,false),4,true),"wildlife target rejected");
        Check(!policy.Alert(a,new BoarPackPolicy.Enemy(11,1111,102,100,false,true),4,true),"dead target rejected");
        Check(policy.Target(b,402,lookup)==10,"before expiry");
        Check(policy.Target(b,403,lookup)==0,"expiry boundary");
        Check(policy.Alert(a,enemy,410,true),"new engagement");
        seen[10]=new BoarPackPolicy.Enemy(10,2000,102,100,true,true);
        Check(policy.Target(b,411,lookup)==0,"recycled enemy slot rejected");seen[10]=enemy;
        Check(policy.Alert(a,enemy,420,true),"reset target");
        seen[10]=new BoarPackPolicy.Enemy(10,1000,109,100,true,true);
        Check(policy.Target(a,421,lookup)==0,"leash bound");
        seen[10]=enemy;Check(policy.Target(a,422,lookup)==10,"bounded target returns");
        Check(policy.Target(new BoarPackPolicy.Actor(4,104,a.Pack,109,100),423,lookup)==0,"outlying group member stays peaceful");
        byte[] saved=policy.Save();var loaded=new BoarPackPolicy(400,8);loaded.Load(saved);
        Check(loaded.Target(b,423,lookup)==10,"save/load exact group target");
        var bad=new byte[saved.Length+1];saved.CopyTo(bad,0);
        bool refused=false;try{loaded.Load(bad);}catch(InvalidDataException){refused=true;}Check(refused,"invalid metadata rejected");
        Check(loaded.Target(b,424,lookup)==10,"failed load transaction preserves old state");
        loaded.RemovePack(a.Pack);Check(loaded.Target(b,425,lookup)==0,"deleted pack");
        policy.Clear();Check(policy.Target(b,1,lookup)==0,"map reset");
        Check(policy.Alert(a,enemy,100,true),"clock baseline");Check(policy.Target(b,99,lookup)==0,"clock rollback invalidates engagement");
        Check(!policy.Alert(a,enemy,long.MaxValue,true),"deadline overflow rejected");
        policy.Clear();
        Check(!policy.Alert(a,new BoarPackPolicy.Enemy(a.Id,9999,102,100,true,true),1,true),"same slot with inconsistent global rejected");
        Check(policy.Alert(a,enemy,2,true),"capture made before fatal hit remains valid trigger");
        Check(policy.Target(b,2,lookup)==10,"survivors share fatal victim's pack response");
        Check(policy.Target(new BoarPackPolicy.Actor(3,103,((ulong)21<<32)|12,100,100),2,lookup)==0,"recycled tribe slot with new global isolated");
        policy.Clear();
        bool capacity=true;for(int i=1;i<=10000;i++)capacity &= policy.Alert(new BoarPackPolicy.Actor(1,101,(ulong)i,100,100),enemy,1,true);
        Check(capacity,"all 10000 group slots supported without eviction");
        Check(!policy.Alert(new BoarPackPolicy.Actor(1,101,10001,100,100),enemy,1,true),"pack cap refuses new group without evicting live ones");
        Check(policy.Alert(new BoarPackPolicy.Actor(1,101,10001,100,100),enemy,402,true),"expired pack pruning frees capacity");
        var siege=new BoarPackPolicy.Enemy(39,3333,102,100,true,false);
        Check(!policy.Alert(a,siege,403,true),"siege presence alone does not trigger contact");
        Check(policy.Alert(a,siege,404,true,false),"verified siege damage can alert group");
        var epochs=new BoarDamageEpochs();ulong outer=epochs.Begin(1,101);
        Check(epochs.Current(1,101,outer),"uninterfered damage proof");
        ulong nested=epochs.Begin(1,101);
        Check(!epochs.Current(1,101,outer),"nested same-victim damage invalidates outer cancelled shot attribution");
        Check(epochs.Current(1,101,nested),"inner legitimate damage remains attributable");
        epochs.Begin(2,102);Check(epochs.Current(1,101,nested),"other-victim nested damage does not discard proof");
        epochs.Begin(1,999);Check(!epochs.Current(1,101,nested),"recycled victim proof refused");
        epochs.Clear();Check(!epochs.Current(1,999,1),"map reset drops in-progress proof");
        Console.WriteLine("BOAR_PACK_POLICY_OK "+checks+"; native contact/attachment/cancellation boundaries not exercised");
    }
}
