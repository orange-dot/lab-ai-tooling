package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"time"
)

const (
	schemaVersion = 1
	binaryVersion = "0.1.0"

	exitUnexpected = 1
	exitValidation = 2
	exitTemporal   = 3
	exitBadJSON    = 4
	exitIO         = 6
)

var runIDPattern = regexp.MustCompile(`^[A-Za-z0-9-]{16,80}$`)

type config struct {
	Mode            string
	RunID           string
	InputFile       string
	ApprovalFile    string
	Decision        string
	Note            string
	ReturnTo        string
	RunsRoot        string
	LabRoot         string
	Listen          string
	TemporalAddr    string
	Namespace       string
	TaskQueue       string
	OSSPhaseBin     string
	DryRun          bool
	ConnectTemporal bool
	ShowVersion     bool
}

type runRequest struct {
	SchemaVersion    int      `json:"schema_version,omitempty"`
	RunID            string   `json:"run_id,omitempty"`
	RunKind          string   `json:"run_kind,omitempty"`
	Target           string   `json:"target,omitempty"`
	Policy           string   `json:"policy,omitempty"`
	Sandbox          string   `json:"sandbox,omitempty"`
	ImplementSandbox string   `json:"implement_sandbox,omitempty"`
	Idea             string   `json:"idea,omitempty"`
	ApprovalPolicy   string   `json:"approval_policy,omitempty"`
	Capabilities     []string `json:"capabilities,omitempty"`
	DryRun           bool     `json:"dry_run"`
	ConnectTemporal  bool     `json:"connect_temporal,omitempty"`
}

type approvalDecision struct {
	SchemaVersion int    `json:"schema_version,omitempty"`
	StateID       string `json:"state_id,omitempty"`
	Decision      string `json:"decision,omitempty"`
	Note          string `json:"note,omitempty"`
	ReturnTo      string `json:"return_to,omitempty"`
}

type temporalRef struct {
	Connected  bool   `json:"connected"`
	Namespace  string `json:"namespace"`
	WorkflowID string `json:"workflow_id"`
	RunID      string `json:"run_id"`
}

type approvalRequest struct {
	StateID  string   `json:"state_id"`
	Options  []string `json:"options,omitempty"`
	ReturnTo string   `json:"return_to,omitempty"`
	Prompt   string   `json:"prompt,omitempty"`
}

type artifactRef struct {
	Path   string `json:"path"`
	SHA256 string `json:"sha256"`
}

type pathRefs struct {
	RunDir   string `json:"run_dir"`
	Input    string `json:"input"`
	Temporal string `json:"temporal"`
	State    string `json:"state"`
}

type gatewayError struct {
	Code    string         `json:"code"`
	Message string         `json:"message"`
	Details map[string]any `json:"details,omitempty"`
}

type runStatus struct {
	SchemaVersion   int              `json:"schema_version"`
	OK              bool             `json:"ok"`
	Replay          bool             `json:"replay"`
	RunID           string           `json:"run_id"`
	RunKind         string           `json:"run_kind"`
	Status          string           `json:"status"`
	CurrentPhase    string           `json:"current_phase"`
	Temporal        temporalRef      `json:"temporal"`
	ApprovalRequest *approvalRequest `json:"approval_request"`
	Artifact        *artifactRef     `json:"artifact"`
	Artifacts       []artifactRef    `json:"artifacts,omitempty"`
	Paths           pathRefs         `json:"paths"`
	CreatedAt       string           `json:"created_at"`
	UpdatedAt       string           `json:"updated_at"`
	Error           *gatewayError    `json:"error"`
}

type validationError struct {
	code    string
	message string
	details map[string]any
}

func (e validationError) Error() string { return e.message }

type ioError struct {
	code    string
	message string
}

func (e ioError) Error() string { return e.message }

func main() {
	cfg := parseFlags(os.Args[1:])
	if cfg.ShowVersion {
		fmt.Println("mamut-temporal-gateway " + binaryVersion)
		return
	}
	if cfg.Mode == "server" {
		if err := serve(cfg); err != nil {
			emitJSON(errorStatus("", err))
			os.Exit(exitCode(err))
		}
		return
	}
	if cfg.Mode == "worker" {
		if err := runWorker(cfg); err != nil {
			emitJSON(errorStatus("", err))
			os.Exit(exitCode(err))
		}
		return
	}
	result, code := runCLI(cfg)
	emitJSON(result)
	os.Exit(code)
}

