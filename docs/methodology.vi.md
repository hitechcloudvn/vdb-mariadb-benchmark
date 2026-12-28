# Đo hiệu năng MariaDB managed một cách công bằng

Một con số benchmark chỉ có ý nghĩa khi đi kèm cách tạo ra nó. Trang này liệt kê những gì
cần kiểm soát khi so một cơ sở dữ liệu managed (như vDB MariaDB) với dịch vụ managed khác
hoặc máy chủ tự vận hành.

## Cùng điều kiện ở hai phía

1. **Cùng máy client và đường mạng.** Chạy sysbench từ một VM cùng region/zone với cơ sở
   dữ liệu, không chạy từ laptop qua internet. Ghi lại RTT (`vdb-bench env` đo vòng lặp
   `SELECT 1`) — chênh 1 ms RTT sẽ lấn át kết quả point-select ở mức đồng thời thấp.
2. **Client không phải nút thắt.** Theo dõi CPU của client trong lúc chạy; nếu trên
   ~70 %, dùng client lớn hơn hoặc nhiều client.
3. **Cùng phiên bản MariaDB** (10.11, 11.4 hoặc 11.8), cùng `sql_mode`, bảng mã và
   collation.
4. **Cùng thiết lập độ bền dữ liệu.** `innodb_flush_log_at_trx_commit`, `sync_binlog` và
   binary log làm thay đổi thông lượng ghi rất nhiều lần. Dịch vụ managed thường giữ an
   toàn (`1`/`1`); hãy so với máy tự vận hành cấu hình giống vậy. `vdb-bench env` ghi các
   biến này cạnh kết quả.
5. **Cùng thiết lập TLS.** Dịch vụ managed bắt buộc TLS; phía tự vận hành cũng chạy TLS.
   Ghi lại cipher (`env.json`).
6. **Cùng kích thước dữ liệu so với bộ nhớ.** Nói rõ dữ liệu có nằm gọn trong buffer pool
   hay không. Dùng `--tables`/`--table-size` để dữ liệu rõ ràng nhỏ hơn hoặc lớn hơn
   `innodb_buffer_pool_size`, và ghi rõ trường hợp nào.
7. **Cùng cỡ gói.** So cùng vCPU/RAM và loại lưu trữ, ghi rõ có bật HA (replica, commit
   đồng bộ) hay không.

## Kỷ luật khi chạy

* **Làm nóng** trước khi đo (`-w`, mặc định 120 s) để nạp buffer pool và bộ đệm kết nối.
  Kết quả làm nóng lưu ở `warmup.log` nhưng không đưa vào báo cáo.
* **Thời lượng** ít nhất 300 s mỗi điểm (`-d`). Chạy ngắn sẽ che mất checkpoint và ghi
  nền.
* **Nhiều mức luồng** (`-c "1 4 16 64"`): một con số ở một mức đồng thời nói lên rất ít.
  Giữ dưới `max_connections` của gói và giới hạn kết nối mỗi user.
* **Lặp lại** cả lượt chạy ít nhất ba lần vào các thời điểm khác nhau trong ngày, báo cáo
  trung vị và độ dao động. Dịch vụ managed dùng chung phần cứng; một lần chạy có thể may
  hoặc rủi.
* **Nghỉ** giữa các điểm (`--cooldown`).
* **Không benchmark trên production.** Dùng dịch vụ riêng hoặc môi trường thử nghiệm;
  `prepare` ghi dữ liệu và `cleanup` xoá các bảng `sbtest*`.

## Nên công bố gì

Công bố cả thư mục kết quả: `run.json`, `env.json`, mọi file `<test>.t<threads>.txt`,
`results.csv` và `results.md`, kèm gói, region và ngày chạy. Đừng công bố một con số
"TPS" đơn lẻ mà không có phân vị độ trễ và lỗi.

Repository này cố ý **không chứa kết quả benchmark nào của vDB MariaDB** hay dịch vụ khác.
Hãy đo workload của chính bạn trên gói của bạn.

## sysbench và TLS

sysbench 1.0.20 (bản có trong hầu hết các bản phân phối) chỉ có `--mysql-ssl=on`, đọc
`cacert.pem`, `client-cert.pem` và `client-key.pem` ở **thư mục hiện tại** và không xác
minh chứng chỉ máy chủ. Với benchmark điều này chấp nhận được (mục đích là tính cả chi phí
TLS), nhưng đừng dùng lại thiết lập đó trong ứng dụng. Ví dụ:

```sh
mkdir run && cd run && cp /path/to/vdb-ca.pem cacert.pem
BENCH_SYSBENCH_OPTS="--mysql-ssl=on" ../bench/sysbench-run.sh -o ../results/2026-12-29
```

`vdb-bench env` dùng PyMySQL với `BENCH_SSL_CA` và có xác minh chứng chỉ.

## Giới hạn của benchmark tổng hợp

sysbench OLTP đo các giao dịch ngắn theo khoá chính trên dữ liệu phân bố đều. Ứng dụng
của bạn có dạng truy vấn khác, dòng nóng và kiểu kết nối khác. Hãy xem sysbench như bước
kiểm tra sơ bộ một gói, rồi thử chính workload của bạn (replay hoặc load test) trước khi
quyết định.
