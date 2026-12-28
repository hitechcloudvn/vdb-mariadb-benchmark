"""Command-line interface: ``vdb-bench``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__, envprobe, report
from .parse import ParseError, parse_dir


def cmd_env(args: argparse.Namespace) -> int:
    conn = envprobe.connect_from_env()
    try:
        data = envprobe.capture(conn, args.samples)
    finally:
        conn.close()
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    directory = Path(args.results)
    try:
        results = parse_dir(directory)
    except ParseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    env = report.load_env(directory / "env.json")
    Path(args.csv or directory / "results.csv").write_text(report.to_csv(results), "utf-8")
    markdown = report.to_markdown(results, env)
    Path(args.markdown or directory / "results.md").write_text(markdown, "utf-8")
    if args.plot:
        try:
            report.plot(results, Path(args.plot))
        except ImportError:
            print(
                "error: --plot needs matplotlib (pip install 'vdb-mariadb-benchmark[plot]')",
                file=sys.stderr,
            )
            return 2
    sys.stdout.write(markdown)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vdb-bench", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    e = sub.add_parser("env", help="capture server version, variables, TLS and RTT (BENCH_*)")
    e.add_argument("--out", help="write JSON here as well")
    e.add_argument("--samples", type=int, default=100, help="SELECT 1 round trips")
    e.set_defaults(func=cmd_env)

    r = sub.add_parser("report", help="parse a results directory")
    r.add_argument("results", help="directory written by bench/sysbench-run.sh")
    r.add_argument("--csv", help="CSV path (default: <results>/results.csv)")
    r.add_argument("--markdown", help="Markdown path (default: <results>/results.md)")
    r.add_argument("--plot", help="PNG path (needs matplotlib)")
    r.set_defaults(func=cmd_report)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
