# Mamut Platform Architecture

The Mamut Platform is a multi-stack ecosystem spanning Rust, C, TypeScript, Java, Scala, C#, .NET, and Go.

## Core Components

### 1. **mamut-diverter** (The Gateway)
- **Role:** Entry point, traffic management, and routing logic.
- **Tech:** Rust (core), C, TypeScript, Python (management).
- **Communication:** gRPC/Protobuf.

### 2. **mamut-lab** (Experimental)
- **Role:** R&D for Rust-based prototypes and verification tools.
- **Tech:** Pure Rust.

### 3. **cosmosflink** (Big Data)
- **Role:** Data processing backbone and stream processing.
- **Tech:** Apache Flink (Java/Scala), C# (consumers/producers).

### 4. **durable-functions** (Orchestration)
- **Role:** Serverless state management and cloud-native workflows.
- **Tech:** .NET Core, Go, React (dashboard).

---

## Common Debugging Scenarios

- **Trace flow:** Start at `mamut-diverter` -> Check Flink jobs in `cosmosflink` -> Inspect state in `durable-functions`.
- **Schema mismatches:** Cross-reference `.proto` files in `mamut-diverter/proto/` against consumers in other repos.
- **Deployment failures:** Check SuperPlane execution logs if triggered via automation.
