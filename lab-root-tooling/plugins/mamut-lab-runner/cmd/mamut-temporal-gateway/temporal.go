package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"time"

	"go.temporal.io/sdk/client"
	"go.temporal.io/sdk/temporal"
	"go.temporal.io/sdk/worker"
	"go.temporal.io/sdk/workflow"
)

const (
	ossContributionWorkflowName = "OSSContributionWorkflow"
	approvalSignalName          = "ApprovalDecisionSignal"
	cancelSignalName            = "CancelRequestedSignal"
	currentStatusQueryName      = "CurrentStatus"
	currentApprovalQueryName    = "CurrentApprovalRequest"
	artifactIndexQueryName      = "ArtifactIndex"
)

var (
	preApprovalPhases  = []string{"repo_preflight", "issue_investigate", "plan"}
	postApprovalPhases = []string{"validate", "final_report"}
)

type temporalWorkflowInput struct {
	Request            runRequest `json:"request"`
	RunDir             string     `json:"run_dir"`
	RunsRoot           string     `json:"runs_root"`
	LabRoot            string     `json:"lab_root"`
	OSSContribPhaseBin string     `json:"oss_contrib_phase_bin"`
}

type ossPhaseActivityInput struct {
	Workflow temporalWorkflowInput `json:"workflow"`
	Phase    string                `json:"phase"`
}

type temporalActivityResult struct {
	Phase     string        `json:"phase"`
	Status    string        `json:"status"`
	Artifact  *artifactRef  `json:"artifact,omitempty"`
	Artifacts []artifactRef `json:"artifacts,omitempty"`
	Message   string        `json:"message,omitempty"`
}

type temporalWorkflowStatus struct {
	Status          string           `json:"status"`
	CurrentPhase    string           `json:"current_phase"`
	ApprovalRequest *approvalRequest `json:"approval_request,omitempty"`
	Artifacts       []artifactRef    `json:"artifacts,omitempty"`
}

type temporalOpError struct {
	code    string
	message string
}

func (e temporalOpError) Error() string { return e.message }

type ossPhaseOutput struct {
	SchemaVersion int            `json:"schema_version"`
	OK            bool           `json:"ok"`
	RunID         string         `json:"run_id"`
	Phase         string         `json:"phase"`
	Artifact      *artifactRef   `json:"artifact"`
	Log           *phasePathRef  `json:"log"`
	StateFragment *phasePathRef  `json:"state_fragment"`
	NextPhaseHint string         `json:"next_phase_hint"`
	Error         *ossPhaseError `json:"error"`
}

type phasePathRef struct {
	Path string `json:"path"`
}

type ossPhaseError struct {
	Code    string         `json:"code"`
	Message string         `json:"message"`
	Details map[string]any `json:"details,omitempty"`
}

func runWorker(cfg config) error {
	c, err := newTemporalClient(cfg)
	if err != nil {
		return err
	}
	defer c.Close()

	w := worker.New(c, cfg.TaskQueue, worker.Options{})
	w.RegisterWorkflowWithOptions(OSSContributionWorkflow, workflow.RegisterOptions{Name: ossContributionWorkflowName})
	w.RegisterActivity(RunOSSPhaseActivity)
	return w.Run(worker.InterruptCh())
}

func startTemporalWorkflow(cfg config, paths runPaths, req runRequest) (temporalRef, error) {
	c, err := newTemporalClient(cfg)
	if err != nil {
		return temporalRef{}, err
	}
	defer c.Close()

	workflowID := "mamut-oss-contrib-" + req.RunID
	run, err := c.ExecuteWorkflow(
		context.Background(),
		client.StartWorkflowOptions{
			ID:        workflowID,
			TaskQueue: cfg.TaskQueue,
		},
		ossContributionWorkflowName,
		temporalWorkflowInput{
			Request:            req,
			RunDir:             paths.runDir,
			RunsRoot:           cfg.RunsRoot,
			LabRoot:            cfg.LabRoot,
			OSSContribPhaseBin: cfg.OSSPhaseBin,
		},
	)
	if err != nil {
		return temporalRef{}, temporalError("temporal_start_failed", err)
	}
	return temporalRef{
		Connected:  true,
		Namespace:  cfg.Namespace,
		WorkflowID: workflowID,
		RunID:      run.GetRunID(),
	}, nil
}

