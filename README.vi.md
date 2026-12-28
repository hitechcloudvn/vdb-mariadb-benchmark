> [English](README.md) | **Tiếng Việt**

# vdb-mariadb-benchmark

[![CI](https://github.com/hitechcloudvn/vdb-mariadb-benchmark/actions/workflows/ci.yml/badge.svg)](https://github.com/hitechcloudvn/vdb-mariadb-benchmark/actions/workflows/ci.yml)

> Dự án độc lập của HiTechCloud. Không phải sản phẩm chính thức của, và không được MariaDB
> Foundation hay MariaDB plc bảo trợ. MariaDB là nhãn hiệu của MariaDB plc / MariaDB Foundation.

Bộ công cụ nhỏ, chạy lại được, để đo hiệu năng một dịch vụ MariaDB (ví dụ HiTechCloud vDB
MariaDB 10.11/11.4/11.8 LTS) bằng [sysbench](https://github.com/akopytov/sysbench):

* `bench/sysbench-run.sh` — prepare, làm nóng, rồi chạy `oltp_point_select`,
  `oltp_read_only` và `oltp_read_write` ở nhiều mức luồng; mỗi lượt một file kết quả thô.
* `vdb-bench env` — ghi phiên bản máy chủ, các biến về độ bền/bộ nhớ, cipher TLS và thời
  gian khứ hồi client→server vào `env.json`.
* `vdb-bench report` — đọc kết quả thô thành `results.csv`, `results.md` và biểu đồ PNG
  tuỳ chọn (thông lượng và độ trễ p95 theo số luồng).
* [docs/methodology.vi.md](docs/methodology.vi.md) — cách so sánh cơ sở dữ liệu managed
  công bằng.

**Repository này không công bố con số benchmark nào của vDB MariaDB hay dịch vụ khác.**
Hãy chạy trên gói và workload của chính bạn.

## Cách dùng

```sh
sudo apt-get install sysbench          # 1.0.20 trên Ubuntu/Debian
pip install "vdb-mariadb-benchmark[plot] @ git+https://github.com/hitechcloudvn/vdb-mariadb-benchmark"

# cơ sở dữ liệu và user riêng trên một dịch vụ KHÔNG phải production
#   CREATE DATABASE sbtest; GRANT ALL ON sbtest.* TO 'bench'@'%';
export BENCH_HOST=<your-vdb-host> BENCH_PORT=3306 BENCH_USER=bench BENCH_DB=sbtest
export BENCH_PASSWORD='...' BENCH_SSL_CA=$PWD/vdb-ca.pem    # CA lấy trong cổng khách hàng

git clone https://github.com/hitechcloudvn/vdb-mariadb-benchmark && cd vdb-mariadb-benchmark
cp "$BENCH_SSL_CA" cacert.pem                                # xem "sysbench và TLS"
BENCH_SYSBENCH_OPTS="--mysql-ssl=on" bench/sysbench-run.sh -o results/$(date +%F) \
  -c "1 4 16 64" -d 300 -w 120 --tables 8 --table-size 1000000 --cleanup
vdb-bench report results/$(date +%F) --plot results/$(date +%F)/plot.png
```

Thư mục kết quả:

| File | Nội dung |
|---|---|
| `run.json` | phiên bản sysbench, bài test, số luồng, thời lượng, kích thước dữ liệu, client |
| `env.json` | phiên bản máy chủ, các biến, cipher TLS, RTT trung vị/p95 |
| `<test>.t<threads>.txt` | kết quả thô của từng lượt đo |
| `warmup.log`, `prepare.log` | không dùng trong báo cáo |
| `results.csv`, `results.md`, `plot.png` | do `vdb-bench report` tạo |

Tuỳ chọn của `sysbench-run.sh`: `bench/sysbench-run.sh --help`. Mật khẩu được ghi vào file
cấu hình sysbench tạm quyền `0600`, không bao giờ nằm trên dòng lệnh.

## Phát triển

```sh
pip install -e ".[dev,plot]"
ruff check . && ruff format --check . && mypy && pytest
```

CI chạy test bộ phân tích và một benchmark thật rất nhỏ (5 s mỗi điểm) trên container
MariaDB 10.11, 11.4 và 11.8, rồi kiểm tra báo cáo sinh ra. Các con số đó đo một runner
GitHub dùng chung và không có ý nghĩa.

## Giấy phép

Apache-2.0 — xem [LICENSE](LICENSE). sysbench theo GPL-2.0, được cài riêng, không đóng gói
kèm.
