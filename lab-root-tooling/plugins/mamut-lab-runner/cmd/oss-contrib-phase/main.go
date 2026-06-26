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
	"strconv"
	"strings"
	"time"
)

const (
	schemaVersion = 1
	binaryVersion = "0.1.0"

	exitUnexpected = 1
	exitValidation = 2
	exitPreflight  = 3
	exitNoOutput   = 4
	exitTimeout    = 5
	exitIO         = 6
)

var (
	runIDPattern = regexp.MustCompile(`^[A-Za-z0-9-]{16,80}$`)
	namePattern  = regexp.MustCompile(`^[A-Za-z0-9._-]+$`)
	phaseSet     = map[string]bool{
		"search_candidates": true,
		"repo_preflight":    true,
		"issue_investigate": true,
		"plan":              true,
		"claude_review":     true,
		"gemini_review":     true,
		"plan_refine":       true,
		"branch_prepare":    true,
		"implement":         true,
		"validate":          true,
		"final_review":      true,
		"pr_package":        true,
		"push_branch":       true,
		"create_draft_pr":   true,
		"ci_monitor":        true,
		"ci_investigate":    true,
		"post_comment":      true,
		"rerun_ci":          true,
		"nudge_followup":    true,
		"final_report":      true,
	}
	writePhaseSet = map[string]bool{
		"branch_prepare":  true,
		"implement":       true,
		"push_branch":     true,
		"create_draft_pr": true,
		"post_comment":    true,
		"rerun_ci":        true,
		"nudge_followup":  true,
	}
	nextPhase = map[string]string{
		"search_candidates": "repo_preflight",
		"repo_preflight":    "issue_investigate",
		"issue_investigate": "plan",
		"plan":              "gemini_review",
		"claude_review":     "plan_refine",
		"gemini_review":     "plan_refine",
		"plan_refine":       "branch_prepare",
		"branch_prepare":    "implement",
		"implement":         "validate",
		"validate":          "final_review",
		"final_review":      "pr_package",
		"pr_package":        "push_branch",
		"push_branch":       "create_draft_pr",
		"create_draft_pr":   "ci_monitor",
		"ci_monitor":        "ci_investigate",
		"ci_investigate":    "final_report",
		"post_comment":      "ci_monitor",
		"rerun_ci":          "ci_monitor",
		"nudge_followup":    "ci_monitor",
	}
)

type config struct {
	RunID            string
	Phase            string
	RepoPolicy       string
	InputFile        string
	ApprovalToken    string
	RunsRoot         string
	LabRoot          string
	MaxCandidates    int
	MaxWallclockSecs int
	DryRun           bool
	ShowVersion      bool
}

type phaseInput struct {
	RepoPolicy    string   `json:"repo_policy"`
	SearchQuery   string   `json:"search_query"`
	MaxCandidates int      `json:"max_candidates"`
	Target        string   `json:"target"`
	IssueURL      string   `json:"issue_url"`
	IssueNumber   int      `json:"issue_number"`
	PRURL         string   `json:"pr_url"`
	PRNumber      int      `json:"pr_number"`
	BranchName    string   `json:"branch_name"`
	BaseBranch    string   `json:"base_branch"`
	Title         string   `json:"title"`
	CommentBody   string   `json:"comment_body"`
	CIRunID       string   `json:"ci_run_id"`
	Capabilities  []string `json:"capabilities"`
	Notes         string   `json:"notes"`
	DryRun        bool     `json:"dry_run"`
}

type repoPolicy struct {
	ID                 string
	UpstreamRepo       string
	ForkRepo           string
	ForkRemote         string
	DefaultTarget      string
	DefaultBase        string
	BranchPrefix       string
	DraftPRRequired    bool
	IssueComments      bool
	PRComments         bool
	MaxFilesChanged    int
	AllowedTargets     []string
	AllowedWritePhases []string
	ValidationCommands []string
	SearchQueries      []string
}

type artifactRef struct {
	Path   string `json:"path"`
	SHA256 string `json:"sha256"`
}

type pathRef struct {
	Path string `json:"path"`
}

type phaseError struct {
	Code    string         `json:"code"`
	Message string         `json:"message"`
	Details map[string]any `json:"details,omitempty"`
}

type phaseResult struct {
	SchemaVersion int          `json:"schema_version"`
	OK            bool         `json:"ok"`
	Replay        bool         `json:"replay"`
	RunID         string       `json:"run_id"`
	Phase         string       `json:"phase"`
	RepoPolicy    string       `json:"repo_policy"`
	StartedAt     string       `json:"started_at"`
	EndedAt       string       `json:"ended_at"`
	DurationMS    int64        `json:"duration_ms"`
	Executable    string       `json:"executable"`
	ArgvRedacted  []string     `json:"argv_redacted"`
	ExitCode      int          `json:"exit_code"`
	Artifact      *artifactRef `json:"artifact"`
	Log           *pathRef     `json:"log"`
	StateFragment *pathRef     `json:"state_fragment"`
	NextPhaseHint string       `json:"next_phase_hint"`
	Error         *phaseError  `json:"error"`
}

type validationError struct {
	code    string
	message string
	details map[string]any
}

func (e validationError) Error() string { return e.message }

type preflightError struct {
	code    string
	message string
	details map[string]any
}

func (e preflightError) Error() string { return e.message }

