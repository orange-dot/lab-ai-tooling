from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass(slots=True)
class RepoRecord:
    id: str
    path: str
    family: str
    theme: str
    origin_kind: str
    pair_id: str
    primary_stack: str
    readme_path: str | None
    docs_entry: str | None
    smoke_command: str | None
    proof_level: str | None
    agent_docs: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(slots=True)
class SmokeRunRecord:
    repo_id: str
    command_id: str
    cwd: str
    started_at: str
    ended_at: str
    exit_code: int
    proof_level: str
    artifacts: list[str] = field(default_factory=list)
    stdout_log: str = ""
    stderr_log: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(slots=True)
class SnapshotDiffRecord:
    pair_id: str
    fork_path: str
    workspace_path: str
    changed_files: list[str]
    doc_only: bool
    contract_hits: list[str]
    summary: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(slots=True)
class DriftFinding:
    repo_id: str
    source_type: str
    target_type: str
    severity: str
    path_a: str
    path_b: str
    rule_id: str
    finding: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(slots=True)
class EvidenceBundle:
    repo_id: str
    run_id: str
    sources: list[str]
    outputs: list[str]
    checks: list[str]
    summary_md: str

    def to_dict(self) -> dict:
        return asdict(self)
