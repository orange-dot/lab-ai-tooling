package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestParsePolicy(t *testing.T) {
	policy, err := parsePolicy([]byte(`
version: 1
id: dotnet-runtime
upstream_repo: dotnet/runtime
fork_repo: orange-dot/runtime
fork_remote: fork
default_target: workspace/platform/runtime
default_base: main
branch_prefix: issue-
draft_pr_required: true
pr_comments_allowed: true
issue_comments_allowed: false
max_files_changed: 8
allowed_targets:
  - workspace/platform/runtime
allowed_write_phases:
  - branch_prepare
  - implement
search_queries:
  - repo:dotnet/runtime is:issue is:open
`))
	if err != nil {
		t.Fatal(err)
	}
	if policy.ID != "dotnet-runtime" || policy.UpstreamRepo != "dotnet/runtime" {
		t.Fatalf("unexpected policy: %+v", policy)
	}
	if !policy.DraftPRRequired || policy.IssueComments {
		t.Fatalf("bad bool parsing: %+v", policy)
	}
	if len(policy.AllowedTargets) != 1 || policy.AllowedTargets[0] != "workspace/platform/runtime" {
		t.Fatalf("bad allowed targets: %+v", policy.AllowedTargets)
	}
}

func TestWritePhaseRequiresApprovalToken(t *testing.T) {
	cfg := config{RunID: "20260427T120000Z-oss", Phase: "push_branch", ApprovalToken: "wrong"}
	policy := repoPolicy{ID: "test", AllowedWritePhases: []string{"push_branch"}}
	err := validateWriteApproval(cfg, policy)
	if err == nil {
		t.Fatal("expected missing approval error")
	}
	cfg.ApprovalToken = "approve:push_branch:20260427T120000Z-oss"
	if err := validateWriteApproval(cfg, policy); err != nil {
		t.Fatalf("expected approval to pass: %v", err)
	}
}

func TestValidateTargetUsesPolicyAllowlist(t *testing.T) {
	root := t.TempDir()
	target := filepath.Join(root, "workspace", "platform", "runtime")
	if err := os.MkdirAll(target, 0o755); err != nil {
		t.Fatal(err)
	}
	policy := repoPolicy{AllowedTargets: []string{"workspace/platform/runtime"}}
	resolved, err := validateTarget(root, "workspace/platform/runtime", policy)
	if err != nil {
		t.Fatalf("expected target to pass: %v", err)
	}
	if resolved != target {
		t.Fatalf("unexpected target: %s", resolved)
	}
	if _, err := validateTarget(root, "workspace/platform/other", policy); err == nil {
		t.Fatal("expected disallowed target to fail")
	}
}

func TestMergePolicyInputDerivesIssueBranch(t *testing.T) {
	input := phaseInput{IssueURL: "https://github.com/dotnet/runtime/issues/12345"}
	policy := repoPolicy{DefaultBase: "main", BranchPrefix: "issue-"}
	merged := mergePolicyInput(input, policy)
	if merged.IssueNumber != 12345 {
		t.Fatalf("expected issue number from URL, got %d", merged.IssueNumber)
	}
	if merged.BranchName != "issue-12345" {
		t.Fatalf("expected derived branch name, got %q", merged.BranchName)
	}
}

func TestDryRunSearchWritesArtifact(t *testing.T) {
	root := t.TempDir()
	runsRoot := filepath.Join(root, "runs")
	policyDir := filepath.Join(root, "plugins", "mamut-lab-runner", "oss-policies")
	if err := os.MkdirAll(policyDir, 0o755); err != nil {
		t.Fatal(err)
	}
	policyText := []byte(`
version: 1
id: test
upstream_repo: owner/repo
default_target: workspace/repo
allowed_targets:
  - workspace/repo
search_queries:
  - repo:owner/repo is:issue is:open
`)
	if err := os.WriteFile(filepath.Join(policyDir, "test.yaml"), policyText, 0o644); err != nil {
		t.Fatal(err)
	}
	cfg := config{
		RunID:            "20260427T120000Z-oss",
		Phase:            "search_candidates",
		RepoPolicy:       "test",
		LabRoot:          root,
		RunsRoot:         runsRoot,
		MaxCandidates:    3,
		MaxWallclockSecs: 10,
		DryRun:           true,
	}
	result, code := executePhase(cfg)
	if code != 0 || !result.OK {
		t.Fatalf("expected success, code=%d result=%+v", code, result)
	}
	if result.Artifact == nil {
		t.Fatal("expected artifact")
	}
	if _, err := os.Stat(result.Artifact.Path); err != nil {
		t.Fatalf("artifact missing: %v", err)
	}
}