type ioPhaseError struct {
	code    string
	message string
}

func (e ioPhaseError) Error() string { return e.message }

func main() {
	cfg := parseFlags(os.Args[1:])
	if cfg.ShowVersion {
		printVersion()
		return
	}
	result, code := executePhase(cfg)
	emitJSON(result)
	os.Exit(code)
}

func parseFlags(args []string) config {
	cfg := config{
		RunsRoot:         "${LAB_ROOT}/runs/oss-contrib",
		LabRoot:          "${LAB_ROOT}",
		MaxCandidates:    5,
		MaxWallclockSecs: 900,
	}
	fs := flag.NewFlagSet("oss-contrib-phase", flag.ContinueOnError)
	fs.SetOutput(io.Discard)
	fs.StringVar(&cfg.RunID, "run-id", "", "run id")
	fs.StringVar(&cfg.Phase, "phase", "", "phase")
	fs.StringVar(&cfg.RepoPolicy, "repo-policy", "", "repo policy id")
	fs.StringVar(&cfg.InputFile, "input-file", "", "input JSON")
	fs.StringVar(&cfg.ApprovalToken, "approval-token", "", "approval token for write phases")
	fs.StringVar(&cfg.RunsRoot, "runs-root", cfg.RunsRoot, "runs root")
	fs.StringVar(&cfg.LabRoot, "lab-root", cfg.LabRoot, "lab root")
	fs.IntVar(&cfg.MaxCandidates, "max-candidates", cfg.MaxCandidates, "max candidates")
	fs.IntVar(&cfg.MaxWallclockSecs, "max-wallclock-secs", cfg.MaxWallclockSecs, "max wallclock seconds")
	fs.BoolVar(&cfg.DryRun, "dry-run", false, "dry run")
	fs.BoolVar(&cfg.ShowVersion, "version", false, "print version")
	if err := fs.Parse(args); err != nil {
		cfg.Phase = "__flag_error__"
	}
	return cfg
}

func printVersion() {
	codexPath, _ := exec.LookPath("codex")
	geminiPath, _ := exec.LookPath("gemini")
	ghPath, _ := exec.LookPath("gh")
	gitPath, _ := exec.LookPath("git")
	fmt.Printf("oss-contrib-phase %s\ncodex=%s\ngemini=%s\ngh=%s\ngit=%s\n", binaryVersion, codexPath, geminiPath, ghPath, gitPath)
}

func executePhase(cfg config) (phaseResult, int) {
	start := time.Now().UTC()
	result := phaseResult{
		SchemaVersion: schemaVersion,
		OK:            false,
		RunID:         cfg.RunID,
		Phase:         cfg.Phase,
		RepoPolicy:    cfg.RepoPolicy,
		StartedAt:     start.Format(time.RFC3339),
		NextPhaseHint: nextPhase[cfg.Phase],
	}
	finish := func(code int) (phaseResult, int) {
		end := time.Now().UTC()
		result.EndedAt = end.Format(time.RFC3339)
		result.DurationMS = end.Sub(start).Milliseconds()
		return result, code
	}

	if cfg.Phase == "__flag_error__" {
		result.Error = phaseErr("bad_flags", "invalid command-line flags", nil)
		return finish(exitValidation)
	}

	input, inputText, err := loadInput(cfg)
	if err != nil {
		result.Error = phaseErrFromError(err)
		return finish(exitCodeForError(err))
	}
	cfg = mergeInput(cfg, input)
	result.RunID = cfg.RunID
	result.Phase = cfg.Phase
	result.RepoPolicy = cfg.RepoPolicy
	result.NextPhaseHint = nextPhase[cfg.Phase]

	if err := validateConfig(cfg); err != nil {
		result.Error = phaseErrFromError(err)
		return finish(exitCodeForError(err))
	}
	policy, err := loadPolicy(cfg.LabRoot, cfg.RepoPolicy)
	if err != nil {
		result.Error = phaseErrFromError(err)
		return finish(exitCodeForError(err))
	}
	input = mergePolicyInput(input, policy)
	if err := validatePolicyInput(cfg, input, policy); err != nil {
		result.Error = phaseErrFromError(err)
		return finish(exitCodeForError(err))
	}

	paths := phasePaths(cfg)
	if replay, ok := loadReplay(paths.statePath, paths.artifactPath); ok {
		replay.Replay = true
		return replay, 0
	}

	targetPath := ""
	if input.Target != "" && cfg.Phase != "search_candidates" {
		targetPath, err = validateTarget(cfg.LabRoot, input.Target, policy)
		if err != nil {
			result.Error = phaseErrFromError(err)
			return finish(exitCodeForError(err))
		}
	}
	if writePhaseSet[cfg.Phase] {
		if err := validateWriteApproval(cfg, policy); err != nil {
			result.Error = phaseErrFromError(err)
			return finish(exitCodeForError(err))
		}
	}

	executable, argv, promptText := commandForPhase(cfg, input, inputText, policy, targetPath)
	result.Executable = executable
	result.ArgvRedacted = redactArgv(argv)

	if !cfg.DryRun {
		if _, err := exec.LookPath(executable); err != nil {
			result.Error = phaseErr("missing_executable", fmt.Sprintf("%s is not in PATH", executable), map[string]any{"executable": executable})
			return finish(exitPreflight)
		}
	}

	output, stderr, exitCode, runErr := runOrDry(cfg, executable, argv, targetPath, promptText, input, policy)
	result.ExitCode = exitCode
	if runErr != nil {
		result.Error = phaseErr("phase_failure", runErr.Error(), map[string]any{"stderr": trimForJSON(redactSecrets(stderr))})
	}
	if !cfg.DryRun && strings.TrimSpace(output) == "" && runErr == nil {
		result.Error = phaseErr("empty_output", "phase produced no output", nil)
		return finish(exitNoOutput)
	}

	artifactText := output
	if cfg.DryRun {
		artifactText = dryRunArtifact(cfg, input, policy, executable, argv, targetPath, promptText)
	}
	artifact, logRef, stateRef, err := writePhaseFiles(paths, result, artifactText, stderr, promptText, input, policy)
	if err != nil {
		result.Error = phaseErrFromError(err)
		return finish(exitIO)
	}
	result.Artifact = artifact
	result.Log = logRef
	result.StateFragment = stateRef
	if runErr == nil {
		result.OK = true
		result.Error = nil
		result, code := finish(0)
		_ = writeState(paths.statePath, result)
		return result, code
	}
	result, code := finish(exitUnexpected)
	_ = writeState(paths.statePath, result)
	return result, code
}