func queryTemporalWorkflowStatus(cfg config, status runStatus) (temporalWorkflowStatus, error) {
	c, err := newTemporalClient(cfg)
	if err != nil {
		return temporalWorkflowStatus{}, err
	}
	defer c.Close()

	response, err := c.QueryWorkflow(context.Background(), status.Temporal.WorkflowID, status.Temporal.RunID, currentStatusQueryName)
	if err != nil {
		return temporalWorkflowStatus{}, temporalError("temporal_query_failed", err)
	}
	var result temporalWorkflowStatus
	if err := response.Get(&result); err != nil {
		return temporalWorkflowStatus{}, validationError{code: "bad_temporal_query_payload", message: err.Error()}
	}
	return result, nil
}

func signalTemporalApproval(cfg config, status runStatus, decision approvalDecision) error {
	c, err := newTemporalClient(cfg)
	if err != nil {
		return err
	}
	defer c.Close()
	if err := c.SignalWorkflow(context.Background(), status.Temporal.WorkflowID, status.Temporal.RunID, approvalSignalName, decision); err != nil {
		return temporalError("temporal_signal_failed", err)
	}
	return nil
}

func cancelTemporalWorkflow(cfg config, status runStatus) error {
	c, err := newTemporalClient(cfg)
	if err != nil {
		return err
	}
	defer c.Close()
	if err := c.SignalWorkflow(context.Background(), status.Temporal.WorkflowID, status.Temporal.RunID, cancelSignalName, true); err != nil {
		return temporalError("temporal_cancel_signal_failed", err)
	}
	return nil
}

func newTemporalClient(cfg config) (client.Client, error) {
	c, err := client.Dial(client.Options{
		HostPort:  cfg.TemporalAddr,
		Namespace: cfg.Namespace,
	})
	if err != nil {
		return nil, temporalError("temporal_connect_failed", err)
	}
	return c, nil
}

func OSSContributionWorkflow(ctx workflow.Context, input temporalWorkflowInput) (temporalWorkflowStatus, error) {
	state := temporalWorkflowStatus{
		Status:       "running",
		CurrentPhase: "repo_preflight",
	}
	if err := workflow.SetQueryHandler(ctx, currentStatusQueryName, func() (temporalWorkflowStatus, error) {
		return state, nil
	}); err != nil {
		return state, err
	}
	if err := workflow.SetQueryHandler(ctx, currentApprovalQueryName, func() (*approvalRequest, error) {
		return state.ApprovalRequest, nil
	}); err != nil {
		return state, err
	}
	if err := workflow.SetQueryHandler(ctx, artifactIndexQueryName, func() ([]artifactRef, error) {
		return state.Artifacts, nil
	}); err != nil {
		return state, err
	}

	activityCtx := workflow.WithActivityOptions(ctx, workflow.ActivityOptions{
		StartToCloseTimeout: 2 * time.Minute,
		RetryPolicy: &temporal.RetryPolicy{
			InitialInterval:    time.Second,
			BackoffCoefficient: 2,
			MaximumInterval:    10 * time.Second,
			MaximumAttempts:    3,
		},
	})

	for _, phase := range preApprovalPhases {
		state.Status = "running"
		state.CurrentPhase = phase
		state.ApprovalRequest = nil
		result, err := executeOSSPhase(activityCtx, input, phase)
		if err != nil {
			state.Status = "failed"
			state.CurrentPhase = phase + "_failed"
			return state, err
		}
		state.Artifacts = appendActivityArtifacts(state.Artifacts, result)
	}

	state.Status = "waiting_approval"
	state.CurrentPhase = "plan_approval_wait"
	state.ApprovalRequest = &approvalRequest{
		StateID:  "plan_approval_wait",
		Options:  []string{"approve", "return-to-step", "reject"},
		ReturnTo: "plan",
		Prompt:   "Approve the Temporal-backed OSS contribution plan.",
	}

	selector := workflow.NewSelector(ctx)
	var decision approvalDecision
	var cancelled bool
	selector.AddReceive(workflow.GetSignalChannel(ctx, approvalSignalName), func(ch workflow.ReceiveChannel, more bool) {
		ch.Receive(ctx, &decision)
		decision = normalizeWorkflowDecision(decision)
	})
	selector.AddReceive(workflow.GetSignalChannel(ctx, cancelSignalName), func(ch workflow.ReceiveChannel, more bool) {
		ch.Receive(ctx, &cancelled)
		cancelled = true
	})
	selector.Select(ctx)

	if cancelled {
		state.Status = "cancel_requested"
		state.CurrentPhase = "cancel_requested"
		state.ApprovalRequest = nil
		return state, nil
	}
	switch decision.Decision {
	case "reject":
		state.Status = "rejected"
		state.CurrentPhase = decision.StateID
		state.ApprovalRequest = nil
		return state, nil
	case "return-to-step":
		state.Status = "returned_to_step"
		state.CurrentPhase = decision.StateID
		state.ApprovalRequest = nil
		return state, nil
	case "approve":
	default:
		state.Status = "failed"
		state.CurrentPhase = "bad_approval_decision"
		state.ApprovalRequest = nil
		return state, fmt.Errorf("unsupported approval decision %q", decision.Decision)
	}

	for _, phase := range postApprovalPhases {
		state.Status = "running"
		state.CurrentPhase = phase
		state.ApprovalRequest = nil
		result, err := executeOSSPhase(activityCtx, input, phase)
		if err != nil {
			state.Status = "failed"
			state.CurrentPhase = phase + "_failed"
			return state, err
		}
		state.Artifacts = appendActivityArtifacts(state.Artifacts, result)
	}
	state.Status = "completed"
	state.CurrentPhase = "done"
	state.ApprovalRequest = nil
	return state, nil
}

