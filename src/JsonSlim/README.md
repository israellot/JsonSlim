# JsonSlim

JsonSlim projects selected JSON fields into .NET 10 types. Call the generated parser with the type you want. The generator discovers concrete type arguments at compile time, including closed collections and types from referenced assemblies.

```csharp
namespace MyApp; // The project's RootNamespace.

internal readonly record struct RequestKey(int Status, long ElapsedUs);

internal static class Requests
{
    public static RequestKey FromString(string json) =>
        JsonSlimParser.Deserialize<RequestKey>(json);

    public static IEnumerable<RequestKey> FromArray(Stream utf8) =>
        JsonSlimParser.EnumerateArray<RequestKey>(utf8);
}
```

[Quickstart](https://github.com/israellot/JsonSlim/blob/main/docs/quickstart.md) · [When to use it](https://github.com/israellot/JsonSlim/blob/main/docs/decision-guide.md) · [Examples](https://github.com/israellot/JsonSlim/blob/main/docs/examples.md) · [Migration](https://github.com/israellot/JsonSlim/blob/main/docs/migration.md) · [Benchmark comparison](https://github.com/israellot/JsonSlim/blob/main/docs/comparison.md)

## Migrating from JsonSkim

Replace the `JsonSkim` package reference with `JsonSlim` and rebuild projects that depend on the old assembly. In C#, change `using JsonSkim;` to `using JsonSlim;` and call `JsonSlimParser` in the same application namespace as before. Rename any `[JsonSkimSerializable]` and `[JsonSkimParserName]` attributes to `[JsonSlimSerializable]` and `[JsonSlimParserName]`. An explicitly configured parser name keeps its configured value. In analyzer configuration and suppressions, replace the `JSONSKIM` diagnostic prefix with `JSONSLIM` and keep the numeric suffix.

## Parser methods

| Method | Input and result |
| --- | --- |
| `T? Deserialize<T>(ReadOnlySpan<byte> utf8, int maxDepth = 64)` | Decode one complete UTF-8 JSON value. |
| `T? Deserialize<T>(ReadOnlySpan<char> json, int maxDepth = 64)` | Decode a C# string or slice. Strict UTF-16 transcoding uses temporary UTF-8 storage and rejects unpaired surrogates. |
| `T? Deserialize<T>(Stream utf8, int maxDepth = 64)` | Decode one UTF-8 value, reading synchronously from the current position through EOF. |
| `IEnumerable<T?> EnumerateArray<T>(Stream utf8, int maxDepth = 64)` | Read one top-level array incrementally and yield owned elements. The outer array counts toward the depth limit. |

Pass a positive `maxDepth`. Zero and negative values throw `ArgumentOutOfRangeException`. A null stream throws `ArgumentNullException`.

Streams can be non-seekable and remain open. The stream decoder validates and discards ignored subtrees as bytes arrive. Its scratch storage can grow with a selected scalar, such as a string. The stream cursor releases token buffers over 64 KiB after handing the token to the decoder or if the token read throws. Enumerate the returned sequence once. Advancing a second enumerator throws `InvalidOperationException`, including after early termination. Finishing enumeration validates the closing bracket and trailing input. Breaking early leaves the remaining input unchecked, and buffered reads may have advanced the stream beyond the last yielded element.

Use `Deserialize<RequestKey[]>(input)` to materialize an array, or `EnumerateArray<RequestKey>(stream)` to process each element as it arrives. An unmanaged element can be assigned directly into caller-owned stack storage. Strings and collections own their storage and survive input-buffer reuse.

## Optional registration and parser naming

The generator emits an internal parser in the consuming project's root namespace. Libraries can expose a public method that calls their parser. A closed call such as `JsonSlimParser.Deserialize<RequestKey>(json)` discovers the root automatically. Nested member types are discovered recursively. A generic model can forward, reorder, or fix type arguments on its recursive members. For example, `Chain<string, bool>` can refer to `Chain<bool, int>` and then to `Chain<int, int>`. A cycle that repeatedly wraps its own argument, such as `Node<T>` referring to `Node<List<T>>`, produces a generator diagnostic. For an open generic helper such as `Deserialize<T>(json)`, each concrete root must be discovered elsewhere in the project or registered explicitly. An unknown root throws `NotSupportedException` before consuming the stream.

MSBuild defaults `RootNamespace` to the project name. For a project named `3d-viewer.Core`, JsonSlim generates the parser in `_3d_viewer.Core`. It replaces invalid identifier characters with underscores and prefixes a leading digit with an underscore. Keyword segments such as `event` and `@event` both map to the C# spelling `@event`. Unicode formatting characters are omitted from the namespace name. An empty segment, as in `App..Core`, reports `JSONSLIM003`.

Annotate a model with `[JsonSlimSerializable]` to include it explicitly. Assembly attributes can register closed collections or external types and rename the generated parser.

```csharp
using JsonSlim;

[assembly: JsonSlimParserName("AuditParser")]
[assembly: JsonSlimSerializable(typeof(List<DateOnly>))]

// Inside the project's root namespace, use AuditParser.Deserialize<T>(...).
```

## Supported types

The following types work at the root, as members, and as collection elements.

| Family | Supported targets |
| --- | --- |
| Models | Concrete classes, structs, records, and readonly record structs with a usable construction contract |
| Collections | One-dimensional and jagged arrays, `List<T>`, `Dictionary<string,T>`, and concrete subclasses of either collection with an accessible parameterless constructor |
| Scalars | Strings, chars, booleans, signed and unsigned 8/16/32/64/128-bit integers, `Half`, `float`, `double`, and `decimal` |
| Other values | Numeric enums using their underlying integer range, `Guid`, `DateTime`, `DateTimeOffset`, `DateOnly`, `TimeOnly`, `TimeSpan`, and nullable forms of supported value types |
| Binary | `byte[]` decoded from a Base64 JSON string |

## Models and validation

- Input is BOM-free JSON. The decoder validates the entire document, including UTF-8 and escapes in ignored values. Error offsets are zero-based from the start of the supplied input. String and character-span inputs use UTF-16 code units, so the offset can index the original text. UTF-8 byte spans and streams use byte offsets. An invalid UTF-8 sequence reports its first byte even when a stream read splits the sequence. A malformed string escape points to the first invalid byte (or character for text input). A truncated escape points to the end of the supplied input. The default nesting limit is 64. Malformed input, a missing required property, or a value incompatible with the declared type throws `JsonException`. Numeric overflow errors name the target type and point to the start of the number, including its minus sign when present.
- Member names are case-sensitive after unescaping. Use `[JsonPropertyName]` and `[JsonIgnore]` to control the mapping. A mapped name containing an unpaired UTF-16 surrogate produces `JSONSLIM026` on the member declaration. Public setters and `init` accessors are supported. Use `[JsonInclude]` for fields or accessible non-public members. Distinct wire names on a base property and its overrides address the same virtual setter. An ignored `new` property leaves the base property available.
- A later duplicate supplies the final value. C# `required` and `[JsonRequired]` check presence. An explicit JSON `null` satisfies a required reference member, including one declared `string`. Nullable reference annotations are compile-time guidance. A non-nullable value type such as `int` rejects `null`. A missing-property error points just after the object’s closing brace. A C# required field needs `[JsonInclude]` or `[DataMember]` unless the selected constructor is marked `[SetsRequiredMembers]`. That constructor satisfies C# required members. Explicit `[JsonRequired]` still checks the input.
- JsonSlim prefers a public parameterless constructor, or the sole public constructor when parameterized. Use `[JsonConstructor]` to select an accessible constructor. The selected overload is preserved even when closing a generic model makes parameter types coincide or another constructor has higher C# overload priority. Its parameters bind to CLR member names case-insensitively and must match their types. JSON names can differ. Absent arguments use their optional defaults or the type's default value.
- A model with JSON members needs at least one writable or constructor-bound member. Otherwise the generator reports `JSONSLIM019`. Empty models and models that explicitly ignore all their members can still consume an object and validate its contents.
- An omitted writable or init-only member keeps its initialized value. This can differ from .NET 10 source-generated System.Text.Json for omitted init-only members. For models combining constructor arguments with other setters, JsonSlim invokes the setters after construction in JSON order, including every duplicate.
- Implement `System.Text.Json.Serialization.IJsonOnDeserializing` to run `void OnDeserializing()` once after construction, before JsonSlim applies setters or adds collection entries. JSON properties can overwrite defaults set by the callback. For a parameterized constructor, the callback sees the bound arguments. As in .NET 10, span and string inputs defer decoding setter values until after the callback. Stream inputs can decode nested values before constructing the parent.
- Implement `System.Text.Json.Serialization.IJsonOnDeserialized` to run `void OnDeserialized()` once per instance after its members or collection entries have been assigned. For a parameterless constructor, this callback runs before the missing-required-member check. For a parameterized constructor, that check runs before construction.
- String enum names, collection interfaces, custom converters, polymorphic type selection, and DOM targets are outside the supported model contract. Unsupported model shapes produce a diagnostic at the call or registration that requested the type. The generator continues to emit decoders for supported roots.

## DataContract attributes

A type marked with `[DataContract]` reads only the instance fields and properties marked with `[DataMember]` or `[JsonInclude]`. Each declaring type in an inheritance chain chooses its own policy. On an ordinary model, `[DataMember]` includes that member alongside eligible public properties. `[IgnoreDataMember]` and a read-time `[JsonIgnore]` both exclude a member.

```csharp
using System.Runtime.Serialization;

[DataContract]
public sealed class Player
{
    [DataMember(Name = "id", IsRequired = true)] public int Id { get; private set; }
    [DataMember(Name = "score")] public long Score;
    public string State { get; set; } = "new";
}
```

With `{"score":7,"State":"old","id":0}`, the parser sets `Score` to 7 and `Id` to 0. `State` keeps its initializer. Omitting `id` throws `JsonException`. Names resolve in order from `[JsonPropertyName]`, `DataMember.Name`, then the CLR name. `IsRequired` checks presence even when the constructor has `[SetsRequiredMembers]`.

A private field or setter marked with `[DataMember]` uses a generated `UnsafeAccessor`. Constructor parameters still bind by CLR name and type. Readonly fields and getter-only data members need a matching constructor parameter. When a separate project's reference assembly omits private members, generate the parser in the model project or compile against assembly metadata that contains those members.

`DataMember.Order`, `EmitDefaultValue`, and the contract's `Name` and `Namespace` have no effect on reading JSON. Enums retain their numeric representation. The generator reports unsupported contracts that request reference preservation, known-type polymorphism, `[OnDeserializing]` or `[OnDeserialized]` attributes, extension data, or custom collection contracts.

## Dictionaries and named collections

Use `Dictionary<string, T>` for an object whose names are data. Pass the dictionary type to `Deserialize<T>` or declare it as a model property. Keys are owned strings, `{}` produces an empty dictionary, and `null` produces a null dictionary.

```csharp
// In the project's root namespace.
var counts = JsonSlimParser.Deserialize<StatusCounts>("""{"ok":2,"OK":3}"""u8);
Console.WriteLine(counts!["ok"]); // 3

internal sealed class StatusCounts : Dictionary<string, int>
{
    public StatusCounts() : base(StringComparer.OrdinalIgnoreCase) { }
}

```

A named collection is constructed as its declared type. Dictionary keys use its comparer, and each JSON member becomes an entry, including names matching extra CLR properties on the subclass. Lists preserve element order.

The NuGet package includes the generator. For development via project references, reference `src/JsonSlim/JsonSlim.csproj` and reference `src/JsonSlim.Generator/JsonSlim.Generator.csproj` with `OutputItemType="Analyzer"` and `ReferenceOutputAssembly="false"`.

## Generic dispatch verification

The .NET 10.0.3 optimized JIT produced identical instruction sequences for the generic and direct calls across 128 roots (64 structs and 64 sealed classes) on native Apple ARM64 and the x64 runtime under Rosetta. The comparison covers all four entry points and uses closed type arguments at each call site. The check compares assembly, so it measures dispatch removal independently of stream I/O or transcoding time.

Run `python3 tools/benchmarks/verify_generic_dispatch.py` from the repository. To inspect a second architecture, set `JSONSLIM_JIT_HOST` to that runtime's `dotnet` executable. The [verification script](https://github.com/israellot/JsonSlim/blob/f9357ba0a1a3ea9ff0090d37a369dc08ba2eb1c1/tools/benchmarks/verify_generic_dispatch.py) generates the consumer and direct controls, runs both, and compares the disassembly for each pair.

## Package-provided Native AOT profiles

A release maintainer can include a tested, library-only MIBC with `dotnet pack -p:JsonSlimPackageProfile=/absolute/path/to/JsonSlim.mibc`. Native AOT applications consuming that package pick up the profile at publish time, including through transitive references. Consumers do not need training data or tools. Set `<JsonSlimUsePgoProfile>false</JsonSlimUsePgoProfile>` in the application project to opt out, for example when comparing with an application-specific profile. An ordinary JIT build does not use the asset.