func loadInput(cfg config) (phaseInput, string, error) {
	if cfg.InputFile == "" {
		return phaseInput{}, "", nil
	}
	path, err := validateInputFilePath(cfg.RunsRoot, cfg.InputFile)
	if err != nil {
		return phaseInput{}, "", err
	}
	data, err := os.ReadFile(path)
	if err != nil {
		return phaseInput{}, "", preflightError{code: "input_file_unreadable", message: err.Error(), details: map[string]any{"path": path}}
	}
	input, err := parseInputJSON(data)
	if err != nil {
		return phaseInput{}, "", validationError{code: "bad_input_json", message: err.Error(), details: map[string]any{"path": path}}
	}
	return input, string(data), nil
}

func parseInputJSON(data []byte) (phaseInput, error) {
	var input phaseInput
	if err := json.Unmarshal(data, &input); err != nil {
		var rows []phaseInput
		if listErr := json.Unmarshal(data, &rows); listErr != nil {
			return phaseInput{}, err
		}
		if len(rows) != 1 {
			return phaseInput{}, fmt.Errorf("input JSON array must contain exactly one object")
		}
		input = rows[0]
	}
	return input, nil
}

func mergeInput(cfg config, input phaseInput) config {
	if cfg.RepoPolicy == "" {
		cfg.RepoPolicy = input.RepoPolicy
	}
	if input.MaxCandidates > 0 && cfg.MaxCandidates == 5 {
		cfg.MaxCandidates = input.MaxCandidates
	}
	if input.DryRun {
		cfg.DryRun = true
	}
	return cfg
}

func mergePolicyInput(input phaseInput, policy repoPolicy) phaseInput {
	if input.Target == "" {
		input.Target = policy.DefaultTarget
	}
	if input.BaseBranch == "" {
		input.BaseBranch = policy.DefaultBase
	}
	if input.IssueNumber == 0 {
		input.IssueNumber = issueNumberFromURL(input.IssueURL)
	}
	if input.BranchName == "" && input.IssueNumber > 0 {
		input.BranchName = fmt.Sprintf("%s%d", policy.BranchPrefix, input.IssueNumber)
	}
	return input
}

func issueNumberFromURL(issueURL string) int {
	value := strings.TrimSpace(strings.TrimRight(issueURL, "/"))
	if value == "" {
		return 0
	}
	if n, err := strconv.Atoi(value); err == nil {
		return n
	}
	_, tail, ok := strings.Cut(value, "/issues/")
	if !ok {
		return 0
	}
	tail = strings.Trim(tail, "/")
	number, _, _ := strings.Cut(tail, "/")
	n, err := strconv.Atoi(number)
	if err != nil {
		return 0
	}
	return n
}

func validateConfig(cfg config) error {
	if !runIDPattern.MatchString(cfg.RunID) {
		return validationError{code: "bad_run_id", message: "run-id must match ^[A-Za-z0-9-]{16,80}$", details: map[string]any{"run_id": cfg.RunID}}
	}
	if !phaseSet[cfg.Phase] {
		return validationError{code: "bad_phase", message: "unknown phase", details: map[string]any{"phase": cfg.Phase}}
	}
	if cfg.RepoPolicy == "" || !namePattern.MatchString(cfg.RepoPolicy) {
		return validationError{code: "bad_repo_policy", message: "repo-policy is required and must be a simple name", details: map[string]any{"repo_policy": cfg.RepoPolicy}}
	}
	if cfg.MaxCandidates < 1 || cfg.MaxCandidates > 20 {
		return validationError{code: "bad_max_candidates", message: "max-candidates must be 1..20", details: map[string]any{"max_candidates": cfg.MaxCandidates}}
	}
	if cfg.MaxWallclockSecs < 1 {
		return validationError{code: "bad_max_wallclock_secs", message: "max-wallclock-secs must be positive", details: map[string]any{"max_wallclock_secs": cfg.MaxWallclockSecs}}
	}
	return nil
}