func TestGeminiReviewCommand(t *testing.T) {
	t.Setenv("MAMUT_GEMINI_MODEL", "")
	cfg := config{Phase: "gemini_review"}
	executable, argv, prompt := commandForPhase(cfg, phaseInput{}, "", repoPolicy{}, "/tmp/repo")
	if executable != "gemini" {
		t.Fatalf("got executable %q, want gemini", executable)
	}
	if len(argv) != 2 || argv[0] != "-p" || argv[1] != prompt {
		t.Fatalf("unexpected gemini argv: %#v", argv)
	}
}

func TestGeminiReviewIncludesRunDirAndPriorArtifact(t *testing.T) {
	t.Setenv("MAMUT_GEMINI_MODEL", "")
	runsRoot := filepath.Join(t.TempDir(), "runs")
	cfg := config{RunID: "20260427T120000Z-oss", Phase: "gemini_review", RunsRoot: runsRoot}
	paths := phasePaths(config{RunID: cfg.RunID, Phase: "plan", RunsRoot: runsRoot})
	if err := os.MkdirAll(filepath.Dir(paths.artifactPath), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(paths.artifactPath, []byte("plan artifact body"), 0o644); err != nil {
		t.Fatal(err)
	}

	executable, argv, prompt := commandForPhase(cfg, phaseInput{}, "", repoPolicy{}, "/tmp/repo")
	if executable != "gemini" {
		t.Fatalf("got executable %q, want gemini", executable)
	}
	wantRunDir := filepath.Join(runsRoot, cfg.RunID)
	if len(argv) != 4 || argv[0] != "--include-directories" || argv[1] != wantRunDir || argv[2] != "-p" || argv[3] != prompt {
		t.Fatalf("unexpected gemini argv: %#v", argv)
	}
	if !strings.Contains(prompt, "## Prior Phase Artifacts") || !strings.Contains(prompt, "plan artifact body") {
		t.Fatalf("prompt did not inline prior artifact:\n%s", prompt)
	}
}

func TestLegacyClaudeReviewUsesGemini(t *testing.T) {
	t.Setenv("MAMUT_GEMINI_MODEL", "")
	cfg := config{Phase: "claude_review"}
	executable, argv, prompt := commandForPhase(cfg, phaseInput{}, "", repoPolicy{}, "/tmp/repo")
	if executable != "gemini" {
		t.Fatalf("got executable %q, want gemini", executable)
	}
	if len(argv) != 2 || argv[0] != "-p" || argv[1] != prompt {
		t.Fatalf("unexpected legacy review argv: %#v", argv)
	}
}

func TestGeminiModelOverride(t *testing.T) {
	t.Setenv("MAMUT_GEMINI_MODEL", "gemini-2.5-pro")
	cfg := config{Phase: "final_review"}
	executable, argv, prompt := commandForPhase(cfg, phaseInput{}, "", repoPolicy{}, "/tmp/repo")
	if executable != "gemini" {
		t.Fatalf("got executable %q, want gemini", executable)
	}
	if len(argv) != 4 || argv[0] != "-m" || argv[1] != "gemini-2.5-pro" || argv[2] != "-p" || argv[3] != prompt {
		t.Fatalf("unexpected gemini model argv: %#v", argv)
	}
}
