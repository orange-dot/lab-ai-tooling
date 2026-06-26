package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"strings"
	"time"
)

const schemaVersion = 1

var runIDPattern = regexp.MustCompile(`^[A-Za-z0-9-]{16,80}$`)

type config struct {
	Action           string
	RunID            string
	TaskID           string
	InputFile        string
	LabRoot          string
	RunsRoot         string
	CoopBin          string
	Decision         string
	Note             string
	ReturnTo         string
	MaxWallclockSecs int
	ShowVersion      bool
}

type runInput struct {
	Idea         string   `json:"idea"`
	Target       string   `json:"target"`
	Sandbox      string   `json:"sandbox"`
	Flow         string   `json:"flow"`
	Profile      string   `json:"profile"`
	Policy       string   `json:"policy"`
	Capabilities []string `json:"capabilities"`
	Approval     approval `json:"approval"`
}

type approval struct {
	Decision string `json:"decision"`
	Note     string `json:"note"`
	ReturnTo string `json:"return_to"`
}

type artifactRef struct {
	Path   string `json:"path"`
	SHA256 string `json:"sha256"`
}

type pathRef struct {
	Path string `json:"path"`
}

type stepError struct {
	Code    string         `json:"code"`
	Message string         `json:"message"`
	Details map[string]any `json:"details,omitempty"`
}

type coopStepResult struct {
	SchemaVersion      int              `json:"schema_version"`
	Action             string           `json:"action"`
	Task               coopTask         `json:"task"`
	CurrentState       string           `json:"current_state"`
	CurrentRole        string           `json:"current_role"`
	FlowID             string           `json:"flow_id"`
	ProfileID          string           `json:"profile_id"`
	PolicyID           string           `json:"policy_id"`
	PendingApproval    *approvalRequest `json:"pending_approval"`
	HandoffCount       int              `json:"handoff_count"`
	StepperSnapshot    string           `json:"stepper_snapshot"`
	WorkflowState      string           `json:"workflow_state"`
	GeneratedArtifacts string           `json:"generated_artifacts"`
	Error              string           `json:"error"`
}

type coopTask struct {
	ID           string   `json:"id"`
	Description  string   `json:"description"`
	Status       string   `json:"status"`
	Sandbox      string   `json:"sandbox"`
	Capabilities []string `json:"capabilities"`
	Flow         string   `json:"flow"`
	Profile      string   `json:"profile"`
	Policy       string   `json:"policy"`
}

type approvalRequest struct {
	StateID  string   `json:"state_id"`
	Options  []string `json:"options,omitempty"`
	ReturnTo string   `json:"return_to,omitempty"`
	Prompt   string   `json:"prompt,omitempty"`
}

type n8nResult struct {
	SchemaVersion   int              `json:"schema_version"`
	OK              bool             `json:"ok"`
	Replay          bool             `json:"replay"`
	RunID           string           `json:"run_id"`
	Phase           string           `json:"phase"`
	StartedAt       string           `json:"started_at"`
	EndedAt         string           `json:"ended_at"`
	DurationMS      int64            `json:"duration_ms"`
	Executable      string           `json:"executable"`
	ArgvRedacted    []string         `json:"argv_redacted"`
	ExitCode        int              `json:"exit_code"`
	Model           string           `json:"model"`
	TokensIn        int              `json:"tokens_in"`
	TokensOut       int              `json:"tokens_out"`
	CostUSDEstimate float64          `json:"cost_usd_estimate"`
	Artifact        *artifactRef     `json:"artifact"`
	Log             *pathRef         `json:"log"`
	StateFragment   *pathRef         `json:"state_fragment"`
	NextPhaseHint   string           `json:"next_phase_hint"`
	Error           *stepError       `json:"error"`
	StepKind        string           `json:"step_kind"`
	ApprovalRequest *approvalRequest `json:"approval_request,omitempty"`
	Cooperations    *coopStepResult  `json:"cooperations,omitempty"`
}

type validationError struct {
	code    string
	message string
	details map[string]any
}

func (e validationError) Error() string { return e.message }

func main() {
	cfg := parseFlags(os.Args[1:])
	if cfg.ShowVersion {
		fmt.Println("mamut-coop-step 0.1.0")
		return
	}
	result, code := run(cfg)
	emitJSON(result)
	os.Exit(code)
}