func validatePolicyInput(cfg config, input phaseInput, policy repoPolicy) error {
	if cfg.Phase == "search_candidates" {
		if strings.TrimSpace(input.SearchQuery) == "" && len(policy.SearchQueries) == 0 {
			return validationError{code: "missing_search_query", message: "search_candidates needs search_query or policy search_queries"}
		}
		return nil
	}
	if strings.TrimSpace(input.Target) == "" {
		return validationError{code: "missing_target", message: "target is required after search"}
	}
	if strings.Contains(input.BranchName, "\x00") || strings.Contains(input.BranchName, " ") {
		return validationError{code: "bad_branch_name", message: "branch_name must not contain spaces or NUL", details: map[string]any{"branch_name": input.BranchName}}
	}
	return nil
}

func validateWriteApproval(cfg config, policy repoPolicy) error {
	if !contains(policy.AllowedWritePhases, cfg.Phase) {
		return validationError{code: "write_phase_forbidden", message: "write phase is not allowed by repo policy", details: map[string]any{"phase": cfg.Phase, "policy": policy.ID}}
	}
	expected := "approve:" + cfg.Phase + ":" + cfg.RunID
	if cfg.ApprovalToken != expected {
		return validationError{code: "missing_write_approval", message: "write phase requires matching approval token", details: map[string]any{"phase": cfg.Phase, "expected_shape": "approve:<phase>:<run-id>"}}
	}
	return nil
}

func loadPolicy(labRoot, id string) (repoPolicy, error) {
	path := filepath.Join(labRoot, "plugins", "mamut-lab-runner", "oss-policies", id+".yaml")
	data, err := os.ReadFile(path)
	if err != nil {
		return repoPolicy{}, preflightError{code: "missing_policy", message: err.Error(), details: map[string]any{"policy": id, "path": path}}
	}
	policy, err := parsePolicy(data)
	if err != nil {
		return repoPolicy{}, validationError{code: "bad_policy", message: err.Error(), details: map[string]any{"policy": id, "path": path}}
	}
	if policy.ID == "" {
		policy.ID = id
	}
	if policy.DefaultBase == "" {
		policy.DefaultBase = "main"
	}
	if policy.ForkRemote == "" {
		policy.ForkRemote = "fork"
	}
	if policy.BranchPrefix == "" {
		policy.BranchPrefix = "oss-"
	}
	if len(policy.AllowedWritePhases) == 0 {
		policy.AllowedWritePhases = []string{"branch_prepare", "implement", "push_branch", "create_draft_pr", "post_comment", "rerun_ci", "nudge_followup"}
	}
	return policy, nil
}

func parsePolicy(data []byte) (repoPolicy, error) {
	var policy repoPolicy
	var section string
	for _, rawLine := range strings.Split(string(data), "\n") {
		line := strings.TrimSpace(rawLine)
		if line == "" || strings.HasPrefix(line, "#") || line == "version: 1" {
			continue
		}
		if strings.HasSuffix(line, ":") && !strings.HasPrefix(line, "-") {
			section = strings.TrimSuffix(line, ":")
			continue
		}
		if strings.HasPrefix(line, "- ") {
			value := strings.Trim(strings.TrimPrefix(line, "- "), `"`)
			switch section {
			case "allowed_targets":
				policy.AllowedTargets = append(policy.AllowedTargets, value)
			case "allowed_write_phases":
				policy.AllowedWritePhases = append(policy.AllowedWritePhases, value)
			case "validation_commands":
				policy.ValidationCommands = append(policy.ValidationCommands, value)
			case "search_queries":
				policy.SearchQueries = append(policy.SearchQueries, value)
			}
			continue
		}
		key, value, ok := strings.Cut(line, ":")
		if !ok {
			return repoPolicy{}, fmt.Errorf("bad policy line: %q", rawLine)
		}
		value = strings.TrimSpace(strings.Trim(value, `"`))
		switch strings.TrimSpace(key) {
		case "id":
			policy.ID = value
		case "upstream_repo":
			policy.UpstreamRepo = value
		case "fork_repo":
			policy.ForkRepo = value
		case "fork_remote":
			policy.ForkRemote = value
		case "default_target":
			policy.DefaultTarget = value
		case "default_base":
			policy.DefaultBase = value
		case "branch_prefix":
			policy.BranchPrefix = value
		case "draft_pr_required":
			policy.DraftPRRequired = parseBool(value)
		case "issue_comments_allowed":
			policy.IssueComments = parseBool(value)
		case "pr_comments_allowed":
			policy.PRComments = parseBool(value)
		case "max_files_changed":
			n, _ := strconv.Atoi(value)
			policy.MaxFilesChanged = n
		}
	}
	if policy.UpstreamRepo == "" {
		return repoPolicy{}, fmt.Errorf("upstream_repo is required")
	}
	if len(policy.AllowedTargets) == 0 && policy.DefaultTarget != "" {
		policy.AllowedTargets = []string{policy.DefaultTarget}
	}
	return policy, nil
}

func parseBool(value string) bool {
	switch strings.ToLower(strings.TrimSpace(value)) {
	case "true", "yes", "1", "on":
		return true
	default:
		return false
	}
}

