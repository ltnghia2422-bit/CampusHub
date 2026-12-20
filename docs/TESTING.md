# Kiểm thử

Lệnh: `AGENTS.md` mục 7.

| Mức | Công cụ | Vị trí | Khi nào chạy |
|---|---|---|---|
| Unit | pytest (Clock giả lập); Vitest + Testing Library | `back-end/tests/unit/`, `front-end/tests/` | mỗi PR |
| Integration | pytest + HTTPX + PostgreSQL 15 thật (không SQLite) | `back-end/tests/integration/` | mỗi PR |
| System | Playwright | `e2e/` (chưa có, M4) | PR vào `main` hoặc nightly |
| Hiệu năng | k6 | `perf/` (chưa có, M4) | thủ công, PA2 NFR-01 |

Mức và công cụ lấy từ đề xuất Phase 0 mục 3.4. **Bản PA4 đã viết chưa có trong repo**; khi được thêm phải đối chiếu lại bảng này.

## Đặt tên
- Backend: `test_TC_<mã>_<mô_tả>` khi hành vi có test case PA4; chưa có mã thì `test_<hành_vi>`. Không tự đặt mã TC.
- Frontend: tên test mở đầu bằng `TC-<mã>` khi có.

## Quy ước
- Mỗi tiêu chí chấp nhận có bằng chứng; test cho cả nhánh từ chối (quyền, hạn, sức chứa).
- Test đồng thời chạy trên PostgreSQL thật.
- Coverage chỉ để báo cáo, không đặt ngưỡng %.
- Không skip, xóa hay nới test để CI xanh.

## Hồi quy đăng ký và F08 trên PostgreSQL 15

Dùng Python 3.12, môi trường ảo đã kích hoạt, chạy từ `back-end`. Cài bằng `python -m pip install -e ".[dev]"`. Đặt `TEST_DATABASE_URL` trỏ tới **DB PostgreSQL 15 rỗng dùng riêng**, tên kết thúc bằng `_test`. Fixture nâng schema rồi hạ về base, có xóa bảng. Không dùng DB chứa dữ liệu cần giữ. Không đưa URL hay secret vào báo cáo. Không chạy đồng thời hai bộ trên cùng DB.

```powershell
python -m pytest tests/unit/test_f08.py -W error -q
python -m pytest tests/integration/test_release_recovery.py tests/integration/test_release_capacity.py -W error -q
python -m pytest tests -W error -q --junitxml=../backend-results.xml
python -m pytest tests/unit --cov=app.registrations --cov-branch --cov-report=term-missing
```

### Phép đo P07 chạy riêng

Chạy trên máy nhàn rỗi với DB thử như trên. Đặt thư mục kết quả mới cho mỗi lần chạy. Chỉ định tường minh hai tệp bên dưới từ back-end. Dùng PostgreSQL riêng, DB rỗng đuôi _test. Fixture tạo và gỡ schema, dọn dữ liệu giữa các ca. Không chạy song song hoặc dùng chung DB với tiến trình khác.

```powershell
$env:PA4_REPORT_DIR = Join-Path $env:TEMP ("campushub-p07-" + [guid]::NewGuid())
$run = $env:PA4_REPORT_DIR
New-Item -ItemType Directory -Path $run | Out-Null
python -m pytest tests/integration/pa4_notification_timing.py tests/integration/pa4_notification_extended.py -W error -q -rs --basetemp="$run/tmp" -o "cache_dir=$run/cache" --junitxml="$env:PA4_REPORT_DIR/results.xml"
Get-ChildItem -LiteralPath $env:PA4_REPORT_DIR
```

Trong `pa4_notification_timing.py` có bốn biến thể. N1 từ đăng ký trực tiếp hoặc cấp suất chờ. N2 từ hủy đăng ký hoặc rút yêu cầu chờ. Mỗi biến thể dùng 5 sự kiện riêng. Mỗi tệp JSON lưu ID thử, khoảng gọi thao tác, các lần đọc inbox cách nhau 250 ms và biên L/U. Đơn vị nanô giây cho mốc thời gian, mili giây cho biên và độ bất định. Kiểm tra người nhận và phát lại riêng sau đo. Đối chiếu cả JSON lẫn JUnit vì phát lại có thể lỗi sau khi ghi số đo.

