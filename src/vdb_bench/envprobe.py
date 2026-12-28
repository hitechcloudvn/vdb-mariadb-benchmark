"""Capture the benchmark environment: server version, key variables, TLS, network RTT."""

from __future__ import annotations

import os
import platform
import statistics
import time
from datetime import datetime, timezone
from typing import Any

import pymysql

VARIABLES = (
    "version",
    "version_comment",
    "innodb_buffer_pool_size",
    "innodb_log_file_size",
    "innodb_flush_log_at_trx_commit",
    "innodb_flush_method",
    "sync_binlog",
    "log_bin",
    "binlog_format",
    "max_connections",
    "thread_handling",
    "character_set_server",
    "collation_server",
    "transaction_isolation",
    "tx_isolation",
)


def connect_from_env() -> Any:
    ca = os.environ.get("BENCH_SSL_CA")
    return pymysql.connect(
        host=os.environ.get("BENCH_HOST", "127.0.0.1"),
        port=int(os.environ.get("BENCH_PORT", "3306")),
        user=os.environ.get("BENCH_USER", "root"),
        password=os.environ.get("BENCH_PASSWORD", ""),
        ssl={"ca": ca} if ca else None,
        connect_timeout=10,
    )


def measure_rtt(conn: Any, samples: int = 100) -> list[float]:
    """Round trips of ``SELECT 1`` in milliseconds (includes server parse/execute)."""
    timings: list[float] = []
    with conn.cursor() as cur:
        for _ in range(samples):
            start = time.perf_counter()
            cur.execute("SELECT 1")
            cur.fetchall()
            timings.append((time.perf_counter() - start) * 1000)
    return timings


def percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, round(pct / 100 * (len(ordered) - 1))))
    return ordered[index]


def capture(conn: Any, samples: int = 100) -> dict[str, Any]:
    with conn.cursor() as cur:
        placeholders = ", ".join(["%s"] * len(VARIABLES))
        cur.execute(
            f"SELECT VARIABLE_NAME, VARIABLE_VALUE FROM information_schema.GLOBAL_VARIABLES "
            f"WHERE VARIABLE_NAME IN ({placeholders})",
            [v.upper() for v in VARIABLES],
        )
        variables = {str(k).lower(): str(v) for k, v in cur.fetchall()}
        cur.execute("SHOW SESSION STATUS LIKE 'Ssl_cipher'")
        row = cur.fetchone()
    rtt = measure_rtt(conn, samples)
    return {
        "captured_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "server_version": variables.pop("version", "?"),
        "tls_cipher": (row[1] if row and row[1] else "none"),
        "rtt_ms_median": round(statistics.median(rtt), 3),
        "rtt_ms_p95": round(percentile(rtt, 95), 3),
        "client_platform": platform.platform(),
        "client_cpus": os.cpu_count(),
        "variables": variables,
    }