func validateInputFilePath(runsRoot, inputFile string) (string, error) {
	if strings.Contains(inputFile, "\x00") {
		return "", validationError{code: "bad_input_file", message: "input-file must not contain NUL"}
	}
	path := inputFile
	if !filepath.IsAbs(path) {
		path = filepath.Join(runsRoot, path)
	}
	path = filepath.Clean(path)
	root := filepath.Clean(runsRoot)
	if !isUnder(path, root) {
		return "", validationError{code: "input_file_outside_runs_root", message: "input-file must be under runs-root", details: map[string]any{"path": path, "runs_root": root}}
	}
	return path, nil
}

func validateTarget(labRoot, selector string, policy repoPolicy) (string, error) {
	if selector == "" || strings.Contains(selector, "\x00") || strings.Contains(selector, "..") {
		return "", validationError{code: "bad_target", message: "target is empty, contains NUL, or contains path traversal", details: map[string]any{"target": selector}}
	}
	cleanSelector := filepath.Clean(selector)
	var candidate string
	if filepath.IsAbs(cleanSelector) {
		candidate = cleanSelector
	} else {
		candidate = filepath.Join(labRoot, cleanSelector)
	}
	resolved, err := filepath.EvalSymlinks(candidate)
	if err != nil {
		return "", preflightError{code: "target_not_found", message: err.Error(), details: map[string]any{"target": selector}}
	}
	resolved = filepath.Clean(resolved)
	for _, allowed := range policy.AllowedTargets {
		allowedPath := filepath.Join(labRoot, filepath.Clean(allowed))
		allowedResolved, err := filepath.EvalSymlinks(allowedPath)
		if err != nil {
			continue
		}
		if isUnder(resolved, filepath.Clean(allowedResolved)) {
			return resolved, nil
		}
	}
	return "", validationError{code: "target_not_allowed", message: "target is not allowed by repo policy", details: map[string]any{"target": selector, "policy": policy.ID}}
}

func commandForPhase(cfg config, input phaseInput, inputText string, policy repoPolicy, targetPath string) (string, []string, string) {
	prompt := buildPrompt(cfg, input, inputText, policy, targetPath)
	switch cfg.Phase {
	case "search_candidates":
		query := input.SearchQuery
		if query == "" && len(policy.SearchQueries) > 0 {
			query = policy.SearchQueries[0]
		}
		return "gh", []string{"search", "issues", query, "--limit", strconv.Itoa(cfg.MaxCandidates), "--json", "number,title,url,repository,labels,assignees,updatedAt,state,comments"}, prompt
	case "repo_preflight":
		return "git", []string{"status", "--short", "--branch"}, prompt
	case "claude_review", "gemini_review", "final_review":
		return "gemini", geminiArgs(cfg, prompt), prompt
	case "branch_prepare":
		return "git", []string{"checkout", "-B", input.BranchName}, prompt
	case "validate":
		return "git", []string{"diff", "--check"}, prompt
	case "push_branch":
		branch := input.BranchName
		if branch == "" {
			branch = currentBranchFallback()
		}
		return "git", []string{"push", policy.ForkRemote, "HEAD:" + branch}, prompt
	case "create_draft_pr":
		body := filepath.Join(cfg.RunsRoot, cfg.RunID, "artifacts", "pr_package.md")
		title := input.Title
		if title == "" {
			title = "OSS contribution from " + cfg.RunID
		}
		head := headRef(policy, input.BranchName)
		args := []string{"pr", "create", "--repo", policy.UpstreamRepo, "--base", input.BaseBranch, "--head", head, "--title", title, "--body-file", body}
		if policy.DraftPRRequired {
			args = append(args, "--draft")
		}
		return "gh", args, prompt
	case "ci_monitor":
		if input.PRURL != "" {
			return "gh", []string{"pr", "checks", input.PRURL, "--repo", policy.UpstreamRepo, "--json", "name,state,link,description,startedAt,completedAt"}, prompt
		}
		return "gh", []string{"pr", "list", "--repo", policy.UpstreamRepo, "--head", input.BranchName, "--json", "url,number,title,headRefName,statusCheckRollup"}, prompt
	case "post_comment", "nudge_followup":
		body := filepath.Join(cfg.RunsRoot, cfg.RunID, "artifacts", cfg.Phase+".md")
		if input.PRURL != "" || input.PRNumber > 0 {
			target := input.PRURL
			if target == "" {
				target = strconv.Itoa(input.PRNumber)
			}
			return "gh", []string{"pr", "comment", target, "--repo", policy.UpstreamRepo, "--body-file", body}, prompt
		}
		target := input.IssueURL
		if target == "" && input.IssueNumber > 0 {
			target = strconv.Itoa(input.IssueNumber)
		}
		return "gh", []string{"issue", "comment", target, "--repo", policy.UpstreamRepo, "--body-file", body}, prompt
	case "rerun_ci":
		return "gh", []string{"run", "rerun", input.CIRunID, "--repo", policy.UpstreamRepo}, prompt
	default:
		args := []string{"exec", "--sandbox", sandboxForPhase(cfg.Phase), "-C", targetPath, prompt}
		return "codex", args, prompt
	}
}

func geminiArgs(cfg config, prompt string) []string {
	args := []string{}
	if runDir := geminiRunDir(cfg); runDir != "" {
		args = append(args, "--include-directories", runDir)
	}
	if model := strings.TrimSpace(os.Getenv("MAMUT_GEMINI_MODEL")); model != "" {
		args = append(args, "-m", model)
	}
	return append(args, "-p", prompt)
}