func parseFlags(args []string) config {
	cfg := config{
		Mode:         "start",
		RunsRoot:     "${LAB_ROOT}/runs/mamut-lab-temporal",
		LabRoot:      "${LAB_ROOT}",
		Listen:       "127.0.0.1:8787",
		TemporalAddr: "127.0.0.1:7233",
		Namespace:    "default",
		TaskQueue:    "mamut-temporal-gateway",
	}
	defaultOSSPhaseBin := filepath.Join(cfg.LabRoot, "plugins", "mamut-lab-runner", "bin", "oss-contrib-phase")
	cfg.OSSPhaseBin = defaultOSSPhaseBin
	fs := flag.NewFlagSet("mamut-temporal-gateway", flag.ContinueOnError)
	fs.SetOutput(io.Discard)
	fs.StringVar(&cfg.Mode, "mode", cfg.Mode, "server, worker, start, status, signal-approval, or cancel")
	fs.StringVar(&cfg.RunID, "run-id", "", "run id")
	fs.StringVar(&cfg.InputFile, "input-file", "", "run input JSON")
	fs.StringVar(&cfg.ApprovalFile, "approval-file", "", "approval decision JSON")
	fs.StringVar(&cfg.Decision, "decision", "", "approval decision")
	fs.StringVar(&cfg.Note, "note", "", "approval note")
	fs.StringVar(&cfg.ReturnTo, "return-to", "", "approval return target")
	fs.StringVar(&cfg.RunsRoot, "runs-root", cfg.RunsRoot, "runs root")
	fs.StringVar(&cfg.LabRoot, "lab-root", cfg.LabRoot, "lab root")
	fs.StringVar(&cfg.Listen, "listen", cfg.Listen, "HTTP listen address")
	fs.StringVar(&cfg.TemporalAddr, "temporal-address", cfg.TemporalAddr, "Temporal frontend address")
	fs.StringVar(&cfg.Namespace, "namespace", cfg.Namespace, "Temporal namespace")
	fs.StringVar(&cfg.TaskQueue, "task-queue", cfg.TaskQueue, "Temporal task queue")
	fs.StringVar(&cfg.OSSPhaseBin, "oss-contrib-phase-bin", cfg.OSSPhaseBin, "oss-contrib-phase executable path")
	fs.BoolVar(&cfg.DryRun, "dry-run", false, "force dry-run input")
	fs.BoolVar(&cfg.ConnectTemporal, "connect-temporal", false, "start/query/signal real Temporal workflows")
	fs.BoolVar(&cfg.ShowVersion, "version", false, "print version")
	if err := fs.Parse(args); err != nil {
		cfg.Mode = "__bad_flags__"
	}
	if cfg.OSSPhaseBin == defaultOSSPhaseBin {
		cfg.OSSPhaseBin = filepath.Join(cfg.LabRoot, "plugins", "mamut-lab-runner", "bin", "oss-contrib-phase")
	}
	return cfg
}

func runCLI(cfg config) (runStatus, int) {
	var (
		status runStatus
		err    error
	)
	switch cfg.Mode {
	case "__bad_flags__":
		err = validationError{code: "bad_flags", message: "invalid command-line flags"}
	case "start":
		var req runRequest
		req, err = loadRunRequestFile(cfg)
		if cfg.DryRun {
			req.DryRun = true
		}
		if err == nil {
			status, err = startRun(cfg, req)
		}
	case "status":
		status, err = statusRun(cfg, cfg.RunID)
	case "signal-approval":
		var decision approvalDecision
		decision, err = loadApprovalDecision(cfg)
		if err == nil {
			status, err = signalApproval(cfg, cfg.RunID, decision)
		}
	case "cancel":
		status, err = cancelRun(cfg, cfg.RunID)
	default:
		err = validationError{code: "bad_mode", message: "mode must be server, worker, start, status, signal-approval, or cancel"}
	}
	if err != nil {
		return errorStatus(cfg.RunID, err), exitCode(err)
	}
	return status, 0
}

