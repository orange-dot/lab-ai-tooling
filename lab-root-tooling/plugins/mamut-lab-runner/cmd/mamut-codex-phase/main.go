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
		"architect":     true,
		"claude_review": true,
		"gemini_review": true,
		"plan_refine":   true,
		"implement":     true,
		"claude_final":  true,
		"gemini_final":  true,
		"final_report":  true,
	}
	nextPhase = map[string]string{
		"architect":     "gemini_review",
		"claude_review": "plan_refine",
		"gemini_review": "plan_refine",
		"plan_refine":   "implement",
		"implement":     "gemini_final",
		"claude_final":  "final_report",
		"gemini_final":  "final_report",
	}
)

type config struct {
	RunID            string
	Phase            string
	Target           string
	Sandbox          string
	Profile          string
	Capabilities     []string
	MaxTurns         int
	MaxTokens        int
	MaxWallclockSecs int
	InputFile        string
	RunsRoot         string
	LabRoot          string
	DryRun           bool
	ShowVersion      bool
}

type phaseInput struct {
	Target           string
	Sandbox          string
	ImplementSandbox string
	Profile          string
	Capabilities     []string
	Idea             string
	Prompt           string
	DryRun           bool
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
	SchemaVersion   int          `json:"schema_version"`
	OK              bool         `json:"ok"`
	Replay          bool         `json:"replay"`
	RunID           string       `json:"run_id"`
	Phase           string       `json:"phase"`
	StartedAt       string       `json:"started_at"`
	EndedAt         string       `json:"ended_at"`
	DurationMS      int64        `json:"duration_ms"`
	Executable      string       `json:"executable"`
	ArgvRedacted    []string     `json:"argv_redacted"`
	ExitCode        int          `json:"exit_code"`
	Model           string       `json:"model"`
	TokensIn        int          `json:"tokens_in"`
	TokensOut       int          `json:"tokens_out"`
	CostUSDEstimate float64      `json:"cost_usd_estimate"`
	Artifact        *artifactRef `json:"artifact"`
	Log             *pathRef     `json:"log"`
	StateFragment   *pathRef     `json:"state_fragment"`
	NextPhaseHint   string       `json:"next_phase_hint"`
	Error           *phaseError  `json:"error"`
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
		Sandbox:          "",
		Profile:          "",
		MaxTurns:         1,
		MaxWallclockSecs: 600,
		RunsRoot:         "/mamut-lab/runs/mamut-lab-n8n",
		LabRoot:          "/mamut-lab",
	}

	fs := flag.NewFlagSet("mamut-codex-phase", flag.ContinueOnError)
	fs.SetOutput(io.Discard)
	fs.StringVar(&cfg.RunID, "run-id", "", "run id")
	fs.StringVar(&cfg.Phase, "phase", "", "phase")
	fs.StringVar(&cfg.Target, "target", "", "target selector")
	fs.StringVar(&cfg.Sandbox, "sandbox", "", "sandbox mode")
	fs.StringVar(&cfg.Profile, "profile", "", "profile name")
	capabilitiesCSV := fs.String("capabilities", "", "comma-separated capabilities")
	fs.IntVar(&cfg.MaxTurns, "max-turns", 1, "max review turns")
	fs.IntVar(&cfg.MaxTokens, "max-tokens", 0, "max tokens")
	fs.IntVar(&cfg.MaxWallclockSecs, "max-wallclock-secs", 600, "max wallclock seconds")
	fs.StringVar(&cfg.InputFile, "input-file", "", "phase input JSON")
	fs.StringVar(&cfg.RunsRoot, "runs-root", cfg.RunsRoot, "runs root")
	fs.StringVar(&cfg.LabRoot, "lab-root", cfg.LabRoot, "lab root")
	fs.BoolVar(&cfg.DryRun, "dry-run", false, "dry run")
	fs.BoolVar(&cfg.ShowVersion, "version", false, "print version")
	if err := fs.Parse(args); err != nil {
		cfg.Phase = "__flag_error__"
	}
	cfg.Capabilities = parseCSV(*capabilitiesCSV)
	return cfg
}