func geminiRunDir(cfg config) string {
	if cfg.RunsRoot == "" || cfg.RunID == "" {
		return ""
	}
	return filepath.Join(cfg.RunsRoot, cfg.RunID)
}

func sandboxForPhase(phase string) string {
	if phase == "implement" {
		return "workspace-write"
	}
	return "read-only"
}

func headRef(policy repoPolicy, branch string) string {
	if policy.ForkRepo == "" || branch == "" {
		return branch
	}
	owner, _, ok := strings.Cut(policy.ForkRepo, "/")
	if !ok {
		return branch
	}
	return owner + ":" + branch
}

func currentBranchFallback() string {
	return "HEAD"
}

func buildPrompt(cfg config, input phaseInput, inputText string, policy repoPolicy, targetPath string) string {
	var b strings.Builder
	fmt.Fprintf(&b, "# OSS contribution phase: %s\n\n", cfg.Phase)
	fmt.Fprintf(&b, "Run ID: %s\nRepo policy: %s\nUpstream: %s\nTarget: %s\n\n", cfg.RunID, policy.ID, policy.UpstreamRepo, targetPath)
	if input.IssueURL != "" {
		fmt.Fprintf(&b, "Issue URL: %s\n\n", input.IssueURL)
	}
	if input.PRURL != "" {
		fmt.Fprintf(&b, "PR URL: %s\n\n", input.PRURL)
	}
	if input.SearchQuery != "" {
		fmt.Fprintf(&b, "Search query: %s\n\n", input.SearchQuery)
	}
	if input.Notes != "" {
		fmt.Fprintf(&b, "## Operator notes\n\n%s\n\n", input.Notes)
	}
	if inputText != "" {
		fmt.Fprintf(&b, "## Raw input JSON\n\n```json\n%s\n```\n\n", inputText)
	}
	if priorArtifacts := priorArtifactContext(cfg); priorArtifacts != "" {
		fmt.Fprintf(&b, "## Prior Phase Artifacts\n\n%s\n\n", priorArtifacts)
	}
	fmt.Fprintf(&b, "## Instructions\n\n")
	switch cfg.Phase {
	case "issue_investigate":
		b.WriteString("Investigate the issue locally. Identify repro path, code areas, risks, and whether it is a good contribution candidate. Do not modify files.\n")
	case "plan":
		b.WriteString("Create a decision-complete implementation plan for the selected issue, including validation commands and upstream communication risks.\n")
	case "claude_review", "gemini_review":
		b.WriteString("Review the plan critically. Lead with blockers, then high and medium risks, and keep findings tied to repository evidence. This is a review-only phase: do not implement, create files, modify files, run write commands, or continue into the implementation phase. Stop after the review and an explicit approve/revise recommendation.\n")
	case "plan_refine":
		b.WriteString("Refine the plan using review feedback and produce exact implementation steps.\n")
	case "implement":
		b.WriteString("Implement the approved OSS contribution. Keep changes scoped and report touched files, tests, and risks.\n")
	case "final_review":
		b.WriteString("Review the implementation. Focus on regressions, missing tests, upstream acceptance risks, and unsafe assumptions. This is a review-only phase: do not implement, create files, modify files, run write commands, post comments, push branches, or continue into follow-up work. Stop after the review and an explicit approve/revise recommendation.\n")
	case "ci_investigate":
		b.WriteString("Investigate PR CI status. Distinguish source failures from infrastructure failures and prepare evidence-backed next action.\n")
	case "pr_package":
		b.WriteString("Prepare a concise upstream draft PR package with title, body, validation, risk notes, and issue linkage. Do not submit.\n")
	case "final_report":
		b.WriteString("Summarize the OSS run, artifacts, current upstream state, residual risks, and recommended next actions.\n")
	default:
		b.WriteString("Execute this OSS workflow phase conservatively. Prefer evidence and explicit next actions over broad claims.\n")
	}
	return b.String()
}

func priorArtifactContext(cfg config) string {
	phases := priorArtifactPhases(cfg.Phase)
	if len(phases) == 0 || cfg.RunID == "" || cfg.RunsRoot == "" {
		return ""
	}
	seen := map[string]bool{}
	var parts []string
	for _, phase := range phases {
		if phase == "" || seen[phase] {
			continue
		}
		seen[phase] = true
		artifactPath := phasePaths(config{
			RunID:    cfg.RunID,
			Phase:    phase,
			RunsRoot: cfg.RunsRoot,
		}).artifactPath
		text, err := readTextLimit(artifactPath, 96*1024)
		if err != nil || strings.TrimSpace(text) == "" {
			continue
		}
		parts = append(parts, fmt.Sprintf("### %s (%s)\n\n%s", phase, artifactPath, text))
	}
	if len(parts) == 0 {
		return ""
	}
	return "Use these inlined artifacts as authoritative context. Do not rely on reading run artifact paths from the filesystem.\n\n" + strings.Join(parts, "\n\n")
}

