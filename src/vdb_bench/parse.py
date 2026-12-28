"""Parse sysbench 1.0.x text output (oltp_* tests) into structured results."""

from __future__ import annotations

import re
from dataclasses import dataclass, fields
from pathlib import Path

_FILE = re.compile(r"^(?P<test>[a-z_]+)\.t(?P<threads>\d+)\.txt$")
_PATTERNS = {
    "threads": r"Number of threads:\s+(\d+)",
    "transactions": r"transactions:\s+(\d+)\s+\(([\d.]+) per sec\.\)",
    "queries": r"queries:\s+(\d+)\s+\(([\d.]+) per sec\.\)",
    "errors": r"ignored errors:\s+(\d+)\s+\(([\d.]+) per sec\.\)",
    "reconnects": r"reconnects:\s+(\d+)\s+\(([\d.]+) per sec\.\)",
    "total_time": r"total time:\s+([\d.]+)s",
    "lat_min": r"min:\s+([\d.]+)",
    "lat_avg": r"avg:\s+([\d.]+)",
    "lat_max": r"max:\s+([\d.]+)",
    "lat_p95": r"95th percentile:\s+([\d.]+)",
}


class ParseError(ValueError):
    """The text is not a complete sysbench run report."""


@dataclass(frozen=True)
class Result:
    test: str
    threads: int
    tps: float
    qps: float
    lat_avg_ms: float
    lat_p95_ms: float
    lat_max_ms: float
    errors_per_sec: float
    reconnects_per_sec: float
    duration_s: float

    @classmethod
    def columns(cls) -> list[str]:
        return [f.name for f in fields(cls)]


def _find(name: str, text: str) -> re.Match[str]:
    m = re.search(_PATTERNS[name], text)
    if not m:
        raise ParseError(f"missing '{name}' in sysbench output")
    return m


def parse_text(text: str, test: str) -> Result:
    """Parse the final report of one ``sysbench <test> run``."""
    latency = text[text.find("Latency (ms):") :] if "Latency (ms):" in text else ""
    if not latency:
        raise ParseError("missing 'Latency (ms)' section")
    return Result(
        test=test,
        threads=int(_find("threads", text).group(1)),
        tps=float(_find("transactions", text).group(2)),
        qps=float(_find("queries", text).group(2)),
        lat_avg_ms=float(_find("lat_avg", latency).group(1)),
        lat_p95_ms=float(_find("lat_p95", latency).group(1)),
        lat_max_ms=float(_find("lat_max", latency).group(1)),
        errors_per_sec=float(_find("errors", text).group(2)),
        reconnects_per_sec=float(_find("reconnects", text).group(2)),
        duration_s=float(_find("total_time", text).group(1)),
    )


def parse_file(path: Path) -> Result:
    """Parse ``<test>.t<threads>.txt`` written by bench/sysbench-run.sh."""
    m = _FILE.match(path.name)
    if not m:
        raise ParseError(f"unexpected file name: {path.name}")
    result = parse_text(path.read_text(encoding="utf-8", errors="replace"), m.group("test"))
    if result.threads != int(m.group("threads")):
        raise ParseError(f"{path.name}: file name and report disagree on thread count")
    return result


def parse_dir(directory: Path) -> list[Result]:
    """Parse every run file of a results directory, sorted by test then threads."""
    results = [parse_file(p) for p in directory.iterdir() if _FILE.match(p.name)]
    if not results:
        raise ParseError(f"no '<test>.t<threads>.txt' files in {directory}")
    return sorted(results, key=lambda r: (r.test, r.threads))
