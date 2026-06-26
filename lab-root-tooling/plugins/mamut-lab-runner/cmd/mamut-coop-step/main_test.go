package main

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func makeCoopLab(t *testing.T) (string, string) {
	t.Helper()
	root := t.TempDir()
	runsRoot := filepath.Join(root, "runs", "mamut-lab-n8n")
	for _, dir := range []string{
		filepath.Join(root, "workspace", "systems", "foo"),
		filepath.Join(root, "forks", "systems", "foo"),
		filepath.Join(root, "plugins", "mamut-lab-runner", "flows"),
		filepath.Join(root, "plugins", "mamut-lab-runner", "profiles"),
		filepath.Join(root, "plugins", "mamut-lab-runner", "project-policies"),
		runsRoot,
	} {
		if err := os.MkdirAll(dir, 0o755); err != nil {
			t.Fatal(err)
		}
	}
	return root, runsRoot
}

func writeCoopInput(t *testing.T, runsRoot, runID string, input map[string]any) string {
	t.Helper()
	runDir := filepath.Join(runsRoot, runID)
	if err := os.MkdirAll(runDir, 0o755); err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(runDir, "input.json")
	data, err := json.Marshal(input)
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, data, 0o644); err != nil {
		t.Fatal(err)
	}
	return path
}

func writeFakeCoop(t *testing.T, root string) (string, string) {
	t.Helper()
	argvPath := filepath.Join(root, "coop-argv.txt")
	bin := filepath.Join(root, "coop")
	script := `#!/bin/sh
printf '%s\n' "$@" > "$FAKE_COOP_ARGV"
cat <<'JSON'
{"schema_version":1,"action":"waiting_approval","task":{"id":"task-1","description":"fake","status":"in_progress","sandbox":"read-only","capabilities":[],"flow":"mamut_codex_pipeline","profile":"mamut_codex","policy":"mamut_codex"},"current_state":"plan_check","current_role":"human","flow_id":"mamut_codex_pipeline","profile_id":"mamut_codex","policy_id":"mamut_codex","pending_approval":{"state_id":"plan_check","options":["approve","return-to-step","reject"],"return_to":"plan"},"handoff_count":1,"stepper_snapshot":"/tmp/snapshot","workflow_state":"/tmp/state","generated_artifacts":"/tmp/generated","error":""}
JSON
`
	if err := os.WriteFile(bin, []byte(script), 0o755); err != nil {
		t.Fatal(err)
	}
	return bin, argvPath
}

func TestValidateTarget(t *testing.T) {
	root, _ := makeCoopLab(t)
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
		{"danger rejected", "workspace/systems/foo", "danger-full-access", "danger_forbidden"},
		{"traversal rejected", "workspace/../systems/foo", "read-only", "bad_target"},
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
			if got := errorFrom(err).Code; got != tc.wantErr {
				t.Fatalf("got %s, want %s", got, tc.wantErr)
			}
		})
	}
}

func TestInputFileMustStayUnderRunRoot(t *testing.T) {
	root, runsRoot := makeCoopLab(t)
	cfg := config{
		RunID:     "20260428T110000Z-input",
		InputFile: filepath.Join(root, "outside.json"),
		RunsRoot:  runsRoot,
	}
	_, err := validateInputFilePath(cfg)
	if err == nil {
		t.Fatal("expected input-file validation error")
	}
	if got := errorFrom(err).Code; got != "input_file_outside_run_root" {
		t.Fatalf("got %s", got)
	}
}

func TestInitCreatesRunDirectories(t *testing.T) {
	root, runsRoot := makeCoopLab(t)
	runID := "20260428T110000Z-init"
	result, code := run(config{
		Action:   "init",
		RunID:    runID,
		RunsRoot: runsRoot,
		LabRoot:  root,
	})
	if code != 0 || !result.OK || result.StepKind != "initialized" {
		t.Fatalf("init failed: code=%d result=%+v", code, result)
	}
	for _, dir := range []string{"artifacts", "logs", "state", "cooperations", "generated"} {
		if _, err := os.Stat(filepath.Join(runsRoot, runID, dir)); err != nil {
			t.Fatalf("missing %s: %v", dir, err)
		}
	}
}

func TestShellInjectionCorpusStaysLiteral(t *testing.T) {
	root, runsRoot := makeCoopLab(t)
	fakeCoop, argvPath := writeFakeCoop(t, root)
	t.Setenv("FAKE_COOP_ARGV", argvPath)

	runID := "20260428T110000Z-injection"
	markers := []string{
		filepath.Join(root, "marker-semicolon"),
		filepath.Join(root, "marker-substitution"),
		filepath.Join(root, "marker-backtick"),
	}
	corpus := "; touch " + markers[0] + " $(touch " + markers[1] + ") `touch " + markers[2] + "` ${IFS}"
	inputPath := writeCoopInput(t, runsRoot, runID, map[string]any{
		"target":  "workspace/systems/foo",
		"sandbox": "read-only",
		"idea":    corpus,
	})

	result, code := run(config{
		Action:           "start",
		RunID:            runID,
		InputFile:        inputPath,
		RunsRoot:         runsRoot,
		LabRoot:          root,
		CoopBin:          fakeCoop,
		MaxWallclockSecs: 10,
	})
	if code != 0 || !result.OK {
		t.Fatalf("run failed: code=%d result=%+v", code, result)
	}
	for _, marker := range markers {
		if _, err := os.Stat(marker); err == nil {
			t.Fatalf("shell corpus changed host state: %s exists", marker)
		}
	}
	argvData, err := os.ReadFile(argvPath)
	if err != nil {
		t.Fatal(err)
	}
	if strings.Contains(string(argvData), "touch ") || strings.Contains(string(argvData), "${IFS}") {
		t.Fatalf("operator text escaped into coop argv:\n%s", argvData)
	}
	taskData, err := os.ReadFile(filepath.Join(runsRoot, runID, "state", "cooperations-task.json"))
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(string(taskData), corpus) {
		t.Fatal("operator text was not preserved literally in the task file")
	}
}

func TestApprovalInputSuppliesResumeDecision(t *testing.T) {
	cfg := mergeApprovalInput(config{Action: "resume"}, runInput{
		Approval: approval{Decision: "edit", Note: "revise safely", ReturnTo: "plan"},
	})
	if err := validateResumeDecision(cfg); err != nil {
		t.Fatal(err)
	}
	argv := buildCoopArgv(cfg, runInput{}, "/tmp/task.json")
	got := strings.Join(redactArgv(argv), " ")
	if !strings.Contains(got, "--decision edit") {
		t.Fatalf("missing decision in argv: %s", got)
	}
	if strings.Contains(got, "revise safely") {
		t.Fatalf("approval note was not redacted: %s", got)
	}
}

func TestWorkspaceWriteLock(t *testing.T) {
	root, runsRoot := makeCoopLab(t)
	target := filepath.Join(root, "workspace", "systems", "foo")
	release, err := acquireTargetLock(runsRoot, target, "20260428T110000Z-a", "start", 60)
	if err != nil {
		t.Fatal(err)
	}
	defer release()
	_, err = acquireTargetLock(runsRoot, target, "20260428T110000Z-b", "start", 60)
	if err == nil {
		t.Fatal("expected target lock error")
	}
	if got := errorFrom(err).Code; got != "target_locked" {
		t.Fatalf("got %s", got)
	}
}