U ≤ 5.000 ms đạt nếu δ ≤ 100 ms. L > 5.000 ms với δ hợp lệ là lỗi. Nếu khoảng đo cắt ngưỡng hoặc δ quá lớn, phiên chạy báo Inconclusive và trả mã khác 0 để đo lại. Khi Windows từ chối ghi vào TEMP, đổi thư mục cha thành thư mục có quyền ghi. Luôn tạo thư mục mới vì pytest dọn basetemp.

#### TC-96 mở rộng

`pa4_notification_extended.py` ghi một mảng JSON cho từng hành động, mỗi dòng dữ liệu ứng với một người nhận. Mốc commit_ns là khoảng từ lúc gửi yêu cầu đến khi nhận phản hồi. polls_ns lưu thời điểm đầu, cuối và số thông báo khớp. Đối chiếu expected với recipient và kind. Mỗi thao tác được phát lại riêng để kiểm tra không tăng số dòng.

| Luồng | Số thao tác | Điều kiện cần kiểm tra |
|---|---:|---|
| Duyệt lần đầu và duyệt chỉnh sửa | 5 + 5 | N5 cho chủ, N7 cho người theo dõi đủ điều kiện khi công bố lần đầu, N3 cho Registered khi đổi địa điểm |
| Từ chối lần đầu và từ chối chỉnh sửa | 5 + 5 | N6 cho chủ, không có N3, phiên bản và địa điểm công bố giữ nguyên khi từ chối chỉnh sửa |
| Gửi theo sự kiện và toàn hệ thống | 5 + 5 | N8 cho Registered, N9 cho Active. Giữ nguyên nhóm nhận và dùng 5 Idempotency-Key khác nhau cho mỗi luồng |
| Cấp suất khi đã đầy | 5 | PendingFullFailure cho người chờ, trạng thái RejectedFull |
| Hủy sự kiện | 5 | N4 cho Registered và Pending, loại tài khoản đã rút hoặc bị từ chối. HTTP 501 ghi skip, cần chạy lại khi API hoạt động |

Hai ca gửi N8 và N9 mỗi ca thực hiện năm thao tác. Khi N4 bị chặn, cả hai tệp kiểm thử có 47 ca đạt và 5 ca bỏ qua nếu các luồng còn lại đều thành công. Tổng hai tệp là 55 thao tác và 100 lượt quan sát. Trong đó #173 có 20 thao tác và 20 lượt nhận N1/N2. Riêng #186 thêm 35 thao tác và 80 lượt nhận. N4 được ghi Blocked khi gặp 501, kể cả khi pytest thoát mã 0. Khoảng cách 250 ms là mục tiêu, thời gian thực tế có thể dài hơn do hỏi lần lượt từng người. Phải kiểm tra cả dòng skipped trong JUnit. Phép đo TestClient dùng chung tiến trình, không thay thế tải tra cứu P02 với 10 người dùng hay độ trễ trên bản triển khai.

### Đọc kết quả PA4

| Mã | Test trong tests/integration | Phạm vi |
|---|---|---|
| TC-60 | test_registration.py, test_registration_http_concurrency.py | 5 và 10 tài khoản, 20 lần mỗi nhóm ở service, 3 lần mỗi nhóm ở HTTP. Kiểm tra PID, đúng một suất và lịch sử. Cùng tài khoản lặp là TC-27. |
| TC-26, TC-63, TC-115 | test_release_recovery.py | Startup, queue đã quá hạn, secret thiếu/sai/đúng, FIFO, xử lý lại. Không xác nhận lịch chạy trên host. |
| TC-71 | test_admin_reviews.py và test_release_capacity.py | Kiểm tra hạn cũ và hạn đề xuất riêng. Đợi cả hai giao dịch chặn trên khóa hàng trước khi cho duyệt và cấp suất chạy theo từng thứ tự. |
| TC-89 | test_registration.py, test_registration_http_concurrency.py, test_release_capacity.py | Kịch bản tranh chấp bổ sung, có giao với TC-60/65/71. Không cộng số lượt thành số parent case. |
| TC-95 | test_registration.py | A và B kiểm tra hook chạy đúng một lần và snapshot giữ nguyên. Không suy ra rollback của revision ở C. |

F08 là phần mở rộng. Các ca trong `tests/unit/test_f08.py` dùng đối tượng giả lập ở ranh giới lưu trữ để kiểm tra quyền, chuyển trạng thái, thống kê và phiên đăng ký. Kết quả này không thay thế kiểm thử API, giao diện hoặc giao dịch thật.
