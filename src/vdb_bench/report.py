"""Render parsed results as CSV, Markdown and (optionally) PNG plots."""

from __future__ import annotations

import csv
import io
import json
from collections.abc import Iterable
from dataclasses import astuple
from pathlib import Path
from typing import Any

from .parse import Result

_ENV_KEYS = (
    ("server_version", "Server version"),
    ("tls_cipher", "TLS cipher"),
    ("rtt_ms_median", "Client→server RTT median (ms)"),
    ("rtt_ms_p95", "Client→server RTT p95 (ms)"),
    ("client_cpus", "Client CPUs"),
)


def to_csv(results: Iterable[Result]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(Result.columns())
    for r in results:
        writer.writerow(astuple(r))
    return buf.getvalue()


def to_markdown(results: list[Result], env: dict[str, Any] | None = None) -> str:
    lines = ["# Benchmark results", ""]
    if env:
        lines += ["## Environment", "", "| Item | Value |", "|---|---|"]
        lines += [f"| {label} | {env.get(key, '-')} |" for key, label in _ENV_KEYS]
        variables = env.get("variables", {})
        lines += [f"| `{k}` | {v} |" for k, v in sorted(variables.items())]
        lines.append("")
    lines += [
        "## Results",
        "",
        "| Test | Threads | TPS | QPS | Avg lat (ms) | p95 lat (ms) | Max lat (ms) | Errors/s |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results:
        lines.append(
            f"| {r.test} | {r.threads} | {r.tps:,.1f} | {r.qps:,.1f} | {r.lat_avg_ms:.2f} "
            f"| {r.lat_p95_ms:.2f} | {r.lat_max_ms:.2f} | {r.errors_per_sec:.2f} |"
        )
    lines += [
        "",
        "Numbers are only comparable with runs that used the same client host, network path, "
        "TLS setting, dataset size and duration. See docs/methodology.md.",
        "",
    ]
    return "\n".join(lines)


def load_env(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


def plot(results: list[Result], out: Path) -> None:
    """Throughput and p95 latency against threads, one line per test (needs matplotlib)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    tests = sorted({r.test for r in results})
    fig, (ax_tps, ax_lat) = plt.subplots(1, 2, figsize=(11, 4.2), constrained_layout=True)
    markers = ["o", "s", "^", "D", "v"]
    for i, test in enumerate(tests):
        rows = [r for r in results if r.test == test]
        threads = [r.threads for r in rows]
        style = {"marker": markers[i % len(markers)], "linewidth": 2, "label": test}
        ax_tps.plot(threads, [r.tps for r in rows], **style)
        ax_lat.plot(threads, [r.lat_p95_ms for r in rows], **style)
    for ax, title, ylabel in (
        (ax_tps, "Throughput", "transactions / s"),
        (ax_lat, "p95 latency", "ms"),
    ):
        ax.set_title(title, loc="left")
        ax.set_xlabel("threads")
        ax.set_ylabel(ylabel)
        ax.set_xscale("log", base=2)
        ax.grid(True, alpha=0.3)
        ax.spines[["top", "right"]].set_visible(False)
    ax_tps.legend(frameon=False)
    fig.savefig(out, dpi=120)
    plt.close(fig)
