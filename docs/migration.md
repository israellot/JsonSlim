# Move a hot read from System.Text.Json to JsonSlim

Keep the existing writer and other endpoints. Pick one concrete read, install JsonSlim in its project and import the project's root namespace. Replace `JsonSerializer.Deserialize(bytes, AppContext.Default.Price)` (using your generated context name) with `JsonSlimParser.Deserialize<Price>(bytes)`.

1. Check the wire names. Replace a global camel-case policy with explicit `[JsonPropertyName]` mappings where necessary. JsonSlim does not consume JsonSerializerOptions. Keep converter-dependent contracts on their current reader.
2. Compare outputs on production-shaped fixtures. Include missing init properties, duplicate keys, explicit null, numeric overflow, escaped names and malformed ignored fields. An omitted init property can retain its initializer. Check exceptions as well as successful values.
3. For an open generic wrapper, register each otherwise undiscovered root. Place this before type declarations in the consuming assembly, with your own model in scope.

```csharp
using JsonSlim;
[assembly: JsonSlimSerializable(typeof(Price))]
```

Measure both versions before expanding the migration. For the older JsonSkim package, see the [rename instructions](../src/JsonSlim/README.md#migrating-from-jsonskim).