func parseFlags(args []string) config {
	cfg := config{
		Action:           "start",
		LabRoot:          "${LAB_ROOT}",
		RunsRoot:         "${LAB_ROOT}/runs/mamut-lab-n8n",
		MaxWallclockSecs: 1200,
	}
	fs := flag.NewFlagSet("mamut-coop-step", flag.ContinueOnError)
	fs.SetOutput(io.Discard)
	fs.StringVar(&cfg.Action, "action", cfg.Action, "init, start, resume, or status")
	fs.StringVar(&cfg.RunID, "run-id", "", "n8n run id")
	fs.StringVar(&cfg.TaskID, "task-id", "", "cooperations task id")
	fs.StringVar(&cfg.InputFile, "input-file", "", "run input JSON")
	fs.StringVar(&cfg.LabRoot, "lab-root", cfg.LabRoot, "lab root")
	fs.StringVar(&cfg.RunsRoot, "runs-root", cfg.RunsRoot, "runs root")
	fs.StringVar(&cfg.CoopBin, "coop-bin", "", "coop binary path")
	fs.StringVar(&cfg.Decision, "decision", "", "approval decision")
	fs.StringVar(&cfg.Note, "note", "", "approval note")
	fs.StringVar(&cfg.ReturnTo, "return-to", "", "approval return target")
	fs.IntVar(&cfg.MaxWallclockSecs, "max-wallclock-secs", cfg.MaxWallclockSecs, "max wallclock seconds")
	fs.BoolVar(&cfg.ShowVersion, "version", false, "print version")
	if err := fs.Parse(args); err != nil {
		cfg.Action = "__bad_flags__"
	}
	return cfg
}

func run(cfg config) (n8nResult, int) {
	start := time.Now().UTC()
	result := n8nResult{
		SchemaVersion: schemaVersion,
		OK:            false,
		RunID:         cfg.RunID,
		Phase:         cfg.Action,
		StartedAt:     start.Format(time.RFC3339),
	}
	finish := func(code int) (n8nResult, int) {
		end := time.Now().UTC()
		result.EndedAt = end.Format(time.RFC3339)
		result.DurationMS = end.Sub(start).Milliseconds()
		return result, code
	}
	if cfg.Action == "init" {
		return initRun(cfg, &result, finish)
	}

	input, err := validateAndLoadInput(cfg)
	if err != nil {
		result.Error = errorFrom(err)
		return finish(exitCode(err))
	}
	paths := runPaths(cfg)
	if err := os.MkdirAll(paths.artifactDir, 0o755); err != nil {
		result.Error = &stepError{Code: "mkdir_failed", Message: err.Error()}
		return finish(6)
	}
	_ = os.MkdirAll(paths.logDir, 0o755)
	_ = os.MkdirAll(paths.stateDir, 0o755)

	targetPath, targetKind, err := validateTarget(cfg.LabRoot, input.Target, input.Sandbox)
	if err != nil {
		result.Error = errorFrom(err)
		return finish(exitCode(err))
	}
	cfg = mergeApprovalInput(cfg, input)
	if err := validateResumeDecision(cfg); err != nil {
		result.Error = errorFrom(err)
		return finish(exitCode(err))
	}
	coopBin, err := resolveCoopBin(cfg)
	if err != nil {
		result.Error = errorFrom(err)
		return finish(exitCode(err))
	}

	taskFile, err := writeTaskFile(cfg, paths, input)
	if err != nil {
		result.Error = &stepError{Code: "task_file_failed", Message: err.Error()}
		return finish(6)
	}

	argv := buildCoopArgv(cfg, input, taskFile)
	result.Executable = coopBin
	result.ArgvRedacted = redactArgv(argv)
	var lockRelease func()
	if input.Sandbox == "workspace-write" && cfg.Action != "status" {
		lockRelease, err = acquireTargetLock(cfg.RunsRoot, targetPath, cfg.RunID, cfg.Action, cfg.MaxWallclockSecs)
		if err != nil {
			result.Error = errorFrom(err)
			return finish(exitCode(err))
		}
		defer lockRelease()
	}
	output, stderr, exitCode, err := runCoop(cfg, coopBin, argv, targetPath, paths.runDir)
	result.ExitCode = exitCode
	_ = os.WriteFile(paths.logPath, []byte(stderr), 0o644)
	if err != nil {
		result.Error = &stepError{Code: "coop_step_failed", Message: err.Error(), Details: map[string]any{"stderr": trim(stderr)}}
		return finish(1)
	}

	var coopResult coopStepResult
	if err := json.Unmarshal([]byte(output), &coopResult); err != nil {
		result.Error = &stepError{Code: "bad_coop_json", Message: err.Error(), Details: map[string]any{"stdout": trim(output)}}
		return finish(4)
	}
	result.OK = true
	result.StepKind = coopResult.Action
	result.ApprovalRequest = coopResult.PendingApproval
	result.Cooperations = &coopResult
	result.NextPhaseHint = nextHint(coopResult)

	report := renderReport(cfg, input, coopResult, targetPath, targetKind)
	sum := sha256.Sum256([]byte(report))
	if err := os.WriteFile(paths.artifactPath, []byte(report), 0o644); err != nil {
		result.Error = &stepError{Code: "artifact_write_failed", Message: err.Error()}
		return finish(6)
	}
	stateData, _ := json.MarshalIndent(result, "", "  ")
	_ = os.WriteFile(paths.statePath, append(stateData, '\n'), 0o644)
	result.Artifact = &artifactRef{Path: paths.artifactPath, SHA256: hex.EncodeToString(sum[:])}
	result.Log = &pathRef{Path: paths.logPath}
	result.StateFragment = &pathRef{Path: paths.statePath}
	return finish(0)
}