func serve(cfg config) error {
	return http.ListenAndServe(cfg.Listen, newHandler(cfg))
}

func newHandler(cfg config) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("/runs", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/runs" || r.Method != http.MethodPost {
			writeHTTP(w, errorStatus("", validationError{code: "not_found", message: "route not found"}), http.StatusNotFound)
			return
		}
		var req runRequest
		if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
			writeHTTP(w, errorStatus("", validationError{code: "bad_request_json", message: err.Error()}), http.StatusBadRequest)
			return
		}
		status, err := startRun(cfg, req)
		if err != nil {
			writeHTTP(w, errorStatus(req.RunID, err), httpStatus(err))
			return
		}
		writeHTTP(w, status, http.StatusOK)
	})
	mux.HandleFunc("/runs/", func(w http.ResponseWriter, r *http.Request) {
		runID, suffix, ok := splitRunPath(r.URL.Path)
		if !ok {
			writeHTTP(w, errorStatus("", validationError{code: "not_found", message: "route not found"}), http.StatusNotFound)
			return
		}
		switch {
		case suffix == "" && r.Method == http.MethodGet:
			status, err := statusRun(cfg, runID)
			if err != nil {
				writeHTTP(w, errorStatus(runID, err), httpStatus(err))
				return
			}
			writeHTTP(w, status, http.StatusOK)
		case suffix == "signals/approval" && r.Method == http.MethodPost:
			var decision approvalDecision
			if err := json.NewDecoder(r.Body).Decode(&decision); err != nil {
				writeHTTP(w, errorStatus(runID, validationError{code: "bad_approval_json", message: err.Error()}), http.StatusBadRequest)
				return
			}
			status, err := signalApproval(cfg, runID, decision)
			if err != nil {
				writeHTTP(w, errorStatus(runID, err), httpStatus(err))
				return
			}
			writeHTTP(w, status, http.StatusOK)
		case suffix == "cancel" && r.Method == http.MethodPost:
			status, err := cancelRun(cfg, runID)
			if err != nil {
				writeHTTP(w, errorStatus(runID, err), httpStatus(err))
				return
			}
			writeHTTP(w, status, http.StatusOK)
		case suffix == "artifacts" && r.Method == http.MethodGet:
			status, err := statusRun(cfg, runID)
			if err != nil {
				writeHTTP(w, errorStatus(runID, err), httpStatus(err))
				return
			}
			writeHTTP(w, map[string]any{
				"schema_version": schemaVersion,
				"ok":             true,
				"run_id":         runID,
				"artifacts":      artifactList(status),
				"error":          nil,
			}, http.StatusOK)
		default:
			writeHTTP(w, errorStatus(runID, validationError{code: "not_found", message: "route not found"}), http.StatusNotFound)
		}
	})
	return mux
}

func startRun(cfg config, req runRequest) (runStatus, error) {
	req = normalizeRunRequest(cfg, req)
	if err := validateRunRequest(cfg, req); err != nil {
		return runStatus{}, err
	}
	paths := pathsFor(cfg, req.RunID)
	if existing, ok, err := loadStatus(paths); err != nil {
		return runStatus{}, err
	} else if ok {
		existing.Replay = true
		return existing, nil
	}
	if err := ensureRunDirs(paths); err != nil {
		return runStatus{}, err
	}
	now := time.Now().UTC().Format(time.RFC3339)
	ref := temporalRef{
		Connected:  false,
		Namespace:  "default",
		WorkflowID: "mamut-oss-contrib-" + req.RunID,
		RunID:      "",
	}
	artifact, err := writeStartArtifact(paths, req, ref)
	if err != nil {
		return runStatus{}, err
	}
	if err := writeJSON(paths.inputPath, req); err != nil {
		return runStatus{}, ioError{code: "write_input_failed", message: err.Error()}
	}
	if err := writeJSON(paths.temporalPath, ref); err != nil {
		return runStatus{}, ioError{code: "write_temporal_failed", message: err.Error()}
	}
	status := runStatus{
		SchemaVersion: schemaVersion,
		OK:            true,
		RunID:         req.RunID,
		RunKind:       req.RunKind,
		Status:        "created",
		CurrentPhase:  "gateway_created",
		Temporal:      ref,
		Artifact:      artifact,
		Artifacts:     []artifactRef{*artifact},
		Paths:         paths.refs(),
		CreatedAt:     now,
		UpdatedAt:     now,
	}
	if err := saveStatus(paths, status); err != nil {
		return runStatus{}, err
	}
	if cfg.ConnectTemporal || req.ConnectTemporal {
		started, err := startTemporalWorkflow(cfg, paths, req)
		if err != nil {
			return runStatus{}, err
		}
		status.Temporal = started
		status.Status = "running"
		status.CurrentPhase = "repo_preflight"
		status.UpdatedAt = time.Now().UTC().Format(time.RFC3339)
		if err := writeJSON(paths.temporalPath, started); err != nil {
			return runStatus{}, ioError{code: "write_temporal_failed", message: err.Error()}
		}
		if err := saveStatus(paths, status); err != nil {
			return runStatus{}, err
		}
	}
	return status, nil
}

