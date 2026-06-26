package main

import (
	"bytes"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"testing"
)

func makeGatewayLab(t *testing.T) (string, string) {
	t.Helper()
	root := t.TempDir()
	runsRoot := filepath.Join(root, "runs", "mamut-lab-temporal")
	for _, dir := range []string{
		filepath.Join(root, "workspace", "platform", "temporal"),
		filepath.Join(root, "forks", "platform", "temporal"),
		runsRoot,
	} {
		if err := os.MkdirAll(dir, 0o755); err != nil {
			t.Fatal(err)
		}
	}
	return root, runsRoot
}

func writeGatewayInput(t *testing.T, runsRoot, name string, req runRequest) string {
	t.Helper()
	path := filepath.Join(runsRoot, name)
	data, err := json.Marshal(req)
	if err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, data, 0o644); err != nil {
		t.Fatal(err)
	}
	return path
}

func TestValidateTarget(t *testing.T) {
	root, _ := makeGatewayLab(t)
	cases := []struct {
		name    string
		target  string
		sandbox string
		wantErr string
	}{
		{"workspace read", "workspace/platform/temporal", "read-only", ""},
		{"workspace write", "workspace/platform/temporal", "workspace-write", ""},
		{"forks read", "forks/platform/temporal", "read-only", ""},
		{"forks write", "forks/platform/temporal", "workspace-write", "forks_write_forbidden"},
		{"danger rejected", "workspace/platform/temporal", "danger-full-access", "danger_forbidden"},
		{"traversal rejected", "workspace/../platform/temporal", "read-only", "bad_target"},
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
			if got := gatewayErrFromError(err).Code; got != tc.wantErr {
				t.Fatalf("got %s, want %s", got, tc.wantErr)
			}
		})
	}
}

func TestStartRunWritesRunStoreAndReplays(t *testing.T) {
	root, runsRoot := makeGatewayLab(t)
	cfg := config{LabRoot: root, RunsRoot: runsRoot}
	req := runRequest{
		SchemaVersion: 1,
		RunID:         "20260428T120000Z-temporal",
		RunKind:       "oss_contrib",
		Target:        "workspace/platform/temporal",
		Policy:        "temporal",
		Sandbox:       "read-only",
		Idea:          "investigate a bounded Temporal issue",
	}
	first, err := startRun(cfg, req)
	if err != nil {
		t.Fatal(err)
	}
	if !first.OK || first.Status != "created" || first.Temporal.Connected {
		t.Fatalf("unexpected first status: %+v", first)
	}
	if len(first.Artifacts) != 1 || first.Artifacts[0].Path != first.Artifact.Path {
		t.Fatalf("unexpected artifact index: %+v", first.Artifacts)
	}
	for _, path := range []string{first.Paths.Input, first.Paths.Temporal, first.Paths.State, first.Artifact.Path} {
		if _, err := os.Stat(path); err != nil {
			t.Fatalf("missing %s: %v", path, err)
		}
	}
	second, err := startRun(cfg, req)
	if err != nil {
		t.Fatal(err)
	}
	if !second.Replay {
		t.Fatalf("expected replay on duplicate start: %+v", second)
	}
}

func TestArtifactListMergesPrimaryAndWorkflowArtifacts(t *testing.T) {
	status := runStatus{
		Artifact: &artifactRef{Path: "/tmp/gateway-start.md", SHA256: "a"},
		Artifacts: []artifactRef{
			{Path: "/tmp/gateway-start.md", SHA256: "a"},
			{Path: "/tmp/temporal-plan.md", SHA256: "b"},
		},
	}
	artifacts := artifactList(status)
	if len(artifacts) != 2 {
		t.Fatalf("artifact count = %d, want 2: %+v", len(artifacts), artifacts)
	}
	if artifacts[0].Path != "/tmp/gateway-start.md" || artifacts[1].Path != "/tmp/temporal-plan.md" {
		t.Fatalf("unexpected artifact order: %+v", artifacts)
	}
}

func TestCLIInputFileMustStayUnderRunsRoot(t *testing.T) {
	root, runsRoot := makeGatewayLab(t)
	outside := filepath.Join(root, "outside.json")
	if err := os.WriteFile(outside, []byte(`{}`), 0o644); err != nil {
		t.Fatal(err)
	}
	_, err := loadRunRequestFile(config{InputFile: outside, RunsRoot: runsRoot})
	if err == nil {
		t.Fatal("expected input path validation error")
	}
	if got := gatewayErrFromError(err).Code; got != "input_file_outside_runs_root" {
		t.Fatalf("got %s", got)
	}
}

