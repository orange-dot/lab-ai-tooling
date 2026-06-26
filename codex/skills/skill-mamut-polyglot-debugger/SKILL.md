---
name: skill-mamut-polyglot-debugger
description: Expert debugging guidance for the multi-stack Mamut Platform (Rust, Java, .NET, Go). Use this skill to trace traffic flows from mamut-diverter to cosmosflink and durable-functions, and to resolve gRPC/Protobuf schema mismatches across components.
---

# Mamut Polyglot Debugger

This skill helps you navigate and debug the complex `Mamut Platform` ecosystem.

## High-Level Workflow

### 1. Identify the Entry Point
- Traffic usually starts at `mamut-diverter/` (Rust/C).
- If traffic is failing to route, check `diverter` logs first.

### 2. Follow the Data Stream
- If traffic is routed but not processed, inspect `cosmosflink/` (Java/Scala).
- Verify the Flink job status and check for consumer errors.

### 3. Inspect Orchestration
- If state is inconsistent, check `durable-functions/` (.NET).
- Review the orchestrator function history and activity status.

## Specialized Tools & Checks

- **Protobuf Validation:** Check `mamut-diverter/proto/` for changes that might break consumers in other languages.
- **Trace Visualization:** Refer to the `cross-stack-trace-visualizer` plugin for a unified view of logs.
- **Architecture Reference:** Read [architecture.md](references/architecture.md) for a detailed component mapping.

## Heuristics

- **Start with `diverter`:** 80% of routing issues are in the Rust gateway.
- **Check serialization:** Common failures occur at the boundaries between Go/C# and the Protobuf definitions.
- **Consult `SuperPlane`:** If a deployment triggered the issue, check the SuperPlane execution logs via `superplane-agent-integration`.