func statusRun(cfg config, runID string) (runStatus, error) {
	if !runIDPattern.MatchString(runID) {
		return runStatus{}, validationError{code: "bad_run_id", message: "run-id must match ^[A-Za-z0-9-]{16,80}$"}
	}
	status, ok, err := loadStatus(pathsFor(cfg, runID))
	if err != nil {
		return runStatus{}, err
	}
	if !ok {
		return runStatus{}, validationError{code: "run_not_found", message: "run status not found"}
	}
	if cfg.ConnectTemporal && status.Temporal.Connected {
		refreshed, err := queryTemporalWorkflowStatus(cfg, status)
		if err != nil {
			return runStatus{}, err
		}
		status.Status = refreshed.Status
		status.CurrentPhase = refreshed.CurrentPhase
		status.ApprovalRequest = refreshed.ApprovalRequest
		status.Artifacts = mergeArtifacts(status.Artifact, refreshed.Artifacts)
		status.UpdatedAt = time.Now().UTC().Format(time.RFC3339)
		if err := saveStatus(pathsFor(cfg, runID), status); err != nil {
			return runStatus{}, err
		}
	}
	return status, nil
}

func signalApproval(cfg config, runID string, decision approvalDecision) (runStatus, error) {
	status, err := statusRun(cfg, runID)
	if err != nil {
		return runStatus{}, err
	}
	decision = normalizeApprovalDecision(status, decision)
	if err := validateApprovalDecision(decision); err != nil {
		return runStatus{}, err
	}
	if cfg.ConnectTemporal && status.Temporal.Connected {
		if err := signalTemporalApproval(cfg, status, decision); err != nil {
			return runStatus{}, err
		}
	}
	paths := pathsFor(cfg, runID)
	name := approvalFileName(decision)
	if err := writeJSON(filepath.Join(paths.approvalsDir, name), decision); err != nil {
		return runStatus{}, ioError{code: "write_approval_failed", message: err.Error()}
	}
	status.Status = "approval_received"
	status.CurrentPhase = decision.StateID
	status.ApprovalRequest = nil
	status.UpdatedAt = time.Now().UTC().Format(time.RFC3339)
	if err := saveStatus(paths, status); err != nil {
		return runStatus{}, err
	}
	return status, nil
}

func cancelRun(cfg config, runID string) (runStatus, error) {
	status, err := statusRun(cfg, runID)
	if err != nil {
		return runStatus{}, err
	}
	if cfg.ConnectTemporal && status.Temporal.Connected {
		if err := cancelTemporalWorkflow(cfg, status); err != nil {
			return runStatus{}, err
		}
	}
	status.Status = "cancel_requested"
	status.CurrentPhase = "cancel_requested"
	status.UpdatedAt = time.Now().UTC().Format(time.RFC3339)
	if err := saveStatus(pathsFor(cfg, runID), status); err != nil {
		return runStatus{}, err
	}
	return status, nil
}

