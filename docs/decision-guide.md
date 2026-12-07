# Choosing a JSON reader for .NET

| Requirement | Starting point |
| --- | --- |
| Read a known subset of many similar documents on .NET 10 | Benchmark JsonSlim with a small concrete model. |
| Read and write a full contract, use custom converters, or consume async streams | System.Text.Json provides those APIs and ships with .NET. |
| Inspect unknown properties or edit arbitrary JSON | Use JsonDocument for inspection or JsonNode for edits. |
| Control token traversal or stop at the first match | Use Utf8JsonReader and decide how to handle duplicates and unchecked input. |
| Publish a Native AOT consumer | Both JsonSlim and source-generated System.Text.Json can work. Test the published executable on the deployment architecture. |

Start with the smallest model your application needs in **both** readers. Keep the same input representation, validation requirements and result ownership. Measure latency and allocated bytes after warmup. Include startup separately for short-lived tools. If parsing is a small part of request time, a second dependency may buy little.