func priorArtifactPhases(phase string) []string {
	switch phase {
	case "claude_review", "gemini_review":
		return []string{"plan"}
	case "plan_refine":
		return []string{"plan", "gemini_review", "claude_review"}
	case "branch_prepare":
		return []string{"plan_refine"}
	case "implement":
		return []string{"plan_refine"}
	case "validate":
		return []string{"implement"}
	case "final_review":
		return []string{"plan_refine", "implement", "validate"}
	case "pr_package":
		return []string{"validate", "final_review"}
	case "final_report":
		return []string{"issue_investigate", "plan", "gemini_review", "claude_review", "plan_refine", "implement", "validate", "final_review", "pr_package"}
	default:
		return nil
	}
}

func runOrDry(cfg config, executable string, argv []string, targetPath, prompt string, input phaseInput, policy repoPolicy) (string, string, int, error) {
	if cfg.DryRun {
		return "dry run: no external command invoked\n", "", 0, nil
	}
	if cfg.Phase == "rerun_ci" && input.CIRunID == "" {
		return "", "", exitValidation, validationError{code: "missing_ci_run_id", message: "rerun_ci requires ci_run_id"}
	}
	if (cfg.Phase == "post_comment" || cfg.Phase == "nudge_followup") && input.PRURL == "" && input.PRNumber == 0 && input.IssueURL == "" && input.IssueNumber == 0 {
		return "", "", exitValidation, validationError{code: "missing_comment_target", message: "comment phases require pr_url/pr_number or issue_url/issue_number"}
	}
	ctx, cancel := context.WithTimeout(context.Background(), time.Duration(cfg.MaxWallclockSecs)*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, executable, argv...)
	if targetPath != "" {
		cmd.Dir = targetPath
	}
	cmd.Env = os.Environ()
	var stdout bytes.Buffer
	var stderr bytes.Buffer
	cmd.Stdout = &stdout
	cmd.Stderr = &stderr
	err := cmd.Run()
	if ctx.Err() == context.DeadlineExceeded {
		return stdout.String(), stderr.String(), exitTimeout, errors.New("phase exceeded wallclock budget")
	}
	if err != nil {
		exitCode := exitUnexpected
		var exitErr *exec.ExitError
		if errors.As(err, &exitErr) {
			exitCode = exitErr.ExitCode()
		}
		return stdout.String(), stderr.String(), exitCode, err
	}
	return stdout.String(), stderr.String(), 0, nil
}

type phaseFilePaths struct {
	runDir       string
	artifactDir  string
	logDir       string
	stateDir     string
	promptDir    string
	githubDir    string
	patchesDir   string
	reportsDir   string
	artifactPath string
	logPath      string
	statePath    string
	promptPath   string
}

func phasePaths(cfg config) phaseFilePaths {
	runDir := filepath.Join(cfg.RunsRoot, cfg.RunID)
	artifactPath := filepath.Join(runDir, "artifacts", cfg.Phase+".md")
	if cfg.Phase == "final_report" {
		artifactPath = filepath.Join(runDir, "reports", "final_report.md")
	}
	return phaseFilePaths{
		runDir:       runDir,
		artifactDir:  filepath.Join(runDir, "artifacts"),
		logDir:       filepath.Join(runDir, "logs"),
		stateDir:     filepath.Join(runDir, "state"),
		promptDir:    filepath.Join(runDir, "prompts"),
		githubDir:    filepath.Join(runDir, "github"),
		patchesDir:   filepath.Join(runDir, "patches"),
		reportsDir:   filepath.Join(runDir, "reports"),
		artifactPath: artifactPath,
		logPath:      filepath.Join(runDir, "logs", cfg.Phase+".log"),
		statePath:    filepath.Join(runDir, "state", cfg.Phase+".json"),
		promptPath:   filepath.Join(runDir, "prompts", cfg.Phase+".md"),
	}
}

func writePhaseFiles(paths phaseFilePaths, result phaseResult, artifactText, stderr, promptText string, input phaseInput, policy repoPolicy) (*artifactRef, *pathRef, *pathRef, error) {
	for _, dir := range []string{paths.artifactDir, paths.logDir, paths.stateDir, paths.promptDir, paths.githubDir, paths.patchesDir, paths.reportsDir} {
		if err := os.MkdirAll(dir, 0o755); err != nil {
			return nil, nil, nil, ioPhaseError{code: "mkdir_failed", message: err.Error()}
		}
	}
	if result.Phase == "pr_package" && strings.TrimSpace(artifactText) == "dry run: no external command invoked" {
		artifactText = draftPRPackage(input, policy)
	}
	if result.Phase == "post_comment" || result.Phase == "nudge_followup" {
		if strings.TrimSpace(artifactText) == "dry run: no external command invoked" {
			artifactText = draftComment(input, result.Phase)
		}
	}
	if err := os.WriteFile(paths.artifactPath, []byte(artifactText), 0o644); err != nil {
		return nil, nil, nil, ioPhaseError{code: "artifact_write_failed", message: err.Error()}
	}
	if err := os.WriteFile(paths.logPath, []byte(redactSecrets(stderr)), 0o644); err != nil {
		return nil, nil, nil, ioPhaseError{code: "log_write_failed", message: err.Error()}
	}
	if err := os.WriteFile(paths.promptPath, []byte(promptText), 0o644); err != nil {
		return nil, nil, nil, ioPhaseError{code: "prompt_write_failed", message: err.Error()}
	}
	hash := sha256.Sum256([]byte(artifactText))
	artifact := &artifactRef{Path: paths.artifactPath, SHA256: hex.EncodeToString(hash[:])}
	logRef := &pathRef{Path: paths.logPath}
	stateRef := &pathRef{Path: paths.statePath}
	return artifact, logRef, stateRef, nil
}

