#!/usr/bin/env bash
# Reproducible sysbench run: environment capture, prepare, warm-up, then each test at each
# thread count, one output file per run (<test>.t<threads>.txt) for `vdb-bench report`.
#
# usage: bench/sysbench-run.sh -o OUTDIR [options]
#   -t "TESTS"       default "oltp_point_select oltp_read_only oltp_read_write"
#   -c "THREADS"     default "1 4 16 64"
#   -d SECONDS       duration of each measured run (default 300)
#   -w SECONDS       warm-up duration, results discarded (default 120)
#   --tables N       default 8          --table-size N   default 100000
#   --cooldown S     pause between runs (default 10)
#   --skip-prepare   reuse existing sbtest tables
#   --cleanup        drop sbtest tables at the end
# Connection (environment only): BENCH_HOST BENCH_PORT BENCH_USER BENCH_PASSWORD
# BENCH_DB (default sbtest, must exist). Extra sysbench options: BENCH_SYSBENCH_OPTS.
set -euo pipefail

out="" tests="oltp_point_select oltp_read_only oltp_read_write" threads="1 4 16 64"
duration=300 warmup=120 tables=8 table_size=100000 cooldown=10 prepare=1 cleanup=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    -o) out="$2"; shift 2 ;;
    -t) tests="$2"; shift 2 ;;
    -c) threads="$2"; shift 2 ;;
    -d) duration="$2"; shift 2 ;;
    -w) warmup="$2"; shift 2 ;;
    --tables) tables="$2"; shift 2 ;;
    --table-size) table_size="$2"; shift 2 ;;
    --cooldown) cooldown="$2"; shift 2 ;;
    --skip-prepare) prepare=0; shift ;;
    --cleanup) cleanup=1; shift ;;
    -h | --help) sed -n '2,17p' "$0"; exit 0 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done
[[ -n "$out" ]] || { echo "usage: sysbench-run.sh -o OUTDIR" >&2; exit 2; }
command -v sysbench >/dev/null || { echo "sysbench not installed" >&2; exit 1; }
mkdir -p "$out"

# Password goes into a private config file, not onto the command line (visible in ps).
cfg="$(mktemp)"
trap 'rm -f "$cfg"' EXIT
chmod 600 "$cfg"
cat >"$cfg" <<CFG
db-driver=mysql
mysql-host=${BENCH_HOST:-127.0.0.1}
mysql-port=${BENCH_PORT:-3306}
mysql-user=${BENCH_USER:-sbtest}
mysql-password=${BENCH_PASSWORD:-}
mysql-db=${BENCH_DB:-sbtest}
tables=${tables}
table-size=${table_size}
CFG

extra=()
if [[ -n "${BENCH_SYSBENCH_OPTS:-}" ]]; then
  read -r -a extra <<<"$BENCH_SYSBENCH_OPTS"
fi
sb() { sysbench --config-file="$cfg" "${extra[@]}" "$@"; }
log() { printf '[%s] %s\n' "$(date -u +%H:%M:%S)" "$*" >&2; }
max_threads="$(tr ' ' '\n' <<<"$threads" | sort -n | tail -1)"

cat >"$out/run.json" <<JSON
{
  "started_at": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "sysbench": "$(sysbench --version)",
  "tests": "${tests}",
  "threads": "${threads}",
  "duration_s": ${duration},
  "warmup_s": ${warmup},
  "tables": ${tables},
  "table_size": ${table_size},
  "client_host": "$(uname -srm)",
  "client_cpus": $(nproc)
}
JSON

if command -v vdb-bench >/dev/null; then
  log "capturing environment"
  vdb-bench env --out "$out/env.json" >/dev/null
else
  log "vdb-bench not installed: skipping environment capture"
fi

if [[ "$prepare" -eq 1 ]]; then
  log "prepare: ${tables} tables x ${table_size} rows"
  sb oltp_read_write cleanup >/dev/null 2>&1 || true
  sb oltp_read_write --threads="$(( tables < 8 ? tables : 8 ))" prepare >"$out/prepare.log"
fi

log "warm-up ${warmup}s (oltp_read_only, ${max_threads} threads)"
sb oltp_read_only --threads="$max_threads" --time="$warmup" run >"$out/warmup.log"

for test in $tests; do
  for t in $threads; do
    log "run ${test} threads=${t} ${duration}s"
    sb "$test" --threads="$t" --time="$duration" --report-interval=10 --histogram=off \
      run >"$out/${test}.t${t}.txt"
    sleep "$cooldown"
  done
done

if [[ "$cleanup" -eq 1 ]]; then
  sb oltp_read_write cleanup >/dev/null
fi
log "done: vdb-bench report ${out}"
