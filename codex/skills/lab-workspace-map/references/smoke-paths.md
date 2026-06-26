# Canonical Smoke Paths

## Strongly preferred

- `workspace/systems/ekk-runtime`
  `cmake -S . -B build && cmake --build build && ctest --test-dir build --output-on-failure`
- `workspace/systems/pc4-microkit-studio`
  `bash scripts/smoke.sh`
- `workspace/systems/mamut-sint-sw-remote-up-21-4`
  `cargo test --locked`
- `workspace/platform/cooperations`
  `go build -o coop ./cmd/coop`

## Useful validation paths

- `workspace/systems/mamut-music-os-remote-up-21-4`
  `make validate`
- `workspace/systems/mamut-diverter-remote-up-21-4`
  `make test`
- `workspace/systems/wmidi`
  `cargo test`
- `workspace/platform/azure-cosmos-dotnet-v3`
  `dotnet build Microsoft.Azure.Cosmos.sln --configuration Release`
- `workspace/platform/opentelemetry-dotnet`
  `dotnet build OpenTelemetry.slnx --configuration Release`
- `workspace/platform/runtime`
  `./build.sh --subset libs`

## Docs-first or no canonical smoke

- `workspace/platform/mamut-platform-remote-up-21-4`
- `workspace/systems/mamut-os-remote-up-21-4`
- `workspace/platform/superplane-remote-up-21-4` (historical / inactive)