func validateAndLoadInput(cfg config) (runInput, error) {
	if cfg.Action == "__bad_flags__" {
		return runInput{}, validationError{code: "bad_flags", message: "invalid command-line flags"}
	}
	if !runIDPattern.MatchString(cfg.RunID) {
		return runInput{}, validationError{code: "bad_run_id", message: "run-id must match ^[A-Za-z0-9-]{16,80}$"}
	}
	switch cfg.Action {
	case "start", "resume", "status":
	default:
		return runInput{}, validationError{code: "bad_action", message: "action must be init, start, resume, or status"}
	}
	if cfg.Action != "start" && strings.TrimSpace(cfg.TaskID) == "" {
		return runInput{}, validationError{code: "missing_task_id", message: "task-id is required for resume/status"}
	}
	path, err := validateInputFilePath(cfg)
	if err != nil {
		return runInput{}, err
	}
	data, err := os.ReadFile(path)
	if err != nil {
		return runInput{}, validationError{code: "input_file_unreadable", message: err.Error()}
	}
	var input runInput
	if err := json.Unmarshal(data, &input); err != nil {
		return runInput{}, validationError{code: "bad_input_json", message: err.Error()}
	}
	if input.Target == "" {
		input.Target = "workspace/product/n8n"
	}
	if input.Sandbox == "" {
		input.Sandbox = "read-only"
	}
	if input.Flow == "" {
		input.Flow = filepath.Join(cfg.LabRoot, "plugins", "mamut-lab-runner", "flows", "mamut_codex_pipeline.yaml")
	}
	if input.Profile == "" {
		input.Profile = filepath.Join(cfg.LabRoot, "plugins", "mamut-lab-runner", "profiles", "mamut_codex.yaml")
	}
	if input.Policy == "" {
		input.Policy = filepath.Join(cfg.LabRoot, "plugins", "mamut-lab-runner", "project-policies", "mamut_codex.yaml")
	}
	return input, nil
}

func initRun(cfg config, result *n8nResult, finish func(int) (n8nResult, int)) (n8nResult, int) {
	if !runIDPattern.MatchString(cfg.RunID) {
		result.Error = &stepError{Code: "bad_run_id", Message: "run-id must match ^[A-Za-z0-9-]{16,80}$"}
		return finish(2)
	}
	paths := runPaths(cfg)
	for _, dir := range []string{paths.artifactDir, paths.logDir, paths.stateDir, filepath.Join(paths.runDir, "cooperations"), filepath.Join(paths.runDir, "generated")} {
		if err := os.MkdirAll(dir, 0o755); err != nil {
			result.Error = &stepError{Code: "mkdir_failed", Message: err.Error()}
			return finish(6)
		}
	}
	result.OK = true
	result.StepKind = "initialized"
	result.NextPhaseHint = "start"
	stateData, _ := json.MarshalIndent(result, "", "  ")
	_ = os.WriteFile(paths.statePath, append(stateData, '\n'), 0o644)
	result.StateFragment = &pathRef{Path: paths.statePath}
	return finish(0)
}