func executeOSSPhase(activityCtx workflow.Context, input temporalWorkflowInput, phase string) (temporalActivityResult, error) {
	var result temporalActivityResult
	err := workflow.ExecuteActivity(activityCtx, RunOSSPhaseActivity, ossPhaseActivityInput{
		Workflow: input,
		Phase:    phase,
	}).Get(activityCtx, &result)
	return result, err
}

func RunOSSPhaseActivity(ctx context.Context, input ossPhaseActivityInput) (temporalActivityResult, error) {
	phase := strings.TrimSpace(input.Phase)
	if phase == "" {
		return temporalActivityResult{}, nonRetryablePhaseError("oss_phase_missing_phase", "phase is required", nil)
	}
	workflowInput := input.Workflow
	if workflowInput.RunDir == "" || workflowInput.RunsRoot == "" || workflowInput.LabRoot == "" {
		return temporalActivityResult{}, nonRetryablePhaseError("oss_phase_bad_input", "run_dir, runs_root, and lab_root are required", nil)
	}
	bin := resolveOSSContribPhaseBin(workflowInput)
	args := []string{
		"--run-id", workflowInput.Request.RunID,
		"--phase", phase,
		"--repo-policy", workflowInput.Request.Policy,
		"--input-file", filepath.Join(workflowInput.RunDir, "input.json"),
		"--lab-root", workflowInput.LabRoot,
		"--runs-root", workflowInput.RunsRoot,
		"--dry-run",
	}

	cmd := exec.CommandContext(ctx, bin, args...)
	cmd.Dir = workflowInput.LabRoot
	var stdout bytes.Buffer
	var stderr bytes.Buffer
	cmd.Stdout = &stdout
	cmd.Stderr = &stderr
	runErr := cmd.Run()
	if ctx.Err() != nil {
		return temporalActivityResult{}, ctx.Err()
	}

	var phaseOut ossPhaseOutput
	if err := json.Unmarshal(stdout.Bytes(), &phaseOut); err != nil {
		message := fmt.Sprintf("oss-contrib-phase %s produced invalid JSON: %v; stderr=%s", phase, err, trimForActivity(stderr.String()))
		if runErr != nil {
			message = fmt.Sprintf("%s; exec_error=%v", message, runErr)
		}
		return temporalActivityResult{}, nonRetryablePhaseError("oss_phase_bad_output", message, err)
	}
	if runErr != nil && phaseOut.OK {
		message := fmt.Sprintf("oss-contrib-phase %s exited with error despite ok=true: %v", phase, runErr)
		return temporalActivityResult{}, nonRetryablePhaseError("oss_phase_exec_failed", message, runErr)
	}
	if !phaseOut.OK {
		code := "oss_phase_failed"
		message := fmt.Sprintf("oss-contrib-phase %s failed", phase)
		if phaseOut.Error != nil {
			if phaseOut.Error.Code != "" {
				code = "oss_phase_" + phaseOut.Error.Code
			}
			if phaseOut.Error.Message != "" {
				message = phaseOut.Error.Message
			}
		} else if runErr != nil {
			message = runErr.Error()
		}
		return temporalActivityResult{}, nonRetryablePhaseError(code, message, runErr)
	}

	refs, err := collectPhaseRefs(workflowInput.RunDir, phaseOut)
	if err != nil {
		return temporalActivityResult{}, err
	}
	if len(refs) == 0 {
		return temporalActivityResult{}, nonRetryablePhaseError("oss_phase_missing_artifact", "oss-contrib-phase returned no artifact/log/state refs", nil)
	}
	return temporalActivityResult{
		Phase:     firstNonEmptyString(phaseOut.Phase, phase),
		Status:    "completed",
		Artifact:  phaseOut.Artifact,
		Artifacts: refs,
		Message:   "oss-contrib-phase completed",
	}, nil
}

