package main

import (
	"context"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"

	"go.temporal.io/sdk/testsuite"
)

func TestOSSContributionWorkflowApprovalCompletes(t *testing.T) {
	var suite testsuite.WorkflowTestSuite
	env := suite.NewTestWorkflowEnvironment()
	env.RegisterWorkflow(OSSContributionWorkflow)
	env.RegisterActivity(RunOSSPhaseActivity)

	root := t.TempDir()
	runsRoot := filepath.Join(root, "runs")
	runDir := filepath.Join(runsRoot, "20260428T130000Z-workflow")
	phaseBin := fakeOSSPhaseBin(t)
	env.RegisterDelayedCallback(func() {
		env.SignalWorkflow(approvalSignalName, approvalDecision{
			SchemaVersion: 1,
			StateID:       "plan_approval_wait",
			Decision:      "approve",
			Note:          "continue",
		})
	}, time.Millisecond)

	env.ExecuteWorkflow(OSSContributionWorkflow, temporalWorkflowInput{
		Request: runRequest{
			RunID:   "20260428T130000Z-workflow",
			Policy:  "temporal",
			Target:  "workspace/platform/temporal",
			Sandbox: "read-only",
		},
		RunDir:             runDir,
		RunsRoot:           runsRoot,
		LabRoot:            root,
		OSSContribPhaseBin: phaseBin,
	})
	if !env.IsWorkflowCompleted() {
		t.Fatal("workflow did not complete")
	}
	if err := env.GetWorkflowError(); err != nil {
		t.Fatal(err)
	}
	var result temporalWorkflowStatus
	if err := env.GetWorkflowResult(&result); err != nil {
		t.Fatal(err)
	}
	if result.Status != "completed" || result.CurrentPhase != "done" {
		t.Fatalf("unexpected result: %+v", result)
	}
	if len(result.Artifacts) != 15 {
		t.Fatalf("artifact count = %d, want 15", len(result.Artifacts))
	}
	for _, artifact := range result.Artifacts {
		if _, err := os.Stat(artifact.Path); err != nil {
			t.Fatalf("missing artifact %s: %v", artifact.Path, err)
		}
	}
}

func TestOSSContributionWorkflowRejectStops(t *testing.T) {
	var suite testsuite.WorkflowTestSuite
	env := suite.NewTestWorkflowEnvironment()
	env.RegisterWorkflow(OSSContributionWorkflow)
	env.RegisterActivity(RunOSSPhaseActivity)

	root := t.TempDir()
	runsRoot := filepath.Join(root, "runs")
	runDir := filepath.Join(runsRoot, "20260428T130000Z-reject")
	phaseBin := fakeOSSPhaseBin(t)
	env.RegisterDelayedCallback(func() {
		env.SignalWorkflow(approvalSignalName, approvalDecision{
			SchemaVersion: 1,
			StateID:       "plan_approval_wait",
			Decision:      "reject",
		})
	}, time.Millisecond)

	env.ExecuteWorkflow(OSSContributionWorkflow, temporalWorkflowInput{
		Request: runRequest{
			RunID:   "20260428T130000Z-reject",
			Policy:  "temporal",
			Target:  "workspace/platform/temporal",
			Sandbox: "read-only",
		},
		RunDir:             runDir,
		RunsRoot:           runsRoot,
		LabRoot:            root,
		OSSContribPhaseBin: phaseBin,
	})
	if err := env.GetWorkflowError(); err != nil {
		t.Fatal(err)
	}
	var result temporalWorkflowStatus
	if err := env.GetWorkflowResult(&result); err != nil {
		t.Fatal(err)
	}
	if result.Status != "rejected" || result.CurrentPhase != "plan_approval_wait" {
		t.Fatalf("unexpected result: %+v", result)
	}
	if len(result.Artifacts) != 9 {
		t.Fatalf("artifact count = %d, want 9", len(result.Artifacts))
	}
}