func printVersion() {
	codexPath, _ := exec.LookPath("codex")
	geminiPath, _ := exec.LookPath("gemini")
	fmt.Printf("mamut-codex-phase %s\ncodex=%s\ngemini=%s\n", binaryVersion, codexPath, geminiPath)
}

func executePhase(cfg config) (phaseResult, int) {
	start := time.Now().UTC()
	result := phaseResult{
		SchemaVersion: schemaVersion,
		OK:            false,
		Replay:        false,
		RunID:         cfg.RunID,
		Phase:         cfg.Phase,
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
	if cfg.Profile == "" {
		cfg.Profile = "mamut_codex"
	}
	result.RunID = cfg.RunID
	result.Phase = cfg.Phase
	result.NextPhaseHint = nextPhase[cfg.Phase]

	if err := validateConfig(cfg); err != nil {
		result.Error = phaseErrFromError(err)
		return finish(exitCodeForError(err))
	}
	if err := validateProfile(cfg.LabRoot, cfg.Profile); err != nil {
		result.Error = phaseErrFromError(err)
		return finish(exitCodeForError(err))
	}

	paths := phasePaths(cfg)
	if replay, ok := loadReplay(paths.statePath, paths.artifactPath); ok {
		replay.Replay = true
		return replay, 0
	}

	targetPath, targetKind, err := validateTarget(cfg.LabRoot, cfg.Target, cfg.Sandbox)
	if err != nil {
		result.Error = phaseErrFromError(err)
		return finish(exitCodeForError(err))
	}

	var lockRelease func()
	if cfg.Sandbox == "workspace-write" {
		lockRelease, err = acquireTargetLock(cfg.RunsRoot, targetPath, cfg.RunID, cfg.Phase, cfg.MaxWallclockSecs)
		if err != nil {
			result.Error = phaseErrFromError(err)
			return finish(exitCodeForError(err))
		}
		defer lockRelease()
	}

	capabilityText, err := resolveCapabilities(cfg.LabRoot, cfg.Capabilities)
	if err != nil {
		result.Error = phaseErrFromError(err)
		return finish(exitCodeForError(err))
	}

	model := modelForPhase(cfg.Phase)
	executable, argv, promptText := commandForPhase(cfg, targetPath, input, inputText, capabilityText, model)
	result.Executable = executable
	result.Model = model
	result.ArgvRedacted = redactArgv(argv, cfg.Phase)

	if !cfg.DryRun {
		if _, err := exec.LookPath(executable); err != nil {
			result.Error = phaseErr("missing_executable", fmt.Sprintf("%s is not in PATH", executable), map[string]any{"executable": executable})
			return finish(exitPreflight)
		}
	}

	output, stderr, exitCode, runErr := runOrDry(cfg, executable, argv, targetPath, promptText)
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
		artifactText = dryRunArtifact(cfg, executable, argv, targetPath, promptText, targetKind)
	}

	artifact, logRef, stateRef, err := writePhaseFiles(paths, result, artifactText, stderr, promptText)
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
		code := 0
		result, code = finish(code)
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
	var raw map[string]any
	if err := json.Unmarshal(data, &raw); err != nil {
		var rows []map[string]any
		if listErr := json.Unmarshal(data, &rows); listErr != nil {
			return phaseInput{}, err
		}
		if len(rows) != 1 {
			return phaseInput{}, fmt.Errorf("input JSON array must contain exactly one object")
		}
		raw = rows[0]
	}
	input := phaseInput{
		Target:           getString(raw, "target"),
		Sandbox:          getString(raw, "sandbox"),
		ImplementSandbox: getString(raw, "implementSandbox"),
		Profile:          getString(raw, "profile"),
		Capabilities:     getStringList(raw, "capabilities"),
		Idea:             getString(raw, "idea"),
		Prompt:           getString(raw, "prompt"),
		DryRun:           getBool(raw, "dry_run") || getBool(raw, "dryRun"),
	}
	return input, nil
}

