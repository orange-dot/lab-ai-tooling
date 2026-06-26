#!/usr/bin/env bash
set -Eeuo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo_dir="$(cd "${script_dir}/.." && pwd)"
lab_root="$(cd "${repo_dir}/../.." && pwd)"

temporal_bin="${TEMPORAL_BIN:-/tmp/temporal-cli/temporal}"
host="${TEMPORAL_HOST:-127.0.0.1}"
temporal_port="${TEMPORAL_PORT:-7233}"
temporal_ui_port="${TEMPORAL_UI_PORT:-8233}"
gateway_port="${GATEWAY_PORT:-8787}"
namespace="${TEMPORAL_NAMESPACE:-default}"
task_queue="${TEMPORAL_TASK_QUEUE:-mamut-temporal-gateway}"
runs_root="${RUNS_ROOT:-${lab_root}/runs/mamut-lab-temporal}"
gocache="${GOCACHE:-/tmp/go-build-cache}"
temporal_address="${host}:${temporal_port}"
gateway_url="http://${host}:${gateway_port}"
timestamp="$(date -u +%Y%m%dT%H%M%SZ)"
run_prefix="${timestamp}-$$"
db_file="${TEMPORAL_DB_FILE:-/tmp/mamut-temporal-gateway-smoke-${timestamp}.db}"
log_dir="${SMOKE_LOG_DIR:-/tmp/mamut-temporal-gateway-smoke-${timestamp}}"

temporal_pid=""
worker_pid=""
gateway_pid=""

log() {
  printf '[temporal-gateway-smoke] %s\n' "$*"
}

fail() {
  printf '[temporal-gateway-smoke] ERROR: %s\n' "$*" >&2
  exit 1
}

cleanup() {
  set +e
  stop_gateway
  stop_worker
  stop_temporal
}

stop_pid() {
  local pid="$1"
  local name="$2"
  if [[ -n "${pid}" ]] && kill -0 "${pid}" 2>/dev/null; then
    log "stopping ${name} pid=${pid}"
    kill "${pid}" 2>/dev/null || true
    wait "${pid}" 2>/dev/null || true
  fi
}

stop_gateway() {
  stop_pid "${gateway_pid}" "gateway"
  gateway_pid=""
}

stop_worker() {
  stop_pid "${worker_pid}" "worker"
  worker_pid=""
}

stop_temporal() {
  stop_pid "${temporal_pid}" "temporal"
  temporal_pid=""
}

require_tool() {
  command -v "$1" >/dev/null 2>&1 || fail "$1 is required"
}

require_file() {
  [[ -x "$1" ]] || fail "$1 is missing or not executable"
}

wait_for_temporal() {
  local deadline=$((SECONDS + 45))
  while (( SECONDS < deadline )); do
    if "${temporal_bin}" workflow list --address "${temporal_address}" --namespace "${namespace}" --limit 1 >/dev/null 2>&1; then
      return 0
    fi
    sleep 1
  done
  fail "Temporal did not become ready on ${temporal_address}; see ${log_dir}/temporal.log"
}

wait_for_gateway() {
  local deadline=$((SECONDS + 20))
  while (( SECONDS < deadline )); do
    if curl -fsS --max-time 2 "${gateway_url}/runs/not-a-valid-run-id" >/dev/null 2>&1; then
      return 0
    fi
    if curl -sS --max-time 2 "${gateway_url}/runs/not-a-valid-run-id" >/dev/null 2>&1; then
      return 0
    fi
    sleep 1
  done
  fail "gateway did not become ready on ${gateway_url}; see ${log_dir}/gateway.log"
}

start_temporal() {
  mkdir -p "${log_dir}"
  rm -f "${db_file}"
  log "starting Temporal dev server on ${temporal_address}"
  "${temporal_bin}" server start-dev \
    --ip "${host}" \
    --port "${temporal_port}" \
    --ui-port "${temporal_ui_port}" \
    --db-filename "${db_file}" \
    --log-level warn >"${log_dir}/temporal.log" 2>&1 &
  temporal_pid=$!
  wait_for_temporal
}