func mergeApprovalInput(cfg config, input runInput) config {
	if strings.TrimSpace(cfg.Decision) == "" {
		cfg.Decision = strings.TrimSpace(input.Approval.Decision)
	}
	if strings.TrimSpace(cfg.Note) == "" {
		cfg.Note = strings.TrimSpace(input.Approval.Note)
	}
	if strings.TrimSpace(cfg.ReturnTo) == "" {
		cfg.ReturnTo = strings.TrimSpace(input.Approval.ReturnTo)
	}
	return cfg
}

func validateResumeDecision(cfg config) error {
	if cfg.Action != "resume" {
		return nil
	}
	switch strings.ToLower(strings.TrimSpace(cfg.Decision)) {
	case "approve", "approved", "edit", "return", "return-to-step", "changes_requested", "request_changes", "reject", "rejected":
		return nil
	default:
		return validationError{code: "bad_decision", message: "resume decision must be approve, edit, return-to-step, or reject"}
	}
}

func validateInputFilePath(cfg config) (string, error) {
	if cfg.InputFile == "" {
		return "", validationError{code: "missing_input_file", message: "input-file is required"}
	}
	path := cfg.InputFile
	if !filepath.IsAbs(path) {
		path = filepath.Join(runRoot(cfg), path)
	}
	path = filepath.Clean(path)
	root := filepath.Clean(runRoot(cfg))
	if !isUnder(path, root) {
		return "", validationError{code: "input_file_outside_run_root", message: "input-file must be under the run root", details: map[string]any{"path": path, "run_root": root}}
	}
	return path, nil
}

func validateTarget(labRoot, selector, sandbox string) (string, string, error) {
	if strings.Contains(selector, "\x00") || strings.Contains(selector, "..") {
		return "", "", validationError{code: "bad_target", message: "target must not contain NUL or traversal"}
	}
	if sandbox == "danger-full-access" {
		return "", "", validationError{code: "danger_forbidden", message: "danger-full-access is hard-rejected in v1"}
	}
	if sandbox != "read-only" && sandbox != "workspace-write" {
		return "", "", validationError{code: "bad_sandbox", message: "sandbox must be read-only or workspace-write"}
	}
	candidate := selector
	if !filepath.IsAbs(candidate) {
		candidate = filepath.Join(labRoot, filepath.Clean(selector))
	}
	resolved, err := filepath.EvalSymlinks(candidate)
	if err != nil {
		return "", "", validationError{code: "target_not_found", message: err.Error()}
	}
	workspaceRoot := filepath.Join(filepath.Clean(labRoot), "workspace")
	forksRoot := filepath.Join(filepath.Clean(labRoot), "forks")
	switch {
	case isUnder(resolved, workspaceRoot):
		return resolved, "workspace", nil
	case isUnder(resolved, forksRoot):
		if sandbox == "workspace-write" {
			return "", "", validationError{code: "forks_write_forbidden", message: "workspace-write is forbidden for forks targets"}
		}
		return resolved, "forks", nil
	default:
		return "", "", validationError{code: "outside_allowed_roots", message: "target must resolve under workspace/ or forks/"}
	}
}

func resolveCoopBin(cfg config) (string, error) {
	candidates := []string{
		cfg.CoopBin,
		os.Getenv("COOP_BIN"),
		filepath.Join(cfg.LabRoot, "workspace", "platform", "cooperations", "coop"),
		"coop",
	}
	for _, candidate := range candidates {
		if strings.TrimSpace(candidate) == "" {
			continue
		}
		if filepath.IsAbs(candidate) {
			if info, err := os.Stat(candidate); err == nil && !info.IsDir() {
				return candidate, nil
			}
			continue
		}
		if path, err := exec.LookPath(candidate); err == nil {
			return path, nil
		}
	}
	return "", validationError{code: "missing_coop_binary", message: "coop binary not found; build workspace/platform/cooperations/coop or set COOP_BIN"}
}