func mergeInput(cfg config, input phaseInput) config {
	if cfg.Target == "" {
		cfg.Target = input.Target
	}
	if cfg.Sandbox == "" {
		if cfg.Phase == "implement" && input.ImplementSandbox != "" {
			cfg.Sandbox = input.ImplementSandbox
		} else {
			cfg.Sandbox = input.Sandbox
		}
	}
	if cfg.Profile == "" {
		cfg.Profile = input.Profile
	}
	if len(cfg.Capabilities) == 0 {
		cfg.Capabilities = input.Capabilities
	}
	if input.DryRun {
		cfg.DryRun = true
	}
	return cfg
}

func validateConfig(cfg config) error {
	if !runIDPattern.MatchString(cfg.RunID) {
		return validationError{code: "bad_run_id", message: "run-id must match ^[A-Za-z0-9-]{16,80}$", details: map[string]any{"run_id": cfg.RunID}}
	}
	if !phaseSet[cfg.Phase] {
		return validationError{code: "bad_phase", message: "unknown phase", details: map[string]any{"phase": cfg.Phase}}
	}
	if cfg.Target == "" {
		return validationError{code: "missing_target", message: "target is required"}
	}
	if cfg.Sandbox != "read-only" && cfg.Sandbox != "workspace-write" {
		return validationError{code: "bad_sandbox", message: "sandbox must be read-only or workspace-write", details: map[string]any{"sandbox": cfg.Sandbox}}
	}
	if cfg.Profile == "" {
		cfg.Profile = "mamut_codex"
	}
	if cfg.Profile != "mamut_codex" {
		return validationError{code: "bad_profile", message: "unknown profile", details: map[string]any{"profile": cfg.Profile}}
	}
	if cfg.MaxTurns < 1 || cfg.MaxTurns > 5 {
		return validationError{code: "bad_max_turns", message: "max-turns must be 1..5", details: map[string]any{"max_turns": cfg.MaxTurns}}
	}
	if cfg.MaxWallclockSecs < 1 {
		return validationError{code: "bad_max_wallclock_secs", message: "max-wallclock-secs must be positive", details: map[string]any{"max_wallclock_secs": cfg.MaxWallclockSecs}}
	}
	if strings.Contains(cfg.LabRoot, "\x00") || strings.Contains(cfg.RunsRoot, "\x00") {
		return validationError{code: "bad_path", message: "paths must not contain NUL"}
	}
	return nil
}

