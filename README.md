<p align="center">
  <img src="src/JsonSlim/jsonslim-logo.png" width="72" height="72" alt="">
</p>

<h1 align="center">JsonSlim</h1>

<p align="center">
  Source-generated JSON deserialization for .NET 10 and Native AOT
</p>

<p align="center">
  <a href="https://www.nuget.org/packages/JsonSlim"><img src="https://img.shields.io/nuget/v/JsonSlim" alt="NuGet version"></a>
  <a href="https://www.nuget.org/packages/JsonSlim"><img src="https://img.shields.io/nuget/dt/JsonSlim" alt="NuGet downloads"></a>
  <a href="https://github.com/israellot/JsonSlim/actions/workflows/ci.yml"><img src="https://github.com/israellot/JsonSlim/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI"></a>
  <a href="https://github.com/israellot/JsonSlim/actions/workflows/coverage.yml"><img src="https://github.com/israellot/JsonSlim/actions/workflows/coverage.yml/badge.svg?branch=main" alt="Coverage"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license"></a>
</p>

<p align="center">
  <a href="src/JsonSlim/README.md">API guide</a> ·
  <a href="samples/JsonSlimConsumer/Program.cs">Sample</a> ·
  <a href="#performance">Performance</a> ·
  <a href="#why-so-fast">Why so fast?</a>
</p>

JsonSlim generates a dedicated JSON reader for each C# type you pass to `Deserialize<T>`. Define just the fields you need. The reader validates and skips everything else, including nested objects and arrays.

[Quickstart](docs/quickstart.md) · [When to use it](docs/decision-guide.md) · [Examples](docs/examples.md) · [Migration](docs/migration.md) · [Benchmark comparison](docs/comparison.md)

## Install

```sh
dotnet add package JsonSlim
```

## Read selected fields

```csharp
using Orders; // Replace Orders with your project’s root namespace.

var json = """
    {
      "Sku": 4512,
      "SalePrice": 12.99,
      "Reviews": [{ "Stars": 5, "Comment": "Fits perfectly" }]
    }
    """u8;

var price = JsonSlimParser.Deserialize<ProductPrice>(json);
// ProductPrice { Sku = 4512, SalePrice = 12.99 }

public readonly record struct ProductPrice(int Sku, decimal SalePrice);
```

This call makes **zero managed allocations** after warmup. The parser reads the SKU and price directly from UTF-8 into a struct and skips the reviews array.

`JsonSlimParser` lives in your project's root namespace. The same call accepts a C# string, a character span, or a UTF-8 stream.

## Stream an array

```csharp
using var catalog = File.OpenRead("products.json");

foreach (var product in JsonSlimParser.EnumerateArray<ProductPrice>(catalog))
{
    if (product.SalePrice < 15m)
        Console.WriteLine(product.Sku);
}
```

`EnumerateArray<T>` reads one element at a time and leaves the stream open. To load the entire array, use `JsonSlimParser.Deserialize<ProductPrice[]>(stream)`. Both APIs read synchronously.

## Model support

Use classes, records, or structs, including nested models, arrays, lists, and string-keyed dictionaries. Names are case-sensitive. Use `[JsonPropertyName]` to map a different JSON name and `[JsonRequired]` to require a field.

JsonSlim supports the System.Text.Json callbacks `IJsonOnDeserializing` and `IJsonOnDeserialized`, along with `[DataContract]` and `[DataMember]` mappings.

[Supported types](src/JsonSlim/README.md#supported-types) · [Binding and validation](src/JsonSlim/README.md#models-and-validation) · [Data contracts](src/JsonSlim/README.md#datacontract-attributes)

## Performance

On the four workloads below, JsonSlim delivered **2.68× to 5.29×** the throughput of source-generated System.Text.Json. Times are BenchmarkDotNet medians per document or batch on an Apple M3 Max running .NET 10.0.3 with a warmed JIT.

| Workload | JsonSlim | System.Text.Json | Hand-written `Utf8JsonReader` |
| --- | ---: | ---: | ---: |
| 78 Best Buy products | **160.8 µs** | 850.9 µs | 321.6 µs |
| 30 GitHub events | **23.4 µs** | 68.8 µs | 62.9 µs |
| 654 plugin versions | **200.3 µs** | 537.7 µs | 455.4 µs |
| 1,024 request records | **545.3 µs** | 2,731.7 µs | 2,640.3 µs |

The product and request benchmarks allocate **0 B per batch** with JsonSlim. The event and plugin benchmarks include the cost of allocating strings and collections. With Native AOT on an AMD EPYC 7763, JsonSlim reached **6.13×** the throughput of source-generated System.Text.Json on the product benchmark.

[Methodology and x64 results](benchmarks/PublicFixtures/README.md) · [Native AOT results](benchmarks/PublicFixtures/NativeAOT.md) · [Raw measurements](benchmarks/PublicFixtures/results.csv)

## Why so fast?

In the `ProductPrice` example, JsonSlim validates every review but converts only two values to .NET types.

- **Specialized code.** The generator resolves constructors, setters, and field types at compile time. For `ProductPrice`, it emits direct calls to read an `int` and a `decimal`, then constructs the struct.
- **UTF-8 name matching.** The reader compares unescaped property names directly against UTF-8 constants. For larger models, it narrows the candidates by length and by bytes that distinguish similar names.
- **SIMD string scanning.** On supported hardware, the span reader scans 64 bytes at a time. A reusable bit mask marks quotes, backslashes, and control characters so nearby strings can share the same scan.
- **Low-cost validation.** When skipping a subtree, the span reader tracks nesting with one bit per level, checks up to eight digits at a time, and validates strings without allocating them.
- **Reuse across records.** If a large skipped object or array repeats within the same input, the span reader can reuse the earlier validation after an exact byte comparison and a nesting depth check.

[Generated readers](src/JsonSlim.Generator/JsonSlimGenerator.Objects.cs) · [String scanner](src/JsonSlim/JsonSlimReader.Strings.cs) · [Skip logic](src/JsonSlim/JsonSlimReader.Skip.cs) · [JIT analysis](src/JsonSlim/README.md#generic-dispatch-verification)

---

[Agent skill](https://github.com/israellot/agent-skills/tree/main/skills/dotnet-json-performance) · [Documentation index](llms.txt) · [Migration from JsonSkim](src/JsonSlim/README.md#migrating-from-jsonskim) · [Contributing](CONTRIBUTING.md) · [Issues](https://github.com/israellot/JsonSlim/issues) · [MIT license](LICENSE)