func loadRunRequestFile(cfg config) (runRequest, error) {
	if cfg.InputFile == "" {
		return runRequest{}, validationError{code: "missing_input_file", message: "input-file is required"}
	}
	path, err := validateUnderRoot(cfg.InputFile, cfg.RunsRoot, "input_file_outside_runs_root")
	if err != nil {
		return runRequest{}, err
	}
	data, err := os.ReadFile(path)
	if err != nil {
		return runRequest{}, validationError{code: "input_file_unreadable", message: err.Error()}
	}
	var req runRequest
	if err := json.Unmarshal(data, &req); err != nil {
		return runRequest{}, validationError{code: "bad_input_json", message: err.Error()}
	}
	if cfg.RunID != "" {
		req.RunID = cfg.RunID
	}
	return req, nil
}

func loadApprovalDecision(cfg config) (approvalDecision, error) {
	var decision approvalDecision
	if cfg.ApprovalFile != "" {
		path, err := validateUnderRoot(cfg.ApprovalFile, cfg.RunsRoot, "approval_file_outside_runs_root")
		if err != nil {
			return approvalDecision{}, err
		}
		data, err := os.ReadFile(path)
		if err != nil {
			return approvalDecision{}, validationError{code: "approval_file_unreadable", message: err.Error()}
		}
		if err := json.Unmarshal(data, &decision); err != nil {
			return approvalDecision{}, validationError{code: "bad_approval_json", message: err.Error()}
		}
	}
	if cfg.Decision != "" {
		decision.Decision = cfg.Decision
	}
	if cfg.Note != "" {
		decision.Note = cfg.Note
	}
	if cfg.ReturnTo != "" {
		decision.ReturnTo = cfg.ReturnTo
	}
	return decision, nil
}

func normalizeRunRequest(cfg config, req runRequest) runRequest {
	if req.RunID == "" {
		req.RunID = generateRunID()
	}
	if req.RunKind == "" {
		req.RunKind = "oss_contrib"
	}
	if req.Policy == "" {
		req.Policy = "temporal"
	}
	if req.Target == "" {
		req.Target = "workspace/platform/temporal"
	}
	if req.Sandbox == "" {
		req.Sandbox = "read-only"
	}
	if req.ApprovalPolicy == "" {
		req.ApprovalPolicy = "human_required"
	}
	if cfg.DryRun {
		req.DryRun = true
	}
	if !req.DryRun {
		req.DryRun = true
	}
	return req
}