func validateProfile(labRoot, profile string) error {
	path := filepath.Join(labRoot, "plugins", "mamut-lab-runner", "profiles", profile+".yaml")
	if _, err := os.Stat(path); err != nil {
		return preflightError{code: "missing_profile", message: err.Error(), details: map[string]any{"profile": profile, "path": path}}
	}
	return nil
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

func validateTarget(labRoot, selector, sandbox string) (string, string, error) {
	if selector == "" || strings.Contains(selector, "\x00") {
		return "", "", validationError{code: "bad_target", message: "target is empty or contains NUL"}
	}
	if strings.Contains(selector, "..") {
		return "", "", validationError{code: "outside_allowed_roots", message: "target must not contain path traversal", details: map[string]any{"target": selector}}
	}

	cleanSelector := filepath.Clean(selector)
	var candidate string
	if filepath.IsAbs(cleanSelector) {
		candidate = cleanSelector
	} else {
		candidate = filepath.Join(labRoot, cleanSelector)
	}

	labRoot = filepath.Clean(labRoot)
	workspaceRoot := filepath.Join(labRoot, "workspace")
	forksRoot := filepath.Join(labRoot, "forks")
	resolved, err := filepath.EvalSymlinks(candidate)
	if err != nil {
		return "", "", preflightError{code: "target_not_found", message: err.Error(), details: map[string]any{"target": selector}}
	}
	resolved = filepath.Clean(resolved)

	targetKind := ""
	switch {
	case isUnder(resolved, workspaceRoot):
		targetKind = "workspace"
	case isUnder(resolved, forksRoot):
		targetKind = "forks"
	default:
		return "", "", validationError{code: "outside_allowed_roots", message: "target must resolve under workspace/ or forks/", details: map[string]any{"target": selector, "resolved": resolved}}
	}
	if targetKind == "forks" && sandbox == "workspace-write" {
		return "", "", validationError{code: "forks_write_forbidden", message: "workspace-write is forbidden for forks/ targets", details: map[string]any{"target": selector}}
	}
	return resolved, targetKind, nil
}

func resolveCapabilities(labRoot string, capabilities []string) (string, error) {
	var parts []string
	for _, capability := range capabilities {
		capability = strings.TrimSpace(capability)
		if capability == "" {
			continue
		}
		switch {
		case strings.HasPrefix(capability, "plugin:"):
			name := strings.TrimPrefix(capability, "plugin:")
			if !namePattern.MatchString(name) {
				return "", validationError{code: "bad_capability", message: "bad plugin capability name", details: map[string]any{"capability": capability}}
			}
			path := filepath.Join(labRoot, "plugins", name, "references", "index.md")
			text, err := readTextLimit(path, 64*1024)
			if err != nil {
				return "", preflightError{code: "missing_plugin_reference", message: err.Error(), details: map[string]any{"capability": capability, "path": path}}
			}
			parts = append(parts, fmt.Sprintf("## Capability %s\n\n%s", capability, text))
		case strings.HasPrefix(capability, "plugin_skill:"):
			rest := strings.TrimPrefix(capability, "plugin_skill:")
			fields := strings.Split(rest, ":")
			if len(fields) != 2 || !namePattern.MatchString(fields[0]) || !namePattern.MatchString(fields[1]) {
				return "", validationError{code: "bad_capability", message: "bad plugin_skill capability", details: map[string]any{"capability": capability}}
			}
			path := filepath.Join(labRoot, "plugins", fields[0], "skills", fields[1], "SKILL.md")
			text, err := readTextLimit(path, 64*1024)
			if err != nil {
				return "", preflightError{code: "missing_skill", message: err.Error(), details: map[string]any{"capability": capability, "path": path}}
			}
			parts = append(parts, fmt.Sprintf("## Capability %s\n\n%s", capability, text))
		default:
			return "", validationError{code: "bad_capability", message: "capability must start with plugin: or plugin_skill:", details: map[string]any{"capability": capability}}
		}
	}
	return strings.Join(parts, "\n\n"), nil
}

func commandForPhase(cfg config, targetPath string, input phaseInput, inputText, capabilityText, model string) (string, []string, string) {
	prompt := buildPrompt(cfg, targetPath, input, inputText, capabilityText)
	if isGeminiPhase(cfg.Phase) {
		return "gemini", geminiArgs(cfg, prompt, model), prompt
	}
	args := []string{"exec"}
	if model != "" {
		args = append(args, "-m", model)
	}
	args = append(args, "--sandbox", cfg.Sandbox, "-C", targetPath, prompt)
	return "codex", args, prompt
}

func buildPrompt(cfg config, targetPath string, input phaseInput, inputText, capabilityText string) string {
	var b strings.Builder
	fmt.Fprintf(&b, "# Mamut Codex phase: %s\n\n", cfg.Phase)
	fmt.Fprintf(&b, "Run ID: %s\nTarget: %s\nSandbox: %s\nProfile: %s\n\n", cfg.RunID, targetPath, cfg.Sandbox, cfg.Profile)
	if input.Idea != "" {
		fmt.Fprintf(&b, "## Idea\n\n%s\n\n", input.Idea)
	}
	if input.Prompt != "" {
		fmt.Fprintf(&b, "## Phase Prompt\n\n%s\n\n", input.Prompt)
	}
	if inputText != "" {
		fmt.Fprintf(&b, "## Raw Input JSON\n\n```json\n%s\n```\n\n", inputText)
	}
	if capabilityText != "" {
		fmt.Fprintf(&b, "## Inlined Capabilities\n\n%s\n\n", capabilityText)
	}
	if priorArtifacts := priorArtifactContext(cfg); priorArtifacts != "" {
		fmt.Fprintf(&b, "## Prior Phase Artifacts\n\n%s\n\n", priorArtifacts)
	}
	fmt.Fprintf(&b, "## Instructions\n\n")
	switch cfg.Phase {
	case "architect":
		b.WriteString("Produce an architecture plan with assumptions, risks, and concrete implementation steps.\n")
	case "claude_review", "gemini_review":
		b.WriteString("Review the prior plan critically. Lead with blocking issues, then high and medium risks. This is a review-only phase: do not implement, create files, modify files, run write commands, or continue into the implementation phase. Stop after the review and an explicit approve/revise recommendation.\n")
	case "plan_refine":
		b.WriteString("Refine the plan based on review findings. Produce a decision-complete implementation plan.\n")
	case "implement":
		b.WriteString("Implement the accepted plan in the target workspace. Keep changes scoped and report touched files.\n")
	case "claude_final", "gemini_final":
		b.WriteString("Review the implementation. Focus on regressions, missing tests, and unsafe assumptions. This is a review-only phase: do not implement, create files, modify files, run write commands, or continue into follow-up work. Stop after the review and an explicit approve/revise recommendation.\n")
	case "final_report":
		b.WriteString("Summarize the run, artifacts, residual risks, and suggested follow-up.\n")
	}
	return b.String()
}

func geminiArgs(cfg config, prompt, model string) []string {
	args := []string{}
	if runDir := geminiRunDir(cfg); runDir != "" {
		args = append(args, "--include-directories", runDir)
	}
	if model != "" {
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
		return []string{"architect"}
	case "plan_refine":
		return []string{"architect", "gemini_review", "claude_review"}
	case "implement":
		return []string{"plan_refine"}
	case "claude_final", "gemini_final":
		return []string{"plan_refine", "implement"}
	case "final_report":
		return []string{"architect", "gemini_review", "claude_review", "plan_refine", "implement", "gemini_final", "claude_final"}
	default:
		return nil
	}
}

func runOrDry(cfg config, executable string, argv []string, targetPath, prompt string) (string, string, int, error) {
	if cfg.DryRun {
		return "dry run: no external CLI invoked\n", "", 0, nil
	}
	ctx, cancel := context.WithTimeout(context.Background(), time.Duration(cfg.MaxWallclockSecs)*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, executable, argv...)
	cmd.Dir = targetPath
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
	artifactPath string
	logPath      string
	statePath    string
	promptPath   string
}

func phasePaths(cfg config) phaseFilePaths {
	runDir := filepath.Join(cfg.RunsRoot, cfg.RunID)
	return phaseFilePaths{
		runDir:       runDir,
		artifactDir:  filepath.Join(runDir, "artifacts"),
		logDir:       filepath.Join(runDir, "logs"),
		stateDir:     filepath.Join(runDir, "state"),
		promptDir:    filepath.Join(runDir, "prompts"),
		artifactPath: filepath.Join(runDir, "artifacts", cfg.Phase+".md"),
		logPath:      filepath.Join(runDir, "logs", cfg.Phase+".log"),
		statePath:    filepath.Join(runDir, "state", cfg.Phase+".json"),
		promptPath:   filepath.Join(runDir, "prompts", cfg.Phase+".md"),
	}
}

func writePhaseFiles(paths phaseFilePaths, result phaseResult, artifactText, stderr, prompt string) (*artifactRef, *pathRef, *pathRef, error) {
	for _, dir := range []string{paths.artifactDir, paths.logDir, paths.stateDir, paths.promptDir} {
		if err := os.MkdirAll(dir, 0o755); err != nil {
			return nil, nil, nil, ioPhaseError{code: "mkdir_failed", message: err.Error()}
		}
	}
	if err := os.WriteFile(paths.promptPath, []byte(prompt), 0o644); err != nil {
		return nil, nil, nil, ioPhaseError{code: "prompt_write_failed", message: err.Error()}
	}
	if err := os.WriteFile(paths.artifactPath, []byte(artifactText), 0o644); err != nil {
		return nil, nil, nil, ioPhaseError{code: "artifact_write_failed", message: err.Error()}
	}
	logText := strings.Builder{}
	fmt.Fprintf(&logText, "executable: %s\nargv_redacted: %s\nexit_code: %d\n\n", result.Executable, strings.Join(result.ArgvRedacted, " "), result.ExitCode)
	if stderr != "" {
		fmt.Fprintf(&logText, "stderr:\n%s\n", redactSecrets(stderr))
	}
	if err := os.WriteFile(paths.logPath, []byte(logText.String()), 0o644); err != nil {
		return nil, nil, nil, ioPhaseError{code: "log_write_failed", message: err.Error()}
	}
	sum := sha256.Sum256([]byte(artifactText))
	return &artifactRef{Path: paths.artifactPath, SHA256: hex.EncodeToString(sum[:])}, &pathRef{Path: paths.logPath}, &pathRef{Path: paths.statePath}, nil
}

func writeState(path string, result phaseResult) error {
	data, err := json.MarshalIndent(result, "", "  ")
	if err != nil {
		return err
	}
	return os.WriteFile(path, append(data, '\n'), 0o644)
}

func loadReplay(statePath, artifactPath string) (phaseResult, bool) {
	if _, err := os.Stat(artifactPath); err != nil {
		return phaseResult{}, false
	}
	data, err := os.ReadFile(statePath)
	if err != nil {
		return phaseResult{}, false
	}
	var result phaseResult
	if err := json.Unmarshal(data, &result); err != nil || !result.OK {
		return phaseResult{}, false
	}
	return result, result.SchemaVersion == schemaVersion
}

func acquireTargetLock(runsRoot, targetPath, runID, phase string, maxAgeSecs int) (func(), error) {
	lockDir := filepath.Join(runsRoot, ".locks")
	if err := os.MkdirAll(lockDir, 0o755); err != nil {
		return nil, ioPhaseError{code: "lock_dir_failed", message: err.Error()}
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
	_, _ = fmt.Fprintf(f, "%s %s %s\n", runID, phase, now.Format(time.RFC3339))
	_ = f.Close()
	return func() { _ = os.Remove(lockPath) }, nil
}

func dryRunArtifact(cfg config, executable string, argv []string, targetPath, prompt, targetKind string) string {
	var b strings.Builder
	fmt.Fprintf(&b, "# Dry run: %s\n\n", cfg.Phase)
	fmt.Fprintf(&b, "- run_id: `%s`\n", cfg.RunID)
	fmt.Fprintf(&b, "- target: `%s`\n", targetPath)
	fmt.Fprintf(&b, "- target_kind: `%s`\n", targetKind)
	fmt.Fprintf(&b, "- sandbox: `%s`\n", cfg.Sandbox)
	fmt.Fprintf(&b, "- executable: `%s`\n", executable)
	fmt.Fprintf(&b, "- argv_redacted: `%s`\n\n", strings.Join(redactArgv(argv, cfg.Phase), " "))
	fmt.Fprintf(&b, "## Prompt Preview\n\n%s\n", prompt)
	return b.String()
}

func modelForPhase(phase string) string {
	switch phase {
	case "architect", "plan_refine", "final_report":
		return "gpt-5.4"
	case "implement":
		return "gpt-5.3-codex"
	case "claude_review", "gemini_review", "claude_final", "gemini_final":
		return strings.TrimSpace(os.Getenv("MAMUT_GEMINI_MODEL"))
	default:
		return ""
	}
}

func isGeminiPhase(phase string) bool {
	switch phase {
	case "claude_review", "gemini_review", "claude_final", "gemini_final":
		return true
	default:
		return false
	}
}

func redactArgv(argv []string, phase string) []string {
	out := append([]string(nil), argv...)
	if len(out) > 0 {
		out[len(out)-1] = "<prompt:" + phase + ".md>"
	}
	for i, arg := range out {
		if filepath.IsAbs(arg) && strings.Contains(arg, "/workspace/") {
			out[i] = "<target>"
			continue
		}
		if filepath.IsAbs(arg) && strings.Contains(arg, string(filepath.Separator)+"runs"+string(filepath.Separator)) {
			out[i] = "<run_dir>"
		}
	}
	return out
}

func phaseErr(code, message string, details map[string]any) *phaseError {
	return &phaseError{Code: code, Message: message, Details: details}
}

func phaseErrFromError(err error) *phaseError {
	var ve validationError
	if errors.As(err, &ve) {
		return phaseErr(ve.code, ve.message, ve.details)
	}
	var pe preflightError
	if errors.As(err, &pe) {
		return phaseErr(pe.code, pe.message, pe.details)
	}
	var ie ioPhaseError
	if errors.As(err, &ie) {
		return phaseErr(ie.code, ie.message, nil)
	}
	return phaseErr("unexpected", err.Error(), nil)
}

func exitCodeForError(err error) int {
	var ve validationError
	if errors.As(err, &ve) {
		return exitValidation
	}
	var pe preflightError
	if errors.As(err, &pe) {
		return exitPreflight
	}
	var ie ioPhaseError
	if errors.As(err, &ie) {
		return exitIO
	}
	return exitUnexpected
}

func emitJSON(result phaseResult) {
	data, err := json.MarshalIndent(result, "", "  ")
	if err != nil {
		fmt.Fprintf(os.Stderr, "failed to marshal result: %v\n", err)
		return
	}
	fmt.Println(string(data))
}

func parseCSV(value string) []string {
	if strings.TrimSpace(value) == "" {
		return nil
	}
	fields := strings.Split(value, ",")
	out := make([]string, 0, len(fields))
	for _, field := range fields {
		field = strings.TrimSpace(field)
		if field != "" {
			out = append(out, field)
		}
	}
	return out
}

func getString(raw map[string]any, key string) string {
	if value, ok := raw[key]; ok {
		if s, ok := value.(string); ok {
			return s
		}
	}
	return ""
}

func getBool(raw map[string]any, key string) bool {
	if value, ok := raw[key]; ok {
		if b, ok := value.(bool); ok {
			return b
		}
		if s, ok := value.(string); ok {
			parsed, _ := strconv.ParseBool(s)
			return parsed
		}
	}
	return false
}

func getStringList(raw map[string]any, key string) []string {
	value, ok := raw[key]
	if !ok {
		return nil
	}
	switch typed := value.(type) {
	case string:
		return parseCSV(typed)
	case []any:
		out := make([]string, 0, len(typed))
		for _, item := range typed {
			if s, ok := item.(string); ok && strings.TrimSpace(s) != "" {
				out = append(out, strings.TrimSpace(s))
			}
		}
		return out
	default:
		return nil
	}
}

func isUnder(path, root string) bool {
	path = filepath.Clean(path)
	root = filepath.Clean(root)
	rel, err := filepath.Rel(root, path)
	return err == nil && rel != ".." && !strings.HasPrefix(rel, ".."+string(filepath.Separator))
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

func trimForJSON(value string) string {
	value = strings.TrimSpace(value)
	if len(value) > 4000 {
		return value[:4000] + "...<truncated>"
	}
	return value
}

func redactSecrets(value string) string {
	for _, key := range []string{"OPENAI_API_KEY", "ANTHROPIC_API_KEY", "CODEX_API_KEY", "GEMINI_API_KEY"} {
		secret := os.Getenv(key)
		if secret != "" {
			value = strings.ReplaceAll(value, secret, "<redacted:"+key+">")
		}
	}
	return value
}
