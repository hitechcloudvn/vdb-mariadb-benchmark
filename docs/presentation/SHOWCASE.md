<p align="center"><img src="images/banner-en.png" alt="Sysbench harness for managed MariaDB"></p>

# Sysbench harness for managed MariaDB: showcase

**English** · [Tiếng Việt](SHOWCASE.vi.md) · [Back to README](../../README.md)

Repeatable sysbench runs for a MariaDB service, with the environment recorded next to the results.

Download: [PowerPoint](vdb-mariadb-benchmark-en.pptx) · [PDF](vdb-mariadb-benchmark-en.pdf)

## Numbers without context cannot be compared

| Before | With this project |
| --- | --- |
| A result is a single number in a chat message | CSV, Markdown and an optional plot, with raw sysbench output kept |
| Nobody remembers which settings the server had | env.json stores version, durability and memory variables, TLS and RTT |
| The first run is slower because caches are cold | Warm-up before measuring, then each workload at each thread count |

## What one run gives you

<img src="images/features-en.png" alt="Three OLTP workloads; Environment capture; Report and plot; Written method">

## One benchmark run, step by step

<img src="images/flow-en.png" alt="Prepare → Warm up → Measure → Capture → Report">

## Files and commands

| Part | What it does |
| --- | --- |
| bench/sysbench-run.sh | Prepare, warm-up, measured runs and cleanup |
| vdb-bench env | Records version, variables, TLS cipher and round-trip time |
| vdb-bench report | Parses raw files into results.csv, results.md, plot.png |
| docs/methodology.md | How to plan and compare benchmark runs |

## Run it on a test service

1. Create a sbtest database and a bench user on a non-production service
2. Install sysbench and the Python package with the plot extra
3. Run bench/sysbench-run.sh, then vdb-bench report

```bash
export BENCH_HOST=<your-vdb-host> BENCH_USER=bench
export BENCH_DB=sbtest BENCH_PASSWORD='...'
export BENCH_SSL_CA=$PWD/vdb-ca.pem

cp "$BENCH_SSL_CA" cacert.pem
BENCH_SYSBENCH_OPTS="--mysql-ssl=on" \
  bench/sysbench-run.sh -o results/run1 -c "1 4 16 64" \
  -d 300 -w 120 --tables 8 --table-size 1000000 --cleanup
vdb-bench report results/run1 --plot results/run1/plot.png
```

## Read this before you compare

- **Never on production.** The run creates tables and puts full load on the server
- **CI numbers mean nothing.** CI runs 5 seconds per point on a shared runner only to prove the scripts work
- **sysbench is separate.** It is GPL-2.0, installed by you and not bundled here

## Deck preview

[<img src="images/deck-en.png" alt="Deck preview">](vdb-mariadb-benchmark-en.pdf)
