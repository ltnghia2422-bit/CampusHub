# Kiểm thử và kiểm tra trước PR

Đây là nguồn lệnh kiểm chứng. Cài dependency theo [SETUP](SETUP.md). Chạy từng lệnh trong đúng thư mục, giữ kết quả thật. Lệnh không chạy được phải ghi lý do và số test bị bỏ qua, không suy đoán xanh.

## Backend

Trong `back-end/`, sau khi kích hoạt môi trường Python riêng:

```text
ruff check .
ruff format --check .
mypy app
pytest
```

Không muốn kích hoạt trên PowerShell, gọi trực tiếp cùng công cụ bằng Python của virtualenv:

```powershell
& .\.venv\Scripts\python.exe -m ruff check .
& .\.venv\Scripts\python.exe -m ruff format --check .
& .\.venv\Scripts\python.exe -m mypy app
& .\.venv\Scripts\python.exe -m pytest
```

Unit test không cần DB. Integration test cần PostgreSQL **15** thật và `TEST_DATABASE_URL` trỏ DB test riêng. Test có thể tạo/xóa bảng, không dùng DB phát triển hoặc dữ liệu chung. Khi thiếu biến này, test tích hợp skip ở local; trên CI fixture coi thiếu biến là lỗi. Không đổi sang SQLite, không chủ động skip test để làm xanh.

Để kiểm DB test, mở terminal mới, nạp cấu hình theo SETUP rồi kiểm đúng tên database bằng cấu hình local của mình trước khi chạy. Không in URL chứa mật khẩu vào log. Không dùng `pytest` với cấu hình DB chưa được kiểm.

## Frontend

Trong `front-end/`:

```text
npm run lint
npm run format:check
npm run typecheck
npm test
npm run build
```

Trên PowerShell có thể thay `npm` bằng `npm.cmd`. `npm test` chạy một lượt, không chờ chế độ watch. Build tạo `dist/`, không commit thư mục sinh ra.

## Script và truy vết

Tại gốc repo:

```text
python -m unittest discover -s scripts/tests
python scripts/trace.py
```

Trên Windows có thể dùng `& .\back-end\.venv\Scripts\python.exe` thay `python`. Lệnh trace chỉ kiểm FR Must có issue trong backlog, không thực thi test hoặc xác nhận PR/TC. Không dùng `--write` nếu không định cập nhật bảng sinh tự động.

`python scripts/status.py` là lệnh đọc tiến độ, cần gh đã đăng nhập và mạng. Nó không phải kiểm thử sản phẩm hoặc cổng cho phép bắt đầu việc.

## Migration và CI

Alembic cần chạy trong `back-end/`. Chỉ kiểm upgrade/downgrade trên DB dùng để thử nghiệm, không có dữ liệu thật. `alembic upgrade head --sql` chỉ sinh SQL, chưa chứng minh chạy được trên PostgreSQL.

[ci.yml](../.github/workflows/ci.yml) có backend, frontend và checks. Backend chạy PostgreSQL 15 trong CI, kiểm migration upgrade rồi downgrade trên DB tạm, chạy pytest và báo coverage. Frontend chạy đủ năm lệnh ở trên. Checks chạy unittest, trace, audit phụ thuộc dạng cảnh báo và kiểm thân PR. [CodeQL](../.github/workflows/codeql.yml) là workflow riêng.

Mở PR → Checks để kiểm **commit mới nhất**. Không suy ra CI xanh từ lần chạy main cũ hoặc từ exit code local khi còn test skip. Nêu riêng audit cảnh báo và kiểm tra chặn merge.

## Mức test và tên test

| Mức | Hiện có / dự kiến | Vị trí |
|---|---|---|
| Unit | pytest, Vitest + Testing Library đã có | back-end/tests/unit/, front-end/tests/ |
| Integration | pytest + PostgreSQL 15 đã có; HTTPX dùng test HTTP | back-end/tests/integration/ |
| System | Playwright trong kế hoạch M4, chưa có e2e/ | Chờ issue CH-803 và PA4 đã điền |
| Hiệu năng | k6 trong kế hoạch M4, chưa có perf/ | Chờ CH-804 và PA4 đã điền |
| Acceptance | Đối chiếu AC Must, người kiểm theo PA4 | Chưa xác minh bản PA4 nhóm đã nộp |

Backend đặt `test_TC_<mã>_<mô_tả>` khi có mã thật từ PA4; chưa có thì `test_<hành_vi>`. Frontend mở đầu tên test bằng mã TC thật khi có. Không tự đặt mã từ ví dụ của mẫu PA4.

Test cần kết quả mong đợi theo yêu cầu, gồm nhánh từ chối quyền, thời hạn và sức chứa khi liên quan. Coverage chỉ báo cáo, không đặt ngưỡng phần trăm. Không xóa, nới hoặc tắt test để CI xanh.

Kết quả phiên tài liệu #97 và các lệnh chưa kiểm: [ONBOARDING-AUDIT](ONBOARDING-AUDIT.md).
