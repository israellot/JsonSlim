# When can C# deserialize JSON without allocating?

Suppose a catalog response contains reviews, descriptions and prices, but the caller only needs a SKU and a decimal price. There are two separate costs. The reader must recognize valid JSON throughout the document. The application only needs storage for two numbers.

A small value type handles the second cost. JsonSlim generates a reader for that type, matches names against UTF-8 input and validates skipped subtrees without creating review objects. With warmed code, existing bytes and this value result, the measured read can allocate zero managed bytes. Turning the result into a list or decoding a selected string changes that result.

## Compare equal work

In the [public fixtures](../benchmarks/PublicFixtures/README.md), the 78-product batch took 160.8 µs with JsonSlim, 850.9 µs with source-generated System.Text.Json and 321.6 µs with a handwritten Utf8JsonReader loop. JsonSlim allocated 0 B per batch. These are warmed .NET 10.0.3 JIT medians on an Apple M3 Max. The plugin workload retains strings and collections. Its JsonSlim median was 200.3 µs against 537.7 µs for System.Text.Json, with allocations in both.

To repeat the comparison on your service, start with the [required ID example](quickstart.md). Feed identical bytes to each implementation, return the same fields and check malformed tails. Measure allocations inside the parse loop with BenchmarkDotNet's MemoryDiagnoser. Then include transport and downstream work to see how much time the change saves per request.

For Native AOT, use the [separate published measurements](../benchmarks/PublicFixtures/NativeAOT.md) and repeat on your target. Keep System.Text.Json for features the [generated model](limitations.md) cannot represent.