start_worker() {
  log "starting worker"
  "${repo_dir}/bin/mamut-temporal-gateway" \
    --mode worker \
    --temporal-address "${temporal_address}" \
    --namespace "${namespace}" \
    --task-queue "${task_queue}" \
    --runs-root "${runs_root}" \
    --lab-root "${lab_root}" \
    --oss-contrib-phase-bin "${repo_dir}/bin/oss-contrib-phase" >"${log_dir}/worker.log" 2>&1 &
  worker_pid=$!
}

start_gateway() {
  log "starting gateway on ${gateway_url}"
  "${repo_dir}/bin/mamut-temporal-gateway" \
    --mode server \
    --connect-temporal \
    --listen "${host}:${gateway_port}" \
    --temporal-address "${temporal_address}" \
    --namespace "${namespace}" \
    --task-queue "${task_queue}" \
    --runs-root "${runs_root}" \
    --lab-root "${lab_root}" \
    --oss-contrib-phase-bin "${repo_dir}/bin/oss-contrib-phase" >"${log_dir}/gateway.log" 2>&1 &
  gateway_pid=$!
  wait_for_gateway
}

start_run() {
  local run_id="$1"
  local intent="$2"
  local payload
  payload="$(jq -nc \
    --arg run_id "${run_id}" \
    --arg intent "${intent}" \
    '{
      schema_version: 1,
      run_id: $run_id,
      run_kind: "oss_contrib",
      target: "workspace/platform/temporal",
      policy: "temporal",
      sandbox: "read-only",
      idea: $intent,
      approval_policy: "human_required",
      capabilities: ["plugin:github", "plugin:go-library"],
      dry_run: true,
      connect_temporal: true
    }')"
  curl -fsS --max-time 20 \
    -X POST "${gateway_url}/runs" \
    -H 'Content-Type: application/json' \
    --data "${payload}"
}

get_status() {
  local run_id="$1"
  curl -fsS --max-time 20 "${gateway_url}/runs/${run_id}"
}

post_approval() {
  local run_id="$1"
  local payload
  payload="$(jq -nc '{
    schema_version: 1,
    state_id: "plan_approval_wait",
    decision: "approve",
    note: "scripted restart smoke approval",
    return_to: "plan"
  }')"
  curl -fsS --max-time 20 \
    -X POST "${gateway_url}/runs/${run_id}/signals/approval" \
    -H 'Content-Type: application/json' \
    --data "${payload}" >/dev/null
}

post_cancel() {
  local run_id="$1"
  curl -fsS --max-time 20 \
    -X POST "${gateway_url}/runs/${run_id}/cancel" >/dev/null
}

poll_gateway_status() {
  local run_id="$1"
  local want="$2"
  local deadline=$((SECONDS + 60))
  local status_json status
  while (( SECONDS < deadline )); do
    status_json="$(get_status "${run_id}")"
    status="$(jq -r '.status' <<<"${status_json}")"
    if [[ "${status}" == "${want}" ]]; then
      printf '%s\n' "${status_json}"
      return 0
    fi
    sleep 2
  done
  fail "run ${run_id} did not reach status ${want}; last status=${status}"
}

describe_workflow() {
  local workflow_id="$1"
  "${temporal_bin}" workflow describe \
    --address "${temporal_address}" \
    --namespace "${namespace}" \
    --workflow-id "${workflow_id}"
}

assert_artifacts() {
  local status_json="$1"
  local label="$2"
  local min_count="$3"
  shift 3
  local count
  count="$(jq '.artifacts | length' <<<"${status_json}")"
  [[ "${count}" -ge "${min_count}" ]] || fail "${label}: artifact count ${count}, want at least ${min_count}"
  for needle in "$@"; do
    jq -e --arg needle "${needle}" '.artifacts | any(.path | contains($needle))' <<<"${status_json}" >/dev/null \
      || fail "${label}: missing artifact containing ${needle}"
  done
}

