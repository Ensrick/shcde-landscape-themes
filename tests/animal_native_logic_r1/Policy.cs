using System;
using LandscapeAnimals.Prototypes;
class PolicyTests
{
    static int checks;
    static void Check(bool result,string name){if(!result)throw new Exception(name); checks++;Console.WriteLine("PASS "+name);}
    static void Main()
    {
        var p=new BoarContactPolicy(10);
        var a=new Identity(101,12);var b=new Identity(102,13);
        Threat T(Identity id,bool touch=false,bool leash=true,ThreatKind kind=ThreatKind.Soldier,bool alive=true,bool reach=true)
            =>new(id,kind,alive,reach,touch,leash);
        Check(p.Evaluate(true,0,new[]{T(a)}).Target==null,"nearby noncontact soldier ignored");
        Check(p.Evaluate(true,1,new[]{T(a,true,kind:ThreatKind.Worker)}).Target==a,"worker direct contact");
        Check(p.Evaluate(true,2,new[]{T(a,true)}).Target==a,"soldier direct contact");
        Check(p.Evaluate(true,3,new[]{T(a,true,kind:ThreatKind.Other)}).Target==null,"wildlife/buildings excluded");
        Check(p.Evaluate(true,4,new[]{T(a,true,alive:false)}).Target==null,"dead contact excluded");
        Check(p.Evaluate(true,5,new[]{T(a,true,reach:false)}).Target==null,"unreachable/wall contact excluded");
        p.ConfirmDamage(a,ThreatKind.Soldier,0,6);
        Check(p.Evaluate(true,6,new[]{T(a)}).Target==null,"cancelled zero damage cannot provoke");
        p.ConfirmDamage(a,ThreatKind.Soldier,5,7);
        Check(p.Evaluate(true,8,new[]{T(a)}).Reason=="retaliate","confirmed attack enables bounded retaliation");
        Check(p.Evaluate(true,9,new[]{T(new Identity(999,12))}).Target==null,"recycled attacker slot cannot inherit retaliation");
        p.ConfirmDamage(a,ThreatKind.Soldier,5,10);
        Check(p.Evaluate(true,11,new[]{T(a,leash:false),T(b)}).Target==null,"attacker beyond leash releases, no bystander acquisition");
        p.ConfirmDamage(a,ThreatKind.Soldier,5,12);
        Check(p.Evaluate(true,22,new[]{T(a)}).Target==null,"retaliation expires exactly at bound");
        Check(p.Evaluate(true,23,new[]{T(b,true),T(a,true)}).Target==a,"contact tie deterministic, independent input order");
        Check(p.Evaluate(true,24,new[]{T(a,true),T(b,true)}).Target==a,"reordered snapshot same result");
        Check(p.Evaluate(true,25,new[]{T(a,true),T(a,true)}).Target==null,"ambiguous duplicate identity rejected");
        p.ConfirmDamage(a,ThreatKind.Soldier,5,26);
        Check(p.Evaluate(false,27,new[]{T(a,true)}).Target==null,"disabled/unowned native animal untouched");
        Check(p.Evaluate(true,28,new[]{T(a)}).Target==null,"disable clears previous retaliation");
        p.ConfirmDamage(a,ThreatKind.Soldier,5,29);
        Check(p.Evaluate(true,0,new[]{T(a)}).Target==null,"map timeline reset discards stale attacker");
        var otherPack=new BoarContactPolicy(10);
        p.ConfirmDamage(a,ThreatKind.Soldier,5,1);
        Check(otherPack.Evaluate(true,1,new[]{T(a)}).Target==null,"separate boar/pack receives no global aggression");
        p.Clear();Check(p.Evaluate(true,2,new[]{T(a)}).Target==null,"load/delete/reset explicitly clears state");
        Console.WriteLine("CHECKS "+checks+"; pure decision kernel only, no native behavior verification");
    }
}
