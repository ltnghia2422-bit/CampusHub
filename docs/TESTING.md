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

Chạy trên máy nhàn rỗi với DB thử như trên. Đặt thư mục kết quả mới cho mỗi lần chạy. Tệp `pa4_notification_timing.py` chỉ được thu thập khi chỉ định tường minh, tách phép đo thời gian khỏi CI chức năng.

```powershell
$env:PA4_REPORT_DIR = Join-Path $env:TEMP ("campushub-p07-" + [guid]::NewGuid())
python -m pytest tests/integration/pa4_notification_timing.py -W error -q --junitxml="$env:PA4_REPORT_DIR/results.xml"
Get-ChildItem -LiteralPath $env:PA4_REPORT_DIR
```

TC-96 có bốn biến thể ở đây. N1 từ đăng ký trực tiếp hoặc cấp suất chờ. N2 từ hủy đăng ký hoặc rút yêu cầu chờ. Mỗi biến thể dùng 5 sự kiện riêng. Mỗi tệp JSON lưu ID thử, khoảng gọi thao tác, các lần đọc inbox cách nhau 250 ms và biên L/U. Đơn vị nanô giây cho mốc thời gian, mili giây cho biên và độ bất định. Kiểm tra người nhận và phát lại riêng sau đo. Đối chiếu cả JSON lẫn JUnit vì phát lại có thể lỗi sau khi ghi số đo.

U ≤ 5.000 ms đạt nếu δ ≤ 100 ms. L > 5.000 ms với δ hợp lệ là lỗi. Nếu khoảng đo cắt ngưỡng hoặc δ quá lớn, phiên chạy báo Inconclusive và trả mã khác 0 để đo lại. Chưa kết luận TC-96 cho các trigger còn lại hoặc mạng ngoài.

### Đọc kết quả PA4

| Mã | Test trong tests/integration | Phạm vi |
|---|---|---|
| TC-60 | test_registration.py, test_registration_http_concurrency.py | 5 và 10 tài khoản, 20 lần mỗi nhóm ở service, 3 lần mỗi nhóm ở HTTP. Kiểm tra PID, đúng một suất và lịch sử. Cùng tài khoản lặp là TC-27. |
| TC-26, TC-63, TC-115 | test_release_recovery.py | Startup, queue đã quá hạn, secret thiếu/sai/đúng, FIFO, xử lý lại. Không xác nhận lịch chạy trên host. |
| TC-71 | test_admin_reviews.py và test_release_capacity.py | Kiểm tra hạn cũ và hạn đề xuất riêng. Đợi cả hai giao dịch chặn trên khóa hàng trước khi cho duyệt và cấp suất chạy theo từng thứ tự. |
| TC-89 | test_registration.py, test_registration_http_concurrency.py, test_release_capacity.py | Kịch bản tranh chấp bổ sung, có giao với TC-60/65/71. Không cộng số lượt thành số parent case. |
| TC-95 | test_registration.py | A và B kiểm tra hook chạy đúng một lần và snapshot giữ nguyên. Không suy ra rollback của revision ở C. |

F08 là phần mở rộng. Các ca trong `tests/unit/test_f08.py` dùng đối tượng giả lập ở ranh giới lưu trữ để kiểm tra quyền, chuyển trạng thái, thống kê và phiên đăng ký. Kết quả này không thay thế kiểm thử API, giao diện hoặc giao dịch thật.