func collectPhaseRefs(runDir string, phaseOut ossPhaseOutput) ([]artifactRef, error) {
	var refs []artifactRef
	if phaseOut.Artifact != nil {
		ref, err := artifactRefFromPath(runDir, phaseOut.Artifact.Path)
		if err != nil {
			return nil, err
		}
		refs = append(refs, ref)
	}
	for _, pathRef := range []*phasePathRef{phaseOut.Log, phaseOut.StateFragment} {
		if pathRef == nil || strings.TrimSpace(pathRef.Path) == "" {
			continue
		}
		ref, err := artifactRefFromPath(runDir, pathRef.Path)
		if err != nil {
			return nil, err
		}
		refs = append(refs, ref)
	}
	return dedupeArtifactRefs(nil, refs), nil
}

func artifactRefFromPath(runDir, path string) (artifactRef, error) {
	path = filepath.Clean(path)
	if !isUnder(path, runDir) {
		return artifactRef{}, nonRetryablePhaseError("oss_phase_ref_outside_run", "phase ref must stay under run directory", nil)
	}
	data, err := os.ReadFile(path)
	if err != nil {
		return artifactRef{}, nonRetryablePhaseError("oss_phase_ref_unreadable", err.Error(), err)
	}
	sum := sha256.Sum256(data)
	return artifactRef{Path: path, SHA256: hex.EncodeToString(sum[:])}, nil
}

func appendActivityArtifacts(existing []artifactRef, result temporalActivityResult) []artifactRef {
	return dedupeArtifactRefs(existing, result.Artifacts)
}

func dedupeArtifactRefs(existing []artifactRef, extra []artifactRef) []artifactRef {
	seen := map[string]bool{}
	out := make([]artifactRef, 0, len(existing)+len(extra))
	for _, ref := range existing {
		if ref.Path == "" || seen[ref.Path] {
			continue
		}
		out = append(out, ref)
		seen[ref.Path] = true
	}
	for _, ref := range extra {
		if ref.Path == "" || seen[ref.Path] {
			continue
		}
		out = append(out, ref)
		seen[ref.Path] = true
	}
	return out
}

func resolveOSSContribPhaseBin(input temporalWorkflowInput) string {
	if strings.TrimSpace(input.OSSContribPhaseBin) != "" {
		return input.OSSContribPhaseBin
	}
	if strings.TrimSpace(input.LabRoot) != "" {
		return filepath.Join(input.LabRoot, "plugins", "mamut-lab-runner", "bin", "oss-contrib-phase")
	}
	return "oss-contrib-phase"
}

func normalizeWorkflowDecision(decision approvalDecision) approvalDecision {
	decision.Decision = canonicalDecision(decision.Decision)
	if decision.SchemaVersion == 0 {
		decision.SchemaVersion = schemaVersion
	}
	if decision.StateID == "" {
		decision.StateID = "plan_approval_wait"
	}
	return decision
}

func nonRetryablePhaseError(code, message string, cause error) error {
	return temporal.NewNonRetryableApplicationError(message, code, cause)
}

func temporalError(code string, err error) temporalOpError {
	return temporalOpError{code: code, message: err.Error()}
}

func trimForActivity(value string) string {
	value = strings.TrimSpace(value)
	if len(value) <= 800 {
		return value
	}
	return value[:800] + "...(truncated)"
}

func firstNonEmptyString(values ...string) string {
	for _, value := range values {
		if strings.TrimSpace(value) != "" {
			return value
		}
	}
	return ""
}
