# Stream selected fields and reject malformed input

Run this as Program.cs in the Orders project from the [quickstart](quickstart.md). It prints 12. Only the amounts survive each read.

```csharp
using Orders;
using System.Text.Json;
using System.Text.Json.Serialization;

using var input = new MemoryStream("""[{"Amount":5,"tags":[]},{"Amount":7}]"""u8.ToArray());
decimal total = 0;
foreach (var row in JsonSlimParser.EnumerateArray<Payment>(input))
    total += row.Amount;
Console.WriteLine(total);

try
{
    JsonSlimParser.Deserialize<Payment>("""{"Amount":7,"ignored":[1,]}"""u8);
    throw new InvalidOperationException("Expected invalid JSON to fail");
}
catch (JsonException)
{
    // The ignored array contains a trailing comma.
}

public readonly record struct Payment([property: JsonRequired] decimal Amount);
```

For an already buffered document, pass the UTF-8 span directly. For text, pass a string. To retain a whole array, call `JsonSlimParser.Deserialize<Payment[]>(input)` on a fresh stream.