func TestSignalApprovalWritesDecision(t *testing.T) {
	root, runsRoot := makeGatewayLab(t)
	cfg := config{LabRoot: root, RunsRoot: runsRoot}
	req := runRequest{
		RunID:   "20260428T120000Z-approval",
		Target:  "workspace/platform/temporal",
		Sandbox: "read-only",
	}
	if _, err := startRun(cfg, req); err != nil {
		t.Fatal(err)
	}
	status, err := signalApproval(cfg, req.RunID, approvalDecision{
		StateID:  "plan_approval_wait",
		Decision: "edit",
		Note:     "tighten scope",
		ReturnTo: "plan",
	})
	if err != nil {
		t.Fatal(err)
	}
	if status.Status != "approval_received" || status.CurrentPhase != "plan_approval_wait" {
		t.Fatalf("unexpected status: %+v", status)
	}
	matches, err := filepath.Glob(filepath.Join(runsRoot, req.RunID, "approvals", "*plan_approval_wait.json"))
	if err != nil {
		t.Fatal(err)
	}
	if len(matches) != 1 {
		t.Fatalf("approval file count = %d, want 1", len(matches))
	}
	data, err := os.ReadFile(matches[0])
	if err != nil {
		t.Fatal(err)
	}
	var stored approvalDecision
	if err := json.Unmarshal(data, &stored); err != nil {
		t.Fatal(err)
	}
	if stored.Decision != "return-to-step" {
		t.Fatalf("stored decision = %s", stored.Decision)
	}
}

func TestHTTPStartStatusApprovalArtifacts(t *testing.T) {
	root, runsRoot := makeGatewayLab(t)
	handler := newHandler(config{LabRoot: root, RunsRoot: runsRoot})
	body := []byte(`{
		"schema_version": 1,
		"run_id": "20260428T120000Z-http",
		"target": "workspace/platform/temporal",
		"sandbox": "read-only",
		"idea": "http smoke"
	}`)
	startReq := httptest.NewRequest(http.MethodPost, "/runs", bytes.NewReader(body))
	startRec := httptest.NewRecorder()
	handler.ServeHTTP(startRec, startReq)
	if startRec.Code != http.StatusOK {
		t.Fatalf("start code = %d body=%s", startRec.Code, startRec.Body.String())
	}
	var started runStatus
	if err := json.Unmarshal(startRec.Body.Bytes(), &started); err != nil {
		t.Fatal(err)
	}
	if !started.OK || started.RunID != "20260428T120000Z-http" {
		t.Fatalf("bad start response: %+v", started)
	}

	statusReq := httptest.NewRequest(http.MethodGet, "/runs/20260428T120000Z-http", nil)
	statusRec := httptest.NewRecorder()
	handler.ServeHTTP(statusRec, statusReq)
	if statusRec.Code != http.StatusOK {
		t.Fatalf("status code = %d", statusRec.Code)
	}

	approvalReq := httptest.NewRequest(http.MethodPost, "/runs/20260428T120000Z-http/signals/approval", bytes.NewReader([]byte(`{
		"schema_version": 1,
		"state_id": "plan_approval_wait",
		"decision": "approve"
	}`)))
	approvalRec := httptest.NewRecorder()
	handler.ServeHTTP(approvalRec, approvalReq)
	if approvalRec.Code != http.StatusOK {
		t.Fatalf("approval code = %d body=%s", approvalRec.Code, approvalRec.Body.String())
	}

	artifactsReq := httptest.NewRequest(http.MethodGet, "/runs/20260428T120000Z-http/artifacts", nil)
	artifactsRec := httptest.NewRecorder()
	handler.ServeHTTP(artifactsRec, artifactsReq)
	if artifactsRec.Code != http.StatusOK {
		t.Fatalf("artifacts code = %d", artifactsRec.Code)
	}
	var artifacts struct {
		Artifacts []artifactRef `json:"artifacts"`
	}
	if err := json.Unmarshal(artifactsRec.Body.Bytes(), &artifacts); err != nil {
		t.Fatal(err)
	}
	if len(artifacts.Artifacts) != 1 {
		t.Fatalf("artifact count = %d", len(artifacts.Artifacts))
	}
}

func TestCLIStartUsesInputFile(t *testing.T) {
	root, runsRoot := makeGatewayLab(t)
	input := writeGatewayInput(t, runsRoot, "input.json", runRequest{
		RunID:   "20260428T120000Z-cli",
		Target:  "workspace/platform/temporal",
		Sandbox: "read-only",
		Idea:    "cli smoke",
	})
	result, code := runCLI(config{
		Mode:      "start",
		InputFile: input,
		LabRoot:   root,
		RunsRoot:  runsRoot,
	})
	if code != 0 || !result.OK {
		t.Fatalf("cli start failed: code=%d result=%+v", code, result)
	}
}