func validateRunRequest(cfg config, req runRequest) error {
	if req.SchemaVersion != 0 && req.SchemaVersion != schemaVersion {
		return validationError{code: "bad_schema_version", message: "schema_version must be 1"}
	}
	if !runIDPattern.MatchString(req.RunID) {
		return validationError{code: "bad_run_id", message: "run-id must match ^[A-Za-z0-9-]{16,80}$"}
	}
	if req.RunKind != "oss_contrib" {
		return validationError{code: "bad_run_kind", message: "run_kind must be oss_contrib for V1"}
	}
	if req.Policy != "temporal" {
		return validationError{code: "bad_policy", message: "policy must be temporal for the first gateway slice"}
	}
	_, _, err := validateTarget(cfg.LabRoot, req.Target, req.Sandbox)
	return err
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

func normalizeApprovalDecision(status runStatus, decision approvalDecision) approvalDecision {
	decision.Decision = canonicalDecision(decision.Decision)
	if decision.StateID == "" {
		if status.ApprovalRequest != nil && status.ApprovalRequest.StateID != "" {
			decision.StateID = status.ApprovalRequest.StateID
		} else {
			decision.StateID = "plan_approval_wait"
		}
	}
	if decision.ReturnTo == "" && status.ApprovalRequest != nil {
		decision.ReturnTo = status.ApprovalRequest.ReturnTo
	}
	if decision.SchemaVersion == 0 {
		decision.SchemaVersion = schemaVersion
	}
	return decision
}

func validateApprovalDecision(decision approvalDecision) error {
	if decision.SchemaVersion != schemaVersion {
		return validationError{code: "bad_schema_version", message: "schema_version must be 1"}
	}
	if strings.TrimSpace(decision.StateID) == "" {
		return validationError{code: "missing_state_id", message: "state_id is required"}
	}
	switch decision.Decision {
	case "approve", "return-to-step", "reject":
		return nil
	default:
		return validationError{code: "bad_decision", message: "decision must be approve, return-to-step, or reject"}
	}
}

func canonicalDecision(value string) string {
	switch strings.ToLower(strings.TrimSpace(value)) {
	case "approve", "approved", "yes", "go":
		return "approve"
	case "edit", "return", "return-to-step", "changes_requested", "request_changes":
		return "return-to-step"
	case "reject", "rejected", "no", "stop":
		return "reject"
	default:
		return strings.ToLower(strings.TrimSpace(value))
	}
}

type runPaths struct {
	runDir       string
	artifactDir  string
	logDir       string
	stateDir     string
	approvalsDir string
	reportsDir   string
	inputPath    string
	temporalPath string
	statusPath   string
}

func pathsFor(cfg config, runID string) runPaths {
	runDir := filepath.Join(cfg.RunsRoot, runID)
	return runPaths{
		runDir:       runDir,
		artifactDir:  filepath.Join(runDir, "artifacts"),
		logDir:       filepath.Join(runDir, "logs"),
		stateDir:     filepath.Join(runDir, "state"),
		approvalsDir: filepath.Join(runDir, "approvals"),
		reportsDir:   filepath.Join(runDir, "reports"),
		inputPath:    filepath.Join(runDir, "input.json"),
		temporalPath: filepath.Join(runDir, "temporal.json"),
		statusPath:   filepath.Join(runDir, "state", "status.json"),
	}
}

func (p runPaths) refs() pathRefs {
	return pathRefs{
		RunDir:   p.runDir,
		Input:    p.inputPath,
		Temporal: p.temporalPath,
		State:    p.statusPath,
	}
}

func ensureRunDirs(paths runPaths) error {
	for _, dir := range []string{paths.artifactDir, paths.logDir, paths.stateDir, paths.approvalsDir, paths.reportsDir} {
		if err := os.MkdirAll(dir, 0o755); err != nil {
			return ioError{code: "mkdir_failed", message: err.Error()}
		}
	}
	return nil
}

func writeStartArtifact(paths runPaths, req runRequest, ref temporalRef) (*artifactRef, error) {
	var b strings.Builder
	fmt.Fprintf(&b, "# Temporal Gateway Run\n\n")
	fmt.Fprintf(&b, "- run_id: `%s`\n", req.RunID)
	fmt.Fprintf(&b, "- run_kind: `%s`\n", req.RunKind)
	fmt.Fprintf(&b, "- target: `%s`\n", req.Target)
	fmt.Fprintf(&b, "- policy: `%s`\n", req.Policy)
	fmt.Fprintf(&b, "- sandbox: `%s`\n", req.Sandbox)
	fmt.Fprintf(&b, "- temporal_connected: `%t`\n", ref.Connected)
	fmt.Fprintf(&b, "- workflow_id: `%s`\n\n", ref.WorkflowID)
	fmt.Fprintf(&b, "## Idea\n\n%s\n", strings.TrimSpace(req.Idea))
	path := filepath.Join(paths.artifactDir, "gateway-start.md")
	body := b.String()
	sum := sha256.Sum256([]byte(body))
	if err := os.WriteFile(path, []byte(body), 0o644); err != nil {
		return nil, ioError{code: "write_artifact_failed", message: err.Error()}
	}
	return &artifactRef{Path: path, SHA256: hex.EncodeToString(sum[:])}, nil
}

func saveStatus(paths runPaths, status runStatus) error {
	if err := writeJSON(paths.statusPath, status); err != nil {
		return ioError{code: "write_status_failed", message: err.Error()}
	}
	return nil
}

func loadStatus(paths runPaths) (runStatus, bool, error) {
	data, err := os.ReadFile(paths.statusPath)
	if err != nil {
		if os.IsNotExist(err) {
			return runStatus{}, false, nil
		}
		return runStatus{}, false, ioError{code: "read_status_failed", message: err.Error()}
	}
	var status runStatus
	if err := json.Unmarshal(data, &status); err != nil {
		return runStatus{}, false, validationError{code: "bad_status_json", message: err.Error()}
	}
	return status, true, nil
}

func writeJSON(path string, value any) error {
	data, err := json.MarshalIndent(value, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(path, append(data, '\n'), 0o644)
}

func validateUnderRoot(path, root, code string) (string, error) {
	if path == "" {
		return "", validationError{code: "missing_path", message: "path is required"}
	}
	if !filepath.IsAbs(path) {
		path = filepath.Join(root, path)
	}
	path = filepath.Clean(path)
	root = filepath.Clean(root)
	if !isUnder(path, root) {
		return "", validationError{code: code, message: "path must be under runs-root", details: map[string]any{"path": path, "runs_root": root}}
	}
	return path, nil
}

func splitRunPath(path string) (string, string, bool) {
	rest := strings.TrimPrefix(path, "/runs/")
	if rest == path || rest == "" {
		return "", "", false
	}
	parts := strings.SplitN(rest, "/", 2)
	if !runIDPattern.MatchString(parts[0]) {
		return "", "", false
	}
	if len(parts) == 1 {
		return parts[0], "", true
	}
	return parts[0], parts[1], true
}

func artifactList(status runStatus) []artifactRef {
	return mergeArtifacts(status.Artifact, status.Artifacts)
}

func mergeArtifacts(primary *artifactRef, rest []artifactRef) []artifactRef {
	seen := map[string]bool{}
	var out []artifactRef
	if primary != nil && primary.Path != "" {
		out = append(out, *primary)
		seen[primary.Path] = true
	}
	for _, artifact := range rest {
		if artifact.Path == "" || seen[artifact.Path] {
			continue
		}
		out = append(out, artifact)
		seen[artifact.Path] = true
	}
	return out
}

func approvalFileName(decision approvalDecision) string {
	state := strings.NewReplacer("/", "-", "\\", "-", " ", "_").Replace(decision.StateID)
	return time.Now().UTC().Format("20060102T150405Z") + "-" + state + ".json"
}

func generateRunID() string {
	return time.Now().UTC().Format("20060102T150405Z") + "-temporal"
}

func errorStatus(runID string, err error) runStatus {
	return runStatus{
		SchemaVersion: schemaVersion,
		OK:            false,
		RunID:         runID,
		Error:         gatewayErrFromError(err),
	}
}

func gatewayErrFromError(err error) *gatewayError {
	var ve validationError
	if errors.As(err, &ve) {
		return &gatewayError{Code: ve.code, Message: ve.message, Details: ve.details}
	}
	var ioe ioError
	if errors.As(err, &ioe) {
		return &gatewayError{Code: ioe.code, Message: ioe.message}
	}
	var te temporalOpError
	if errors.As(err, &te) {
		return &gatewayError{Code: te.code, Message: te.message}
	}
	return &gatewayError{Code: "unexpected", Message: err.Error()}
}

func exitCode(err error) int {
	var te temporalOpError
	if errors.As(err, &te) {
		return exitTemporal
	}
	var ve validationError
	if errors.As(err, &ve) {
		if ve.code == "bad_status_json" || strings.HasPrefix(ve.code, "bad_") && strings.Contains(ve.code, "json") {
			return exitBadJSON
		}
		return exitValidation
	}
	var ioe ioError
	if errors.As(err, &ioe) {
		return exitIO
	}
	return exitUnexpected
}

func httpStatus(err error) int {
	var te temporalOpError
	if errors.As(err, &te) {
		return http.StatusBadGateway
	}
	var ve validationError
	if errors.As(err, &ve) {
		switch ve.code {
		case "run_not_found", "not_found":
			return http.StatusNotFound
		default:
			return http.StatusBadRequest
		}
	}
	return http.StatusInternalServerError
}

func writeHTTP(w http.ResponseWriter, value any, code int) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(code)
	_ = json.NewEncoder(w).Encode(value)
}

func emitJSON(value any) {
	data, err := json.MarshalIndent(value, "", "  ")
	if err != nil {
		fmt.Fprintf(os.Stderr, "marshal result: %v\n", err)
		return
	}
	fmt.Println(string(data))
}

func isUnder(path, root string) bool {
	path = filepath.Clean(path)
	root = filepath.Clean(root)
	rel, err := filepath.Rel(root, path)
	return err == nil && rel != ".." && !strings.HasPrefix(rel, ".."+string(filepath.Separator))
}
