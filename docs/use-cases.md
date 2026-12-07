# Where selective JSON deserialization helps

## Extract routing fields from a large response

For a webhook that dispatches on a numeric account ID and event kind, model only those values. Mirror the nesting of the input with small records. JsonSlim walks the other fields without building their object graphs. Keep the original bytes separately if a downstream handler needs the full payload.

## Parse UTF-8 without managed allocations on a hot path

Start with a caller-owned byte span and a readonly record struct containing numeric values. Keep the result strongly typed to avoid boxing. Measure the complete path, including any conversion from text, logging and collection building. Selecting a string or returning an array changes the allocation budget.

## Process a large array one element at a time

Use synchronous stream enumeration when a file contains one top-level array. Aggregate each result as it arrives. Calling ToList retains all the selected elements. For asynchronous network backpressure, consider System.Text.Json's DeserializeAsyncEnumerable.

## Deploy a Native AOT worker

Keep concrete parser calls visible at build time. Publish for the target runtime with `dotnet publish -c Release -r linux-x64 -p:PublishAot=true` on a suitable build host, substituting your RID. Exercise each root in the published binary, especially roots reached only through generic wrappers.
