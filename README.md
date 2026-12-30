<p align="center"><img src="docs/presentation/images/banner-en.png" alt="Sysbench harness for managed MariaDB: Repeatable sysbench runs for a MariaDB service, with the environment recorded next to the results"></p>

# Sysbench harness for managed MariaDB

**English** · [Tiếng Việt](README.vi.md)

A small harness for measuring a MariaDB service, for example HiTechCloud vDB MariaDB, with [sysbench](https://github.com/akopytov/sysbench). It runs three workloads at several thread counts, records server settings and round-trip time, and turns the raw output into tables and a plot. **This repository publishes no benchmark numbers for vDB MariaDB or any other service**: run it on your own plan and workload.

> Independent project by HiTechCloud. Not an official product of, and not endorsed by, the MariaDB Foundation or MariaDB plc. MariaDB is a trademark of MariaDB plc / MariaDB Foundation.

**Showcase**: [features, flow, components](docs/presentation/SHOWCASE.md) · **Overview deck**: [PowerPoint](docs/presentation/vdb-mariadb-benchmark-en.pptx), [PDF](docs/presentation/vdb-mariadb-benchmark-en.pdf)

<p align="center"><img src="docs/presentation/images/features-en.png" alt="What one run gives you: Three OLTP workloads; Environment capture; Report and plot; Written method"></p>

## How it works

<p align="center"><img src="docs/presentation/images/flow-en.png" alt="Prepare → Warm up → Measure → Capture → Report"></p>

## What it does

* `bench/sysbench-run.sh`: prepare, warm-up, then `oltp_point_select`, `oltp_read_only`
  and `oltp_read_write` at several thread counts; one raw output file per run.
* `vdb-bench env`: records server version, durability/memory variables, TLS cipher and
  client→server round-trip time to `env.json`.
* `vdb-bench report`: parses the raw outputs into `results.csv`, `results.md` and an
  optional PNG plot (throughput and p95 latency against threads).
* [docs/methodology.md](docs/methodology.md): how to compare managed databases fairly.

**This repository publishes no benchmark numbers for vDB MariaDB or any other service.**
Run it against your own plan and workload.

## Usage

```sh
sudo apt-get install sysbench          # 1.0.20 on Ubuntu/Debian
pip install "vdb-mariadb-benchmark[plot] @ git+https://github.com/hitechcloudvn/vdb-mariadb-benchmark"

# a dedicated database and user on a NON-production service
#   CREATE DATABASE sbtest; GRANT ALL ON sbtest.* TO 'bench'@'%';
export BENCH_HOST=<your-vdb-host> BENCH_PORT=3306 BENCH_USER=bench BENCH_DB=sbtest
export BENCH_PASSWORD='...' BENCH_SSL_CA=$PWD/vdb-ca.pem    # CA from the customer portal

git clone https://github.com/hitechcloudvn/vdb-mariadb-benchmark && cd vdb-mariadb-benchmark
cp "$BENCH_SSL_CA" cacert.pem                                # see "sysbench and TLS"
BENCH_SYSBENCH_OPTS="--mysql-ssl=on" bench/sysbench-run.sh -o results/$(date +%F) \
  -c "1 4 16 64" -d 300 -w 120 --tables 8 --table-size 1000000 --cleanup
vdb-bench report results/$(date +%F) --plot results/$(date +%F)/plot.png
```

Output directory:

| File | Content |
|---|---|
| `run.json` | sysbench version, tests, threads, durations, dataset size, client |
| `env.json` | server version, variables, TLS cipher, RTT median/p95 |
| `<test>.t<threads>.txt` | raw sysbench output of each measured run |
| `warmup.log`, `prepare.log` | not used in the report |
| `results.csv`, `results.md`, `plot.png` | written by `vdb-bench report` |

Options of `sysbench-run.sh`: `bench/sysbench-run.sh --help`. The password is written to a
temporary `0600` sysbench config file, never on the command line.

## Development

[![CI](https://github.com/hitechcloudvn/vdb-mariadb-benchmark/actions/workflows/ci.yml/badge.svg)](https://github.com/hitechcloudvn/vdb-mariadb-benchmark/actions/workflows/ci.yml)

```sh
pip install -e ".[dev,plot]"
ruff check . && ruff format --check . && mypy && pytest
```

CI runs the parser tests and a tiny real benchmark (5 s per point) against MariaDB 10.11,
11.4 and 11.8 containers, then checks the generated report. Those CI numbers measure a
shared GitHub runner and mean nothing.

## License

Apache-2.0, see [LICENSE](LICENSE). sysbench is GPL-2.0 and is installed separately, not
bundled.

## Project documents

[License](LICENSE) · [Notices](NOTICE) · [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Support](SUPPORT.md) · [Changelog](CHANGELOG.md)
