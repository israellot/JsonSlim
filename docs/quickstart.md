# Read selected JSON fields in C# with JsonSlim

Create a .NET 10 console app. The JsonSlim NuGet package includes the source generator.

```sh
dotnet new console -n Orders -f net10.0
cd Orders
dotnet add package JsonSlim --version 0.1.0
```

Replace Program.cs and run `dotnet run -c Release`. The output is `42`.

```csharp
using Orders;
using System.Text.Json.Serialization;

var bytes = """{"order_id":42,"items":[{"sku":17,"qty":2}]}"""u8;
var order = JsonSlimParser.Deserialize<OrderKey>(bytes);
Console.WriteLine(order.Id);

public readonly record struct OrderKey(
    [property: JsonPropertyName("order_id"), JsonRequired] int Id);
```

The generator sees the concrete call and emits an internal parser in your project's root namespace (`Orders` here). The mapping selects one required integer. The reader still checks the syntax of the entire items array. Omitting `order_id` throws `System.Text.Json.JsonException`.

For an existing project, import its own root namespace. Add the package to the project containing the call. No serializer context or runtime registration is needed for this example.

## Further reading

[Use cases](use-cases.md) · [Limitations](limitations.md) · [More examples](examples.md) · [Agent skill](https://github.com/israellot/agent-skills/tree/main/skills/dotnet-json-performance)
