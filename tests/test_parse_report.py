from pathlib import Path

import pytest

from vdb_bench import report
from vdb_bench.cli import main
from vdb_bench.parse import ParseError, Result, parse_dir, parse_file, parse_text

RUN = Path(__file__).parent / "fixtures" / "run1"


def test_parse_file() -> None:
    r = parse_file(RUN / "oltp_read_only.t4.txt")
    assert r == Result(
        test="oltp_read_only",
        threads=4,
        tps=1520.10,
        qps=24321.60,
        lat_avg_ms=2.63,
        lat_p95_ms=3.30,
        lat_max_ms=25.75,
        errors_per_sec=0.0,
        reconnects_per_sec=0.0,
        duration_s=30.0041,
    )


def test_parse_dir_sorted_and_ignores_other_files() -> None:
    results = parse_dir(RUN)
    assert [(r.test, r.threads) for r in results] == [
        ("oltp_point_select", 1),
        ("oltp_point_select", 4),
        ("oltp_read_only", 1),
        ("oltp_read_only", 4),
    ]


def test_incomplete_output_is_rejected() -> None:
    text = (RUN / "oltp_read_only.t1.txt").read_text()
    with pytest.raises(ParseError):
        parse_text(text.split("Latency (ms):")[0], "oltp_read_only")
    with pytest.raises(ParseError):
        parse_text("FATAL: unable to connect to MySQL server", "oltp_read_only")


def test_thread_mismatch(tmp_path: Path) -> None:
    bad = tmp_path / "oltp_read_only.t8.txt"
    bad.write_text((RUN / "oltp_read_only.t1.txt").read_text())
    with pytest.raises(ParseError, match="thread count"):
        parse_file(bad)


def test_empty_dir(tmp_path: Path) -> None:
    with pytest.raises(ParseError):
        parse_dir(tmp_path)


def test_csv() -> None:
    lines = report.to_csv(parse_dir(RUN)).splitlines()
    assert lines[0] == ",".join(Result.columns())
    assert lines[1].startswith("oltp_point_select,1,5012.77,")
    assert len(lines) == 5


def test_markdown_with_env() -> None:
    md = report.to_markdown(parse_dir(RUN), report.load_env(RUN / "env.json"))
    assert "| Server version | 11.4.9-MariaDB |" in md
    assert "| `sync_binlog` | 0 |" in md
    assert "| oltp_point_select | 4 | 17,803.4 | 17,803.4 | 0.22 | 0.31 | 7.45 | 0.03 |" in md


def test_plot(tmp_path: Path) -> None:
    pytest.importorskip("matplotlib")
    out = tmp_path / "plot.png"
    report.plot(parse_dir(RUN), out)
    assert out.read_bytes()[:4] == b"\x89PNG"


def test_cli_report(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    csv, md = tmp_path / "r.csv", tmp_path / "r.md"
    assert main(["report", str(RUN), "--csv", str(csv), "--markdown", str(md)]) == 0
    assert csv.read_text().count("\n") == 5
    assert "# Benchmark results" in capsys.readouterr().out


def test_cli_report_error(tmp_path: Path) -> None:
    assert main(["report", str(tmp_path)]) == 2
