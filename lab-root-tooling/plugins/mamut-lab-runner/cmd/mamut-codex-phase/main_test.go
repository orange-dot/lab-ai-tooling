package main

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func makeLab(t *testing.T) (string, string) {
	t.Helper()
	root := t.TempDir()
	runsRoot := filepath.Join(root, "runs", "mamut-lab-n8n")
	dirs := []string{
		filepath.Join(root, "workspace", "systems", "foo"),
		filepath.Join(root, "forks", "systems", "foo"),
		filepath.Join(root, "plugins", "modern-c-library", "references"),
		filepath.Join(root, "plugins", "cpp-core-guidelines", "skills", "theme-safety-reviewer"),
		filepath.Join(root, "plugins", "mamut-lab-runner", "profiles"),
		runsRoot,
	}
	for _, dir := range dirs {
		if err := os.MkdirAll(dir, 0o755); err != nil {
			t.Fatal(err)
		}
	}
	if err := os.WriteFile(filepath.Join(root, "plugins", "modern-c-library", "references", "index.md"), []byte("modern c index"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(root, "plugins", "cpp-core-guidelines", "skills", "theme-safety-reviewer", "SKILL.md"), []byte("safety skill"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(root, "plugins", "mamut-lab-runner", "profiles", "mamut_codex.yaml"), []byte("version: 1\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	return root, runsRoot
}

func TestValidateTarget(t *testing.T) {
	root, _ := makeLab(t)
	cases := []struct {
		name    string
		target  string
		sandbox string
		wantErr string
	}{
		{"workspace read", "workspace/systems/foo", "read-only", ""},
		{"workspace write", "workspace/systems/foo", "workspace-write", ""},
		{"forks read", "forks/systems/foo", "read-only", ""},
		{"forks write", "forks/systems/foo", "workspace-write", "forks_write_forbidden"},
		{"traversal", "workspace/../etc", "read-only", "outside_allowed_roots"},
		{"absolute outside", "/etc", "read-only", "outside_allowed_roots"},
	}

	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			_, _, err := validateTarget(root, tc.target, tc.sandbox)
			if tc.wantErr == "" {
				if err != nil {
					t.Fatalf("unexpected error: %v", err)
				}
				return
			}
			if err == nil {
				t.Fatalf("expected %s", tc.wantErr)
			}
			got := phaseErrFromError(err).Code
			if got != tc.wantErr {
				t.Fatalf("got %s, want %s", got, tc.wantErr)
			}
		})
	}
}

func TestInputFileMustBeUnderRunsRoot(t *testing.T) {
	root, runsRoot := makeLab(t)
	_, err := validateInputFilePath(runsRoot, filepath.Join(root, "outside.json"))
	if err == nil {
		t.Fatal("expected error")
	}
	if got := phaseErrFromError(err).Code; got != "input_file_outside_runs_root" {
		t.Fatalf("got %s", got)
	}
}

func TestResolveCapabilities(t *testing.T) {
	root, _ := makeLab(t)
	text, err := resolveCapabilities(root, []string{
		"plugin:modern-c-library",
		"plugin_skill:cpp-core-guidelines:theme-safety-reviewer",
	})
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if text == "" {
		t.Fatal("expected inlined capability text")
	}
	_, err = resolveCapabilities(root, []string{"plugin:missing"})
	if err == nil {
		t.Fatal("expected missing plugin error")
	}
	if got := phaseErrFromError(err).Code; got != "missing_plugin_reference" {
		t.Fatalf("got %s", got)
	}
}

func TestDryRunWritesStateAndReplays(t *testing.T) {
	root, runsRoot := makeLab(t)
	inputPath := filepath.Join(runsRoot, "input.json")
	input := map[string]any{
		"target":       "workspace/systems/foo",
		"sandbox":      "read-only",
		"profile":      "mamut_codex",
		"capabilities": []string{"plugin:modern-c-library"},
		"idea":         "test idea",
		"dry_run":      true,
	}
	data, err := json.Marshal(input)
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(inputPath, data, 0o644); err != nil {
		t.Fatal(err)
	}

	cfg := config{
		RunID:            "20260427T120000Z-test",
		Phase:            "architect",
		InputFile:        inputPath,
		RunsRoot:         runsRoot,
		LabRoot:          root,
		MaxTurns:         1,
		MaxWallclockSecs: 10,
	}
	first, code := executePhase(cfg)
	if code != 0 || !first.OK || first.Artifact == nil || first.StateFragment == nil {
		t.Fatalf("first run failed: code=%d result=%+v", code, first)
	}
	second, code := executePhase(cfg)
	if code != 0 || !second.OK || !second.Replay {
		t.Fatalf("second run did not replay: code=%d result=%+v", code, second)
	}
}

func TestImplementSandboxOverridesBaseSandbox(t *testing.T) {
	root, runsRoot := makeLab(t)
	inputPath := filepath.Join(runsRoot, "input.json")
	input := map[string]any{
		"target":           "workspace/systems/foo",
		"sandbox":          "read-only",
		"implementSandbox": "workspace-write",
		"profile":          "mamut_codex",
		"capabilities":     []string{"plugin:modern-c-library"},
		"idea":             "test idea",
		"dry_run":          true,
	}
	data, err := json.Marshal(input)
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(inputPath, data, 0o644); err != nil {
		t.Fatal(err)
	}

	result, code := executePhase(config{
		RunID:            "20260427T120000Z-impl",
		Phase:            "implement",
		InputFile:        inputPath,
		RunsRoot:         runsRoot,
		LabRoot:          root,
		MaxTurns:         1,
		MaxWallclockSecs: 10,
	})
	if code != 0 || !result.OK || result.Artifact == nil {
		t.Fatalf("implement phase failed: code=%d result=%+v", code, result)
	}
	artifact, err := os.ReadFile(result.Artifact.Path)
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(string(artifact), "- sandbox: `workspace-write`") {
		t.Fatalf("artifact did not use implementSandbox override:\n%s", artifact)
	}
}

func TestGeminiReviewCommand(t *testing.T) {
	t.Setenv("MAMUT_GEMINI_MODEL", "")
	cfg := config{Phase: "gemini_review", Sandbox: "read-only"}
	executable, argv, prompt := commandForPhase(cfg, "/tmp/target", phaseInput{Idea: "test idea"}, "", "", modelForPhase(cfg.Phase))
	if executable != "gemini" {
		t.Fatalf("got executable %q, want gemini", executable)
	}
	if len(argv) != 2 || argv[0] != "-p" || argv[1] != prompt {
		t.Fatalf("unexpected gemini argv: %#v", argv)
	}
}

func TestGeminiReviewIncludesRunDirAndPriorArtifact(t *testing.T) {
	t.Setenv("MAMUT_GEMINI_MODEL", "")
	_, runsRoot := makeLab(t)
	cfg := config{RunID: "20260427T120000Z-review", Phase: "gemini_review", Sandbox: "read-only", RunsRoot: runsRoot}
	paths := phasePaths(config{RunID: cfg.RunID, Phase: "architect", RunsRoot: runsRoot})
	if err := os.MkdirAll(filepath.Dir(paths.artifactPath), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(paths.artifactPath, []byte("architect artifact body"), 0o644); err != nil {
		t.Fatal(err)
	}

	executable, argv, prompt := commandForPhase(cfg, "/tmp/target", phaseInput{Idea: "test idea"}, "", "", modelForPhase(cfg.Phase))
	if executable != "gemini" {
		t.Fatalf("got executable %q, want gemini", executable)
	}
	wantRunDir := filepath.Join(runsRoot, cfg.RunID)
	if len(argv) != 4 || argv[0] != "--include-directories" || argv[1] != wantRunDir || argv[2] != "-p" || argv[3] != prompt {
		t.Fatalf("unexpected gemini argv: %#v", argv)
	}
	if !strings.Contains(prompt, "## Prior Phase Artifacts") || !strings.Contains(prompt, "architect artifact body") {
		t.Fatalf("prompt did not inline prior artifact:\n%s", prompt)
	}
}

func TestLegacyClaudeReviewUsesGemini(t *testing.T) {
	t.Setenv("MAMUT_GEMINI_MODEL", "")
	cfg := config{Phase: "claude_review", Sandbox: "read-only"}
	executable, argv, prompt := commandForPhase(cfg, "/tmp/target", phaseInput{Idea: "test idea"}, "", "", modelForPhase(cfg.Phase))
	if executable != "gemini" {
		t.Fatalf("got executable %q, want gemini", executable)
	}
	if len(argv) != 2 || argv[0] != "-p" || argv[1] != prompt {
		t.Fatalf("unexpected legacy review argv: %#v", argv)
	}
}

func TestGeminiModelOverride(t *testing.T) {
	t.Setenv("MAMUT_GEMINI_MODEL", "gemini-2.5-pro")
	cfg := config{Phase: "gemini_final", Sandbox: "read-only"}
	executable, argv, prompt := commandForPhase(cfg, "/tmp/target", phaseInput{Idea: "test idea"}, "", "", modelForPhase(cfg.Phase))
	if executable != "gemini" {
		t.Fatalf("got executable %q, want gemini", executable)
	}
	if len(argv) != 4 || argv[0] != "-m" || argv[1] != "gemini-2.5-pro" || argv[2] != "-p" || argv[3] != prompt {
		t.Fatalf("unexpected gemini model argv: %#v", argv)
	}
}

func TestFailedStateDoesNotReplay(t *testing.T) {
	_, runsRoot := makeLab(t)
	cfg := config{RunID: "20260427T120000Z-failed", Phase: "claude_review", RunsRoot: runsRoot}
	paths := phasePaths(cfg)
	if err := os.MkdirAll(filepath.Dir(paths.artifactPath), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.MkdirAll(filepath.Dir(paths.statePath), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(paths.artifactPath, []byte("failed"), 0o644); err != nil {
		t.Fatal(err)
	}
	state, err := json.Marshal(phaseResult{SchemaVersion: schemaVersion, OK: false, Phase: "claude_review", Executable: "claude"})
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(paths.statePath, state, 0o644); err != nil {
		t.Fatal(err)
	}
	if _, replay := loadReplay(paths.statePath, paths.artifactPath); replay {
		t.Fatal("failed phase state must not replay")
	}
}

func TestWorkspaceWriteLock(t *testing.T) {
	root, runsRoot := makeLab(t)
	target := filepath.Join(root, "workspace", "systems", "foo")
	release, err := acquireTargetLock(runsRoot, target, "20260427T120000Z-a", "implement", 60)
	if err != nil {
		t.Fatal(err)
	}
	defer release()
	_, err = acquireTargetLock(runsRoot, target, "20260427T120000Z-b", "implement", 60)
	if err == nil {
		t.Fatal("expected target lock error")
	}
	if got := phaseErrFromError(err).Code; got != "target_locked" {
		t.Fatalf("got %s", got)
	}
}
