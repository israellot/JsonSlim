# JsonSlim input and model constraints

- JsonSlim 0.1.0 reads JSON on .NET 10. Use another API for writing JSON, asynchronous reads, a mutable DOM, runtime polymorphism, named enum strings or custom converters.
- Supply one BOM-free document. Names match case after unescaping. A later duplicate wins and setters can run more than once. Mark mandatory fields with `[JsonRequired]` and validate reference nulls separately. Missing optional constructor arguments can become zero or null.
- The default maximum nesting depth is 64, including ignored values. Limit incoming bytes separately. Syntax validation of ignored values cannot enforce their business rules.
- A stream stays open. Enumerate an array once and exhaust it for complete validation. A break can leave malformed trailing input unchecked and the underlying stream positioned beyond the yielded element.
- Exceptions report offsets in bytes for UTF-8 and UTF-16 code units for text. Text requires transcoding. Streams, selected strings, classes and collections can allocate.
- The generated parser is internal to the consumer assembly. Wrap it in a public method to share it across assemblies. See the [API guide](../src/JsonSlim/README.md) for constructor selection, supported collections and DataContract behavior.