func TestOSSContributionWorkflowCancelStopsBeforeValidate(t *testing.T) {
	var suite testsuite.WorkflowTestSuite
	env := suite.NewTestWorkflowEnvironment()
	env.RegisterWorkflow(OSSContributionWorkflow)
	env.RegisterActivity(RunOSSPhaseActivity)

	root := t.TempDir()
	runsRoot := filepath.Join(root, "runs")
	runDir := filepath.Join(runsRoot, "20260428T130000Z-cancel")
	phaseBin := fakeOSSPhaseBin(t)
	env.RegisterDelayedCallback(func() {
		env.SignalWorkflow(cancelSignalName, true)
	}, time.Millisecond)

	env.ExecuteWorkflow(OSSContributionWorkflow, temporalWorkflowInput{
		Request: runRequest{
			RunID:   "20260428T130000Z-cancel",
			Policy:  "temporal",
			Target:  "workspace/platform/temporal",
			Sandbox: "read-only",
		},
		RunDir:             runDir,
		RunsRoot:           runsRoot,
		LabRoot:            root,
		OSSContribPhaseBin: phaseBin,
	})
	if err := env.GetWorkflowError(); err != nil {
		t.Fatal(err)
	}
	var result temporalWorkflowStatus
	if err := env.GetWorkflowResult(&result); err != nil {
		t.Fatal(err)
	}
	if result.Status != "cancel_requested" || result.CurrentPhase != "cancel_requested" {
		t.Fatalf("unexpected result: %+v", result)
	}
	for _, artifact := range result.Artifacts {
		if strings.Contains(artifact.Path, "validate") {
			t.Fatalf("validate artifact should not be written after cancel: %+v", result.Artifacts)
		}
	}
}

func TestRunOSSPhaseActivityCollectsPhaseRefs(t *testing.T) {
	root := t.TempDir()
	runsRoot := filepath.Join(root, "runs")
	runID := "20260428T130000Z-activity"
	runDir := filepath.Join(runsRoot, runID)
	result, err := RunOSSPhaseActivity(context.Background(), ossPhaseActivityInput{
		Phase: "plan",
		Workflow: temporalWorkflowInput{
			Request: runRequest{
				RunID:  runID,
				Policy: "temporal",
			},
			RunDir:             runDir,
			RunsRoot:           runsRoot,
			LabRoot:            root,
			OSSContribPhaseBin: fakeOSSPhaseBin(t),
		},
	})
	if err != nil {
		t.Fatal(err)
	}
	if result.Phase != "plan" || result.Status != "completed" {
		t.Fatalf("unexpected activity result: %+v", result)
	}
	if len(result.Artifacts) != 3 {
		t.Fatalf("artifact count = %d, want 3", len(result.Artifacts))
	}
}

func fakeOSSPhaseBin(t *testing.T) string {
	t.Helper()
	path := filepath.Join(t.TempDir(), "oss-contrib-phase")
	script := `#!/bin/sh
phase=""
run_id=""
runs_root=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --phase) phase="$2"; shift 2 ;;
    --run-id) run_id="$2"; shift 2 ;;
    --runs-root) runs_root="$2"; shift 2 ;;
    *) shift ;;
  esac
done
run_dir="$runs_root/$run_id"
mkdir -p "$run_dir/artifacts" "$run_dir/logs" "$run_dir/state" "$run_dir/reports"
if [ "$phase" = "final_report" ]; then
  artifact="$run_dir/reports/final_report.md"
else
  artifact="$run_dir/artifacts/$phase.md"
fi
log="$run_dir/logs/$phase.log"
state="$run_dir/state/$phase.json"
printf 'phase %s\n' "$phase" > "$artifact"
printf 'log %s\n' "$phase" > "$log"
printf '{"phase":"%s"}\n' "$phase" > "$state"
printf '{"schema_version":1,"ok":true,"run_id":"%s","phase":"%s","artifact":{"path":"%s","sha256":"fake"},"log":{"path":"%s"},"state_fragment":{"path":"%s"},"error":null}\n' "$run_id" "$phase" "$artifact" "$log" "$state"
`
	if err := os.WriteFile(path, []byte(script), 0o755); err != nil {
		t.Fatal(err)
	}
	return path
}