func writeTaskFile(cfg config, paths filePaths, input runInput) (string, error) {
	description := strings.TrimSpace(input.Idea)
	if description == "" {
		description = "Mamut Cooperations n8n task"
	}
	task := map[string]any{
		"description":  description,
		"sandbox":      input.Sandbox,
		"capabilities": input.Capabilities,
		"flow":         input.Flow,
		"profile":      input.Profile,
		"policy":       input.Policy,
		"inputs": map[string]any{
			"run_id": cfg.RunID,
			"target": input.Target,
		},
	}
	data, err := json.MarshalIndent(task, "", "  ")
	if err != nil {
		return "", err
	}
	path := filepath.Join(paths.stateDir, "cooperations-task.json")
	return path, os.WriteFile(path, append(data, '\n'), 0o644)
}

func buildCoopArgv(cfg config, input runInput, taskFile string) []string {
	switch cfg.Action {
	case "start":
		return []string{"step", "start", "--task-file", taskFile}
	case "resume":
		return []string{"step", "resume", cfg.TaskID, "--decision", cfg.Decision, "--note", cfg.Note, "--return-to", cfg.ReturnTo}
	case "status":
		return []string{"step", "status", cfg.TaskID}
	default:
		return []string{"step", "status", cfg.TaskID}
	}
}

func runCoop(cfg config, coopBin string, argv []string, targetPath string, runDir string) (string, string, int, error) {
	ctx, cancel := context.WithTimeout(context.Background(), time.Duration(cfg.MaxWallclockSecs)*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, coopBin, argv...)
	cmd.Dir = targetPath
	cmd.Env = append(os.Environ(),
		"COOPERATIONS_DIR="+filepath.Join(runDir, "cooperations"),
		"COOPERATIONS_GENERATED_DIR="+filepath.Join(runDir, "generated"),
	)
	var stdout bytes.Buffer
	var stderr bytes.Buffer
	cmd.Stdout = &stdout
	cmd.Stderr = &stderr
	err := cmd.Run()
	if ctx.Err() == context.DeadlineExceeded {
		return stdout.String(), stderr.String(), 5, errors.New("coop step exceeded wallclock budget")
	}
	if err != nil {
		code := 1
		var exitErr *exec.ExitError
		if errors.As(err, &exitErr) {
			code = exitErr.ExitCode()
		}
		return stdout.String(), stderr.String(), code, err
	}
	return stdout.String(), stderr.String(), 0, nil
}

type filePaths struct {
	runDir       string
	artifactDir  string
	logDir       string
	stateDir     string
	artifactPath string
	logPath      string
	statePath    string
}

func runPaths(cfg config) filePaths {
	runDir := runRoot(cfg)
	name := cfg.Action
	if name == "" {
		name = "step"
	}
	return filePaths{
		runDir:       runDir,
		artifactDir:  filepath.Join(runDir, "artifacts"),
		logDir:       filepath.Join(runDir, "logs"),
		stateDir:     filepath.Join(runDir, "state"),
		artifactPath: filepath.Join(runDir, "artifacts", "cooperations-"+name+".md"),
		logPath:      filepath.Join(runDir, "logs", "cooperations-"+name+".log"),
		statePath:    filepath.Join(runDir, "state", "cooperations-"+name+".json"),
	}
}

func runRoot(cfg config) string {
	return filepath.Join(cfg.RunsRoot, cfg.RunID)
}