func draftPRPackage(input phaseInput, policy repoPolicy) string {
	title := input.Title
	if title == "" {
		title = "Draft OSS contribution"
	}
	return fmt.Sprintf(`# %s

Fixes: %s

## Summary

- TODO: summarize the scoped change.

## Validation

- TODO: paste local validation commands and results.

## Risk

- Draft PR generated by local OSS Contribution Pipeline.
- Repo policy: %s
`, title, firstNonEmpty(input.IssueURL, "TODO(issue link)"), policy.ID)
}

func draftComment(input phaseInput, phase string) string {
	return fmt.Sprintf(`# %s draft

TODO: replace with evidence-backed upstream comment.

Context:

- issue: %s
- PR: %s
`, phase, firstNonEmpty(input.IssueURL, "n/a"), firstNonEmpty(input.PRURL, "n/a"))
}

func dryRunArtifact(cfg config, input phaseInput, policy repoPolicy, executable string, argv []string, targetPath, prompt string) string {
	return fmt.Sprintf(`# Dry run: %s

Run ID: %s
Policy: %s
Upstream: %s
Target: %s

Executable:

~~~text
%s
~~~

Argv:

~~~json
%s
~~~

Prompt preview:

~~~text
%s
~~~
`, cfg.Phase, cfg.RunID, policy.ID, policy.UpstreamRepo, targetPath, executable, mustJSON(redactArgv(argv)), trimForJSON(prompt))
}

func loadReplay(statePath, artifactPath string) (phaseResult, bool) {
	data, err := os.ReadFile(statePath)
	if err != nil {
		return phaseResult{}, false
	}
	if _, err := os.Stat(artifactPath); err != nil {
		return phaseResult{}, false
	}
	var result phaseResult
	if err := json.Unmarshal(data, &result); err != nil || !result.OK {
		return phaseResult{}, false
	}
	return result, true
}

func writeState(path string, result phaseResult) error {
	data, err := json.MarshalIndent(result, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(path, data, 0o644)
}

func emitJSON(result phaseResult) {
	data, err := json.MarshalIndent(result, "", "  ")
	if err != nil {
		fmt.Fprintf(os.Stderr, "failed to marshal result: %v\n", err)
		os.Exit(exitUnexpected)
	}
	fmt.Println(string(data))
}

func phaseErr(code, message string, details map[string]any) *phaseError {
	return &phaseError{Code: code, Message: message, Details: details}
}

func phaseErrFromError(err error) *phaseError {
	var validation validationError
	if errors.As(err, &validation) {
		return phaseErr(validation.code, validation.message, validation.details)
	}
	var preflight preflightError
	if errors.As(err, &preflight) {
		return phaseErr(preflight.code, preflight.message, preflight.details)
	}
	var ioErr ioPhaseError
	if errors.As(err, &ioErr) {
		return phaseErr(ioErr.code, ioErr.message, nil)
	}
	return phaseErr("unexpected", err.Error(), nil)
}

func exitCodeForError(err error) int {
	var validation validationError
	if errors.As(err, &validation) {
		return exitValidation
	}
	var preflight preflightError
	if errors.As(err, &preflight) {
		return exitPreflight
	}
	var ioErr ioPhaseError
	if errors.As(err, &ioErr) {
		return exitIO
	}
	return exitUnexpected
}

func isUnder(path, root string) bool {
	rel, err := filepath.Rel(root, path)
	return err == nil && (rel == "." || (!strings.HasPrefix(rel, ".."+string(filepath.Separator)) && rel != ".."))
}

func contains(values []string, needle string) bool {
	for _, value := range values {
		if value == needle {
			return true
		}
	}
	return false
}

func firstNonEmpty(values ...string) string {
	for _, value := range values {
		if value != "" {
			return value
		}
	}
	return ""
}

func redactArgv(argv []string) []string {
	out := append([]string(nil), argv...)
	for i, value := range out {
		if filepath.IsAbs(value) && strings.Contains(value, string(filepath.Separator)+"runs"+string(filepath.Separator)) {
			out[i] = "<run_dir>"
			continue
		}
		if strings.Contains(value, "\n") || len(value) > 180 {
			out[i] = "<prompt>"
		}
	}
	return out
}

func readTextLimit(path string, limit int64) (string, error) {
	f, err := os.Open(path)
	if err != nil {
		return "", err
	}
	defer f.Close()
	data, err := io.ReadAll(io.LimitReader(f, limit+1))
	if err != nil {
		return "", err
	}
	if int64(len(data)) > limit {
		data = data[:limit]
	}
	return string(data), nil
}

func redactSecrets(text string) string {
	patterns := []string{"OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GH_TOKEN", "GITHUB_TOKEN"}
	redacted := text
	for _, pattern := range patterns {
		redacted = strings.ReplaceAll(redacted, pattern, "<redacted>")
	}
	return redacted
}

func trimForJSON(text string) string {
	const limit = 4096
	if len(text) <= limit {
		return text
	}
	return text[:limit] + "\n...<truncated>"
}

func mustJSON(value any) string {
	data, err := json.MarshalIndent(value, "", "  ")
	if err != nil {
		return "null"
	}
	return string(data)
}
