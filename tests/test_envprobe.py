import os

import pytest

from vdb_bench import envprobe


def test_percentile() -> None:
    values = [float(v) for v in range(1, 101)]
    assert envprobe.percentile(values, 50) == 51.0
    assert envprobe.percentile(values, 95) == 95.0
    assert envprobe.percentile([3.0], 95) == 3.0


@pytest.mark.integration
def test_capture_against_server() -> None:
    conn = envprobe.connect_from_env()
    try:
        data = envprobe.capture(conn, samples=20)
    finally:
        conn.close()
    assert data["server_version"].startswith(os.environ.get("BENCH_EXPECT_VERSION", ""))
    assert "innodb_buffer_pool_size" in data["variables"]
    assert data["rtt_ms_median"] > 0