assert_no_artifacts() {
  local status_json="$1"
  local label="$2"
  shift 2
  for needle in "$@"; do
    jq -e --arg needle "${needle}" '.artifacts | any(.path | contains($needle)) | not' <<<"${status_json}" >/dev/null \
      || fail "${label}: unexpected artifact containing ${needle}"
  done
}

run_restart_smoke() {
  local run_id="${run_prefix}-restart"
  log "restart smoke run_id=${run_id}"
  local started waiting restarted completed workflow_id restarted_workflow_id describe
  started="$(start_run "${run_id}" "scripted restart smoke")"
  workflow_id="$(jq -r '.temporal.workflow_id' <<<"${started}")"
  [[ "${workflow_id}" == "mamut-oss-contrib-${run_id}" ]] || fail "unexpected workflow_id: ${workflow_id}"

  waiting="$(poll_gateway_status "${run_id}" "waiting_approval")"
  assert_artifacts "${waiting}" "restart pre-approval" 10 gateway-start repo_preflight issue_investigate plan

  stop_gateway
  start_gateway
  restarted="$(get_status "${run_id}")"
  restarted_workflow_id="$(jq -r '.temporal.workflow_id' <<<"${restarted}")"
  [[ "${restarted_workflow_id}" == "${workflow_id}" ]] || fail "workflow_id changed after gateway restart"
  [[ "$(jq -r '.status' <<<"${restarted}")" == "waiting_approval" ]] || fail "status changed after gateway restart"

  post_approval "${run_id}"
  completed="$(poll_gateway_status "${run_id}" "completed")"
  assert_artifacts "${completed}" "restart completed" 16 gateway-start repo_preflight issue_investigate plan validate final_report
  describe="$(describe_workflow "${workflow_id}")"
  grep -q 'Status          COMPLETED' <<<"${describe}" || fail "Temporal did not report COMPLETED for ${workflow_id}"
  log "restart smoke ok workflow_id=${workflow_id} artifacts=$(jq '.artifacts | length' <<<"${completed}")"
}

run_cancel_smoke() {
  local run_id="${run_prefix}-cancel"
  log "cancel smoke run_id=${run_id}"
  local started waiting cancelled workflow_id describe
  started="$(start_run "${run_id}" "scripted cancel smoke")"
  workflow_id="$(jq -r '.temporal.workflow_id' <<<"${started}")"
  waiting="$(poll_gateway_status "${run_id}" "waiting_approval")"
  assert_artifacts "${waiting}" "cancel pre-approval" 10 gateway-start repo_preflight issue_investigate plan
  post_cancel "${run_id}"
  cancelled="$(poll_gateway_status "${run_id}" "cancel_requested")"
  assert_no_artifacts "${cancelled}" "cancel completed" validate final_report
  describe="$(describe_workflow "${workflow_id}")"
  grep -q 'Status          COMPLETED' <<<"${describe}" || fail "Temporal did not report COMPLETED for graceful cancel ${workflow_id}"
  grep -q 'cancel_requested' <<<"${describe}" || fail "Temporal result did not contain cancel_requested for ${workflow_id}"
  log "cancel smoke ok workflow_id=${workflow_id} gateway_status=$(jq -r '.status' <<<"${cancelled}")"
}

main() {
  trap cleanup EXIT
  require_tool curl
  require_tool jq
  require_file "${temporal_bin}"

  if [[ "${SKIP_BUILD:-0}" != "1" ]]; then
    log "building runner binaries"
    (cd "${repo_dir}" && GOCACHE="${gocache}" make build >/dev/null)
  fi

  start_temporal
  start_worker
  start_gateway
  run_restart_smoke
  run_cancel_smoke
  log "all smoke checks passed; logs=${log_dir}"
}

main "$@"