func renderReport(cfg config, input runInput, result coopStepResult, targetPath string, targetKind string) string {
	var b strings.Builder
	fmt.Fprintf(&b, "# Mamut Cooperations %s\n\n", strings.Title(cfg.Action))
	fmt.Fprintf(&b, "- run_id: `%s`\n", cfg.RunID)
	fmt.Fprintf(&b, "- task_id: `%s`\n", result.Task.ID)
	fmt.Fprintf(&b, "- step_kind: `%s`\n", result.Action)
	fmt.Fprintf(&b, "- current_state: `%s`\n", result.CurrentState)
	fmt.Fprintf(&b, "- current_role: `%s`\n", result.CurrentRole)
	fmt.Fprintf(&b, "- target: `%s`\n", targetPath)
	fmt.Fprintf(&b, "- target_kind: `%s`\n", targetKind)
	fmt.Fprintf(&b, "- sandbox: `%s`\n", input.Sandbox)
	fmt.Fprintf(&b, "- handoffs: `%d`\n\n", result.HandoffCount)
	if result.PendingApproval != nil {
		fmt.Fprintf(&b, "## Approval Request\n\n")
		fmt.Fprintf(&b, "- state: `%s`\n", result.PendingApproval.StateID)
		fmt.Fprintf(&b, "- return_to: `%s`\n", result.PendingApproval.ReturnTo)
		fmt.Fprintf(&b, "- options: `%s`\n\n", strings.Join(result.PendingApproval.Options, ", "))
	}
	fmt.Fprintf(&b, "## Cooperations Paths\n\n")
	fmt.Fprintf(&b, "- snapshot: `%s`\n", result.StepperSnapshot)
	fmt.Fprintf(&b, "- workflow_state: `%s`\n", result.WorkflowState)
	fmt.Fprintf(&b, "- generated: `%s`\n\n", result.GeneratedArtifacts)
	fmt.Fprintf(&b, "## Local Commands\n\n")
	fmt.Fprintf(&b, "```bash\n")
	fmt.Fprintf(&b, "COOPERATIONS_DIR=%q COOPERATIONS_GENERATED_DIR=%q coop step status %s\n", filepath.Join(runRoot(cfg), "cooperations"), filepath.Join(runRoot(cfg), "generated"), result.Task.ID)
	fmt.Fprintf(&b, "COOPERATIONS_DIR=%q COOPERATIONS_GENERATED_DIR=%q coop tui --task-file %q\n", filepath.Join(runRoot(cfg), "cooperations"), filepath.Join(runRoot(cfg), "generated"), filepath.Join(runRoot(cfg), "state", "cooperations-task.json"))
	fmt.Fprintf(&b, "```\n")
	return b.String()
}

func nextHint(result coopStepResult) string {
	switch result.Action {
	case "waiting_approval":
		return "resume"
	case "completed", "failed":
		return ""
	default:
		return "status"
	}
}

func errorFrom(err error) *stepError {
	var ve validationError
	if errors.As(err, &ve) {
		return &stepError{Code: ve.code, Message: ve.message, Details: ve.details}
	}
	return &stepError{Code: "unexpected", Message: err.Error()}
}

func exitCode(err error) int {
	var ve validationError
	if errors.As(err, &ve) {
		return 2
	}
	return 1
}

func emitJSON(result n8nResult) {
	data, err := json.MarshalIndent(result, "", "  ")
	if err != nil {
		fmt.Fprintf(os.Stderr, "marshal result: %v\n", err)
		return
	}
	fmt.Println(string(data))
}

func redactArgv(argv []string) []string {
	out := append([]string(nil), argv...)
	for i, arg := range out {
		if i > 0 && out[i-1] == "--note" {
			out[i] = "<approval-note>"
			continue
		}
		if strings.Contains(arg, "/runs/") {
			out[i] = "<run-file>"
		}
	}
	return out
}

func acquireTargetLock(runsRoot, targetPath, runID, action string, maxAgeSecs int) (func(), error) {
	lockDir := filepath.Join(runsRoot, ".locks")
	if err := os.MkdirAll(lockDir, 0o755); err != nil {
		return nil, validationError{code: "lock_dir_failed", message: err.Error()}
	}
	sum := sha256.Sum256([]byte(targetPath))
	lockPath := filepath.Join(lockDir, hex.EncodeToString(sum[:])+".lock")
	now := time.Now().UTC()
	if info, err := os.Stat(lockPath); err == nil {
		if now.Sub(info.ModTime()) < time.Duration(maxAgeSecs)*time.Second {
			data, _ := os.ReadFile(lockPath)
			return nil, validationError{code: "target_locked", message: "target has an active workspace-write lock", details: map[string]any{"lock": lockPath, "holder": string(data)}}
		}
		_ = os.Remove(lockPath)
	}
	f, err := os.OpenFile(lockPath, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0o644)
	if err != nil {
		return nil, validationError{code: "target_locked", message: err.Error(), details: map[string]any{"lock": lockPath}}
	}
	_, _ = fmt.Fprintf(f, "%s %s %s\n", runID, action, now.Format(time.RFC3339))
	_ = f.Close()
	return func() { _ = os.Remove(lockPath) }, nil
}

func isUnder(path, root string) bool {
	path = filepath.Clean(path)
	root = filepath.Clean(root)
	rel, err := filepath.Rel(root, path)
	return err == nil && rel != ".." && !strings.HasPrefix(rel, ".."+string(filepath.Separator))
}

func trim(value string) string {
	value = strings.TrimSpace(value)
	if len(value) > 4000 {
		return value[:4000] + "...<truncated>"
	}
	return value
}
