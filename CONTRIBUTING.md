# Contributing to JsonSlim

JsonSlim uses a C# source generator to read selected JSON fields into .NET types. The [API guide](src/JsonSlim/README.md) documents the behavior callers rely on, including duplicate keys, constructor binding, and stream ownership.

## Build and test

Local builds and CI use the exact SDK in [global.json](global.json). Install that SDK side by side with other versions. Update the pin when adopting a servicing release and verify the packed Native AOT sample before merging the update. CI and the package verification script treat high and critical NuGet audit findings as errors. From the repository root, run:

```sh
dotnet restore JsonSlim.slnx --locked-mode
dotnet test -c Release --no-restore
bash tools/test-jsonslim-package.sh
```

Locked restore checks the direct and transitive dependencies against each project’s `packages.lock.json`. When updating a dependency, run `dotnet restore JsonSlim.slnx --force-evaluate` and `dotnet restore tools/reference --force-evaluate`, then review the lock-file changes. RID-specific restores, such as Native AOT benchmark workers, use a separate lock-file path under `obj` so they preserve the portable graph. The package script packs JsonSlim, restores a sample from a temporary local feed, and runs it. This catches errors that a project reference can hide, such as a missing generator in the package. Use Bash for the script (Git Bash works on Windows).

The runtime's public API baseline includes the reader types referenced by compiled consumers. Add new signatures to `src/JsonSlim/PublicAPI.Unshipped.txt` and document their behavior in XML comments. New generator diagnostics have stable IDs tracked in `src/JsonSlim.Generator/AnalyzerReleases.Unshipped.md`.

When changing a parser or generator, add a regression case covering the affected entry point. For changes to vectorized code, rerun the tests with hardware intrinsics disabled:

```sh
DOTNET_EnableHWIntrinsic=0 dotnet test -c Release --no-build
```

For changes to generator caching, use the [incremental generation benchmark](tools/benchmarks/GeneratorEdits/README.md) to measure emitter runs, elapsed time, and allocations.

For allocation-sensitive changes, run `dotnet run -c Release --project benchmarks/RequestKey -- --verify`. For changes affecting trimming or generated code, CI also runs `bash tools/test-jsonslim-package.sh --native-aot` on Linux x64, macOS ARM64, and Windows x64 with the native build toolchain installed.

## Report an issue or open a pull request

For a bug, include the SDK version, the target C# type, the parser method and input format, and a small JSON example with the expected and observed results. For a suspected vulnerability, use the [private reporting instructions](SECURITY.md).

Open a pull request against `main`. Explain what changes for callers and which checks you ran. If a performance claim motivates the change, include the workload, runtime, architecture, timings, and allocations. The [benchmark guide](benchmarks/PublicFixtures/README.md) gives the commands and fixtures for comparisons.

## Update the reading guides

Edit the Markdown in `docs/` and the library summary in `context7.json`. Run `python3 tools/build-guides.py` to refresh `llms.txt` and `llms-full.txt`. Include both generated files in the change. CI checks them with `--check`.
