package main

import (
	"encoding/json"
	"fmt"
	"os"
	"regexp"
	"strings"
)

var (
	labRootToken     = `([A-Za-z0-9_./-]+|\{\{\$\('Edit Direct Inputs'\)\.item\.json\.labRoot\}\})`
	runsRootToken    = `([A-Za-z0-9_./-]+|\{\{\$\('Edit Direct Inputs'\)\.item\.json\.runsRoot\}\})`
	dryRunExpression = `\{\{\$\('Edit Direct Inputs'\)\.item\.json\.dry_run \? ' --dry-run' : ''\}\}`
	safeShellCommand = regexp.MustCompile(`^=?mamut-codex-phase --run-id [A-Za-z0-9${}._'() -]+ --phase [a-z_]+ --input-file [A-Za-z0-9${}._/'()\- -]+( --lab-root ` + labRootToken + `)?( --runs-root ` + runsRootToken + `)?(( --dry-run)|(` + dryRunExpression + `))?$`)
)

type workflow struct {
	Nodes []node `json:"nodes"`
}

type node struct {
	Name        string         `json:"name"`
	Type        string         `json:"type"`
	TypeVersion float64        `json:"typeVersion"`
	Parameters  map[string]any `json:"parameters"`
}

func main() {
	if len(os.Args) != 2 {
		fmt.Fprintln(os.Stderr, "usage: lint-mamut-workflow <workflow.json>")
		os.Exit(2)
	}
	if err := lintFile(os.Args[1]); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

func lintFile(path string) error {
	data, err := os.ReadFile(path)
	if err != nil {
		return err
	}
	var wf workflow
	if err := json.Unmarshal(data, &wf); err != nil {
		return err
	}
	var findings []string
	for _, node := range wf.Nodes {
		switch node.Type {
		case "n8n-nodes-base.executeCommand":
			findings = append(findings, lintExecuteCommand(node)...)
		case "n8n-nodes-base.code":
			findings = append(findings, lintCodeNode(node)...)
		}
	}
	if len(findings) > 0 {
		return fmt.Errorf("workflow lint failed:\n- %s", strings.Join(findings, "\n- "))
	}
	return nil
}

func lintExecuteCommand(n node) []string {
	var findings []string
	if n.TypeVersion < 2 {
		command, _ := n.Parameters["command"].(string)
		if !safeShellCommand.MatchString(command) && !isSafeOSSCommand(command) && !isSafeCoopCommand(command) {
			findings = append(findings, fmt.Sprintf("%s: v1 shell command is not in a controlled mamut-codex-phase, mamut-coop-step, or oss-contrib-phase form", n.Name))
		}
		forbidden := []string{"idea", "prompt", "target", "sandbox", "profile", "capabilities", "search_query", "comment_body", "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GH_TOKEN", "GITHUB_TOKEN", "notes", "note"}
		for _, token := range forbidden {
			if strings.Contains(command, token) {
				findings = append(findings, fmt.Sprintf("%s: v1 shell command references forbidden operator/security field %q", n.Name, token))
			}
		}
		return findings
	}

	mode, _ := n.Parameters["mode"].(string)
	if mode != "argv" {
		findings = append(findings, fmt.Sprintf("%s: Execute Command v2 must use mode=argv", n.Name))
	}
	executable, _ := n.Parameters["executable"].(string)
	if executable != "mamut-codex-phase" && executable != "mamut-coop-step" && executable != "oss-contrib-phase" {
		findings = append(findings, fmt.Sprintf("%s: executable must be mamut-codex-phase, mamut-coop-step, or oss-contrib-phase", n.Name))
	}
	if _, ok := n.Parameters["arguments"]; !ok {
		findings = append(findings, fmt.Sprintf("%s: argv mode must define arguments", n.Name))
	}
	return findings
}

func isSafeCoopCommand(command string) bool {
	if !strings.HasPrefix(command, "=mamut-coop-step ") && !strings.HasPrefix(command, "mamut-coop-step ") {
		return false
	}
	if strings.Contains(command, ";") || strings.Contains(command, "&&") || strings.Contains(command, "||") || strings.Contains(command, "|") || strings.Contains(command, "`") {
		return false
	}
	required := []string{
		" --action ",
		" --run-id ",
		" --input-file ",
		" --lab-root ",
		" --runs-root ",
	}
	for _, token := range required {
		if !strings.Contains(command, token) {
			return false
		}
	}
	for _, flag := range []string{"--action", "--run-id", "--task-id", "--input-file", "--lab-root", "--runs-root", "--coop-bin", "--max-wallclock-secs"} {
		if strings.Count(command, flag) > 1 {
			return false
		}
	}
	if strings.Contains(command, "--decision") || strings.Contains(command, "--note") || strings.Contains(command, "--return-to") {
		return false
	}
	return true
}

func isSafeOSSCommand(command string) bool {
	if !strings.HasPrefix(command, "=oss-contrib-phase ") && !strings.HasPrefix(command, "oss-contrib-phase ") {
		return false
	}
	if strings.Contains(command, ";") || strings.Contains(command, "&&") || strings.Contains(command, "||") || strings.Contains(command, "|") {
		return false
	}
	required := []string{
		" --run-id ",
		" --phase ",
		" --repo-policy ",
		" --input-file ",
		"$('Edit OSS Inputs').item.json.runId",
		"$('Edit OSS Inputs').item.json.repo_policy",
		"$('Edit OSS Inputs').item.json.inputFile",
	}
	for _, token := range required {
		if !strings.Contains(command, token) {
			return false
		}
	}
	for _, flag := range []string{"--lab-root", "--runs-root", "--approval-token", "--dry-run", "--max-candidates", "--max-wallclock-secs"} {
		if strings.Count(command, flag) > 1 {
			return false
		}
	}
	return true
}

func lintCodeNode(n node) []string {
	body := fmt.Sprint(n.Parameters)
	var findings []string
	for _, token := range []string{"process.env.OPENAI_API_KEY", "process.env.ANTHROPIC_API_KEY", "process.env.GEMINI_API_KEY", "~/.codex", "~/.claude", "~/.gemini"} {
		if strings.Contains(body, token) {
			findings = append(findings, fmt.Sprintf("%s: Code node references forbidden credential/config token %q", n.Name, token))
		}
	}
	return findings
}
