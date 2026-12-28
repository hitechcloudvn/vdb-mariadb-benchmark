# Benchmarking a managed MariaDB fairly

A benchmark number is only meaningful together with how it was produced. This page lists
what to control when you compare a managed database (such as vDB MariaDB) with another
managed service or with a self-hosted server.

## Same conditions on both sides

1. **Same client host and network path.** Run sysbench from a VM in the same region/zone
   as the database, never from a laptop over the internet. Record the RTT
   (`vdb-bench env` measures `SELECT 1` round trips) — a 1 ms difference in RTT dominates
   point-select results at low concurrency.
2. **Client is not the bottleneck.** Watch the client's CPU during the run; if it is above
   ~70 %, use a bigger client or several clients.
3. **Same MariaDB major version** (10.11, 11.4 or 11.8) and the same `sql_mode`, character
   set and collation.
4. **Same durability settings.** `innodb_flush_log_at_trx_commit`, `sync_binlog` and
   binary logging change write throughput by large factors. Managed services usually keep
   them durable (`1`/`1`); compare with a self-hosted server configured the same way.
   `vdb-bench env` records these variables next to the results.
5. **Same TLS setting.** Managed services require TLS; run the self-hosted side with TLS as
   well. Record the cipher (`env.json`).
6. **Same dataset size relative to memory.** State whether the data fits in the buffer
   pool. Use `--tables`/`--table-size` so the dataset is either clearly smaller or
   clearly larger than `innodb_buffer_pool_size`, and say which.
7. **Same plan size.** Compare equal vCPU/RAM and storage class, and say whether HA
   (replica, synchronous commit) was enabled.

## Run discipline

* **Warm-up** before measuring (`-w`, default 120 s): it fills the buffer pool and
  connection caches. Warm-up output is kept in `warmup.log` but not reported.
* **Duration** of at least 300 s per point (`-d`). Short runs hide checkpoints and
  background flushing.
* **Several thread counts** (`-c "1 4 16 64"`): one number at one concurrency says little.
  Stay below the plan's `max_connections` and the per-user connection limit.
* **Repeat** each full run at least three times at different times of day and report the
  median and the spread. Managed services share hardware; a single run can be lucky or
  unlucky.
* **Cool-down** between points (`--cooldown`).
* **Don't benchmark production.** Use a separate service or the sandbox/test environment;
  `prepare` writes and `cleanup` drops `sbtest*` tables.

## What to publish

Publish the whole results directory: `run.json`, `env.json`, every `<test>.t<threads>.txt`,
`results.csv` and `results.md`, plus the plan, region and date. Do not publish a single
"TPS" number without the latency percentiles and errors.

This repository intentionally contains **no benchmark results for vDB MariaDB** or any
other service. Measure your own workload on your own plan.

## sysbench and TLS

sysbench 1.0.20 (the version packaged by most distributions) has only `--mysql-ssl=on`,
which reads `cacert.pem`, `client-cert.pem` and `client-key.pem` from the **current
directory** and does not verify the server certificate. For a benchmark that is
acceptable (the goal is to include the TLS cost), but never reuse that setting in an
application. Example:

```sh
mkdir run && cd run && cp /path/to/vdb-ca.pem cacert.pem
BENCH_SYSBENCH_OPTS="--mysql-ssl=on" ../bench/sysbench-run.sh -o ../results/2026-12-29
```

`vdb-bench env` uses PyMySQL with `BENCH_SSL_CA` and does verify the certificate.

## Limits of synthetic benchmarks

sysbench OLTP measures short primary-key transactions on a uniform dataset. Your
application has other query shapes, hot rows and connection patterns. Treat sysbench as a
sanity check of a plan, then test your own workload (replay or load test) before
deciding.
