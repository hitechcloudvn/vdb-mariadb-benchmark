<p align="center"><img src="images/banner-vi.png" alt="Bộ đo sysbench cho MariaDB được quản lý"></p>

# Showcase: Bộ đo sysbench cho MariaDB được quản lý

[English](SHOWCASE.md) · **Tiếng Việt** · [Về README](../../README.vi.md)

Đo dịch vụ MariaDB bằng sysbench, chạy lại được và lưu kèm thông tin môi trường.

Tải về: [PowerPoint](vdb-mariadb-benchmark-vi.pptx) · [PDF](vdb-mariadb-benchmark-vi.pdf)

## Con số không có bối cảnh thì không so sánh được

| Trước đây | Với dự án này |
| --- | --- |
| Kết quả chỉ là một con số trong tin nhắn | Có CSV, Markdown, biểu đồ tuỳ chọn và giữ nguyên kết quả thô |
| Không ai nhớ lúc đo máy chủ cấu hình ra sao | env.json lưu phiên bản, biến về độ bền và bộ nhớ, TLS và RTT |
| Lượt đầu chậm hơn vì bộ nhớ đệm còn trống | Làm nóng trước, sau đó mới đo từng loại tải ở từng mức luồng |

## Mỗi lần chạy cho bạn những gì

<img src="images/features-vi.png" alt="Ba loại tải OLTP; Ghi lại môi trường; Báo cáo và biểu đồ; Có phương pháp viết sẵn">

## Một lần đo diễn ra thế nào

<img src="images/flow-vi.png" alt="Chuẩn bị → Làm nóng → Đo → Ghi môi trường → Lập báo cáo">

## Tệp và lệnh

| Thành phần | Nhiệm vụ |
| --- | --- |
| bench/sysbench-run.sh | Chuẩn bị, làm nóng, đo và dọn dẹp |
| vdb-bench env | Ghi phiên bản, biến, cipher TLS và thời gian khứ hồi |
| vdb-bench report | Đọc tệp thô thành results.csv, results.md, plot.png |
| docs/methodology.vi.md | Cách lên kế hoạch và so sánh các lần đo |

## Chạy trên dịch vụ thử nghiệm

1. Tạo database sbtest và user bench trên dịch vụ không phải production
2. Cài sysbench và gói Python kèm phần plot
3. Chạy bench/sysbench-run.sh rồi vdb-bench report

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

## Đọc trước khi so sánh

- **Không chạy trên production.** Mỗi lần chạy sẽ tạo bảng và đẩy tải tối đa vào máy chủ
- **Số trong CI không có ý nghĩa.** CI chỉ chạy 5 giây mỗi điểm trên runner dùng chung để chứng minh script hoạt động
- **sysbench cài riêng.** Phần mềm này theo GPL-2.0, bạn tự cài, không đóng gói ở đây

## Xem trước bài giới thiệu

[<img src="images/deck-vi.png" alt="Xem trước bài giới thiệu">](vdb-mariadb-benchmark-vi.pdf)
