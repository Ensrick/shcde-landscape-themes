using System.Globalization;
using System.Security.Cryptography;
using System.Text.Json;
using Mono.Cecil;
using Mono.Cecil.Cil;

// Our existing assembly only. Never rewrite framework/SE or rebuild dirty legacy source.
internal static class Program
{
    const string Baseline = "A944C7C400C04D14F1BD95138F29158351C27502E1C6A0BF187A7A4099C5D017";
    const string Version = "0.4.2.1";
    const string Notice = "LANDSCAPE_LEGACY_MENU_RETIRED version=0.4.2.1 owner=Ensrick.LandscapeFramework existing_rendering=preserved migration=pending";
    static readonly DefaultAssemblyResolver Resolver = new();
    static readonly JsonSerializerOptions Json = new() { WriteIndented = true,
        NumberHandling = System.Text.Json.Serialization.JsonNumberHandling.AllowNamedFloatingPointLiterals };
    static string Sha(byte[] bytes) => Convert.ToHexString(SHA256.HashData(bytes));
    static void Require(bool ok, string why) { if (!ok) throw new InvalidOperationException(why); }
    static IEnumerable<TypeDefinition> Types(ModuleDefinition m) => m.Types.SelectMany(Flatten);
    static IEnumerable<TypeDefinition> Flatten(TypeDefinition t) => new[] { t }.Concat(t.NestedTypes.SelectMany(Flatten));
    static TypeDefinition Button(ModuleDefinition m) => m.GetType("LandscapeThemes.ThemeButton");
    static MethodDefinition Method(ModuleDefinition m, string name) => Button(m).Methods.Single(x => x.Name == name);
    static bool Calls(MethodDefinition m, string type, string name) => m.Body.Instructions.Any(i => i.Operand is MethodReference r && r.DeclaringType.FullName == type && r.Name == name);
    static void Noop(MethodDefinition m)
    {
        m.Body = new MethodBody(m);
        m.Body.Instructions.Add(Instruction.Create(OpCodes.Ret));
    }
    static bool Inert(MethodDefinition m) => m.Body.Instructions.Count == 1 && m.Body.Instructions[0].OpCode == OpCodes.Ret && m.Body.ExceptionHandlers.Count == 0;
    static object? Operand(MethodDefinition m, object? o) => o switch
    {
        null => null,
        Instruction i => "instruction:" + m.Body.Instructions.IndexOf(i),
        Instruction[] a => a.Select(i => m.Body.Instructions.IndexOf(i)).ToArray(),
        MethodReference r => r.FullName,
        FieldReference r => r.FullName,
        TypeReference r => r.FullName,
        VariableDefinition r => "local:" + r.Index,
        ParameterDefinition r => "parameter:" + r.Index,
        CallSite r => r.FullName,
        _ => o
    };
    static object Body(MethodDefinition m) => !m.HasBody ? "no-body" : new
    {
        m.Body.InitLocals,
        // Cecil computes MaxStack on write; exact executable instructions/locals/handlers are gated.
        locals = m.Body.Variables.Select(v => v.VariableType.FullName).ToArray(),
        instructions = m.Body.Instructions.Select(i => new { op = i.OpCode.Code.ToString(), arg = Operand(m, i.Operand) }).ToArray(),
        handlers = m.Body.ExceptionHandlers.Select(h => new
        {
            kind = h.HandlerType.ToString(), type = h.CatchType?.FullName,
            start = Operand(m, h.TryStart), end = Operand(m, h.TryEnd),
            handlerStart = Operand(m, h.HandlerStart), handlerEnd = Operand(m, h.HandlerEnd), filter = Operand(m, h.FilterStart)
        }).ToArray()
    };
    static string Fingerprint(object o) => Sha(JsonSerializer.SerializeToUtf8Bytes(o, Json));
    static string Attrs(ICustomAttributeProvider p, bool normalizeVersion = false) => Fingerprint(p.CustomAttributes.Select(a => new
    {
        type = a.AttributeType.FullName,
        args = a.ConstructorArguments.Select((v, n) => new
        {
            type = v.Type.FullName,
            value = normalizeVersion && ((a.AttributeType.FullName == "BepInEx.BepInPlugin" && n == 2)
                || a.AttributeType.FullName is "System.Reflection.AssemblyFileVersionAttribute" or "System.Reflection.AssemblyInformationalVersionAttribute")
                ? "<release-version>" : Convert.ToString(v.Value, CultureInfo.InvariantCulture)
        }).ToArray(),
        fields = a.Fields.Select(v => v.ToString()).ToArray(), properties = a.Properties.Select(v => v.ToString()).ToArray()
    }).ToArray());
    static Dictionary<string, string> Metadata(ModuleDefinition m)
    {
        var result = new Dictionary<string, string>
        {
            ["module"] = Fingerprint(new { m.Name, m.Kind, m.Architecture, m.Attributes, m.Runtime, attrs = Attrs(m), assemblyAttrs = Attrs(m.Assembly, true) }),
            ["refs"] = Fingerprint(m.AssemblyReferences.Select(r => r.FullName).ToArray()),
            ["resources"] = Fingerprint(m.Resources.Select(r => new { r.Name, r.Attributes, data = r is EmbeddedResource e ? Sha(e.GetResourceData()) : r.ToString() }).ToArray())
        };
        foreach (var t in Types(m))
        {
            result["type:" + t.FullName] = Fingerprint(new { t.Attributes, t.ClassSize, t.PackingSize, parent = t.BaseType?.FullName, attrs = Attrs(t, true), interfaces = t.Interfaces.Select(i => i.InterfaceType.FullName).ToArray() });
            foreach (var f in t.Fields)
                result["field:" + f.FullName] = Fingerprint(new { f.Attributes, f.Offset, attrs = Attrs(f), f.HasConstant, constant = t.FullName == "LandscapeThemes.ThemePlugin" && f.Name == "Version" ? "<release-version>" : f.Constant, f.InitialValue });
            foreach (var p in t.Properties)
                result["property:" + p.FullName] = Fingerprint(new { p.Attributes, attrs = Attrs(p), get = p.GetMethod?.FullName, set = p.SetMethod?.FullName });
            foreach (var e in t.Events)
                result["event:" + e.FullName] = Fingerprint(new { e.Attributes, attrs = Attrs(e), add = e.AddMethod?.FullName, remove = e.RemoveMethod?.FullName });
            foreach (var f in t.Methods)
                result["method:" + f.FullName] = Fingerprint(new { f.Attributes, f.ImplAttributes, f.CallingConvention, attrs = Attrs(f), parameters = f.Parameters.Select(p => new { p.Name, p.Attributes, p.HasConstant, p.Constant, attrs = Attrs(p) }).ToArray(), f.HasPInvokeInfo, pinvoke = f.HasPInvokeInfo ? f.PInvokeInfo.EntryPoint : null });
        }
        return result;
    }
    static string[] ChangedBodies(ModuleDefinition a, ModuleDefinition b)
    {
        var right = Types(b).SelectMany(t => t.Methods).ToDictionary(m => m.FullName);
        return Types(a).SelectMany(t => t.Methods).Where(m => !right.ContainsKey(m.FullName) || Fingerprint(Body(m)) != Fingerprint(Body(right[m.FullName]))).Select(m => m.FullName).Order().ToArray();
    }
    static string[] Allowed(ModuleDefinition m) => new[] { Method(m, ".ctor").FullName, Method(m, "Update").FullName, Method(m, "Attach").FullName }.Order().ToArray();
    static void CheckBaseline(ModuleDefinition m)
    {
        Require(m.Assembly.Name.Name == "LandscapeThemes" && m.Assembly.Name.Version.ToString() == "0.4.2.0", "Unexpected baseline identity");
        Require(Calls(Method(m, "Update"), "LandscapeThemes.ThemeButton", "Attach"), "Baseline Update must call Attach (RED witness)");
        Require(Calls(Method(m, "Attach"), "Noesis.ComboBox", ".ctor"), "Baseline Attach must create ComboBox (RED witness)");
        var ctor = Method(m, ".ctor");
        Require(ctor.Body.ExceptionHandlers.Count == 0 && ctor.Body.Instructions.Count(i => i.OpCode == OpCodes.Ret) == 1
            && !ctor.Body.Instructions.Any(i => i.OpCode.FlowControl is FlowControl.Branch or FlowControl.Cond_Branch), "Unexpected constructor flow");
    }
    static void Patch(ModuleDefinition m)
    {
        Noop(Method(m, "Update"));
        Noop(Method(m, "Attach"));
        var ctor = Method(m, ".ctor");
        var logInfo = Types(m).SelectMany(t => t.Methods).Where(x => x.HasBody).SelectMany(x => x.Body.Instructions)
            .Select(i => i.Operand).OfType<MethodReference>().First(x => x.DeclaringType.FullName == "BepInEx.Logging.ManualLogSource" && x.Name == "LogInfo" && x.Parameters.Count == 1 && x.Parameters[0].ParameterType.FullName == "System.Object");
        var ret = ctor.Body.Instructions.Last();
        Require(ret.OpCode == OpCodes.Ret, "Constructor final instruction is not ret");
        var il = ctor.Body.GetILProcessor();
        il.InsertBefore(ret, Instruction.Create(OpCodes.Ldarg_1));
        il.InsertBefore(ret, Instruction.Create(OpCodes.Ldstr, Notice));
        il.InsertBefore(ret, Instruction.Create(OpCodes.Callvirt, logInfo));
        m.Assembly.Name.Version = new Version(Version);
        foreach (var a in m.Assembly.CustomAttributes.Where(a => a.AttributeType.FullName is "System.Reflection.AssemblyFileVersionAttribute" or "System.Reflection.AssemblyInformationalVersionAttribute"))
            a.ConstructorArguments[0] = new CustomAttributeArgument(m.TypeSystem.String, Version);
        var plugin = m.GetType("LandscapeThemes.ThemePlugin");
        plugin.Fields.Single(f => f.Name == "Version").Constant = Version;
        plugin.CustomAttributes.Single(a => a.AttributeType.FullName == "BepInEx.BepInPlugin").ConstructorArguments[2] = new CustomAttributeArgument(m.TypeSystem.String, Version);
    }
    static object Verify(ModuleDefinition before, ModuleDefinition after)
    {
        CheckBaseline(before);
        Require(Inert(Method(after, "Update")) && Inert(Method(after, "Attach")), "Legacy UI entry points still execute");
        Require(ChangedBodies(before, after).SequenceEqual(Allowed(before)), "Method changes exceed the three permitted ThemeButton methods");
        var left = Metadata(before); var right = Metadata(after);
        Require(left.Count == right.Count && left.All(p => right.TryGetValue(p.Key, out var value) && value == p.Value), "Preserved assembly metadata differs");
        Require(after.Assembly.Name.Version.ToString() == Version, "Assembly version mismatch");
        var plugin = after.GetType("LandscapeThemes.ThemePlugin");
        Require((string)plugin.Fields.Single(f => f.Name == "Version").Constant == Version, "Version constant mismatch");
        Require((string)plugin.CustomAttributes.Single(a => a.AttributeType.FullName == "BepInEx.BepInPlugin").ConstructorArguments[2].Value == Version, "Loader version mismatch");
        // Constructor must be its exact original sequence plus one bounded LogInfo call.
        var original = Method(before, ".ctor"); var actual = Method(after, ".ctor");
        int count = original.Body.Instructions.Count;
        Require(actual.Body.Instructions.Count == count + 3 && actual.Body.ExceptionHandlers.Count == 0, "Constructor scope differs");
        Require(actual.Body.Instructions[count - 1].OpCode == OpCodes.Ldarg_1
            && actual.Body.Instructions[count].OpCode == OpCodes.Ldstr && (string)actual.Body.Instructions[count].Operand == Notice
            && actual.Body.Instructions[count + 1].OpCode == OpCodes.Callvirt
            && actual.Body.Instructions[count + 1].Operand is MethodReference r && r.FullName == "System.Void BepInEx.Logging.ManualLogSource::LogInfo(System.Object)", "Unexpected notice body");
        for (int i = count + 1; i >= count - 1; i--) actual.Body.Instructions.RemoveAt(i);
        Require(Fingerprint(Body(original)) == Fingerprint(Body(actual)), "Constructor original behavior changed");
        return new { status = "PASS", baselineMenuReproduced = true, retiredMethods = 2, boundedStartupNotice = true,
            preservedMethods = Types(before).Sum(t => t.Methods.Count) - 3, preservedMetadataEntries = left.Count,
            frameworkModified = false, nativeAndSaveCodePreserved = true, liveAcceptance = "pending author review" };
    }
    static ModuleDefinition Read(byte[] bytes) => ModuleDefinition.ReadModule(new MemoryStream(bytes), new ReaderParameters { InMemory = true, AssemblyResolver = Resolver });
    static byte[] Write(ModuleDefinition m) { using var s = new MemoryStream(); m.Write(s); return s.ToArray(); }
    static int Main(string[] args)
    {
        try
        {
            Require(args.Length == 5 && args[0] is "prepare" or "verify", "Usage: prepare|verify <pinned-baseline.dll> <candidate.dll> <report.json> <game-directory>");
            foreach (var directory in new[] { "BepInEx/core", "BepInEx/plugins/000shcdese", "Stronghold Crusader Definitive Edition_Data/Managed" })
                Resolver.AddSearchDirectory(Path.Combine(args[4], directory));
            byte[] input = File.ReadAllBytes(args[1]);
            Require(Sha(input) == Baseline, "Wrong baseline SHA-256; refuse to modify another version");
            using var before = Read(input);
            CheckBaseline(before);
            byte[] output;
            if (args[0] == "prepare")
            {
                using var m = Read(input); Patch(m); output = Write(m);
            }
            else output = File.ReadAllBytes(args[2]);
            using var after = Read(output);
            var result = Verify(before, after);
            // Negative regression: any native/render/save/body drift must be rejected.
            using var bad = Read(output);
            var preserved = bad.GetType("LandscapeThemes.ThemePlugin").Methods.Single(m => m.Name == "Start");
            preserved.Body.Instructions.Insert(0, Instruction.Create(OpCodes.Nop));
            bool rejected = false;
            try { Verify(before, bad); } catch (InvalidOperationException) { rejected = true; }
            Require(rejected, "Injected preservation regression was not rejected");
            if (args[0] == "prepare")
            {
                Require(!File.Exists(args[2]), "Output already exists; do not overwrite prior candidate");
                Directory.CreateDirectory(Path.GetDirectoryName(Path.GetFullPath(args[2]))!);
                File.WriteAllBytes(args[2], output);
            }
            File.WriteAllText(args[3], JsonSerializer.Serialize(new { schema = "legacy_menu_retirement/1", version = Version,
                inputSha256 = Sha(input), outputSha256 = Sha(output), result, injectedPreservationDriftRejected = rejected }, Json) + "\n");
            Console.WriteLine("PASS: legacy selector retired; all other executable methods and metadata preserved; injected drift rejected.");
            return 0;
        }
        catch (Exception e) { Console.Error.WriteLine("REFUSED: " + e.Message); return 1; }
    }
}
