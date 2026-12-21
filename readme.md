# CampusHub

**CampusHub** là nền tảng web tập trung hỗ trợ khám phá, đăng ký và quản lý các sự kiện miễn phí trong trường đại học. Dự án xây dựng 7 nhóm tính năng cốt lõi (MVP: F01–F07) cùng các tính năng mở rộng (khóa đăng nhập tạm thời F01-EXT, điểm danh & thống kê, phản hồi/Q&A, thông báo email F06-EXT, và góc học tập To-do F09a) dành cho Sinh viên (có MSSV), Người dùng thông thường, Ban tổ chức (Organizer) và Quản trị viên (Admin).

## Công nghệ sử dụng
* **Front-end:** React 18, TypeScript, Vite, Tailwind CSS.
* **Back-end:** Python 3.12+, FastAPI, Pydantic, SQLAlchemy, Alembic.
* **Cơ sở dữ liệu:** PostgreSQL 15.

---

## Hướng dẫn chạy dự án (Local Development)

### Yêu cầu môi trường
* **Python** 3.12 trở lên
* **Node.js** 22+ (khuyến nghị 22.22.2+ hoặc 24.15+)
* **Docker Desktop** (hoặc cài đặt sẵn PostgreSQL 15)
* **Shell:** Các lệnh bên dưới viết cho **Git Bash** (Windows) / **bash** (Linux, macOS).

### Bước 1: Cấu hình biến môi trường (`.env`)
Tạo file `.env` từ mẫu:
```bash
cp .env.example .env
```
Mở file `.env` và **bắt buộc cập nhật** các giá trị sau trước khi chạy:
1. **Mật khẩu PostgreSQL** (đồng bộ ở cả 3 dòng): `POSTGRES_PASSWORD`, `DATABASE_URL`, và `TEST_DATABASE_URL`.
2. **`JWT_SECRET`** (tối thiểu **32 ký tự** — giá trị mặc định `change-me` cố tình quá ngắn và backend sẽ từ chối khởi động nếu không đổi). Tạo nhanh bằng lệnh:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
3. *(Tùy chọn)* Nếu muốn tạo sẵn tài khoản Admin và danh sách MSSV mẫu khi seed, bỏ comment và điền `SEED_ADMIN_EMAIL`, `SEED_ADMIN_PASSWORD`, `SEED_ELIGIBLE_MSSV`.

> **Lưu ý:** Nếu cổng `5432` trên máy đã bị chiếm, hãy đổi `POSTGRES_PORT` và cổng tương ứng trong `DATABASE_URL`, `TEST_DATABASE_URL`.

### Bước 2: Khởi động cơ sở dữ liệu (PostgreSQL)
```bash
docker compose up -d db
# Tạo database riêng cho bộ test (chỉ cần chạy 1 lần; pytest sẽ xóa/tạo lại toàn bộ bảng trong DB này)
docker compose exec db createdb -U campushub campushub_test
```
*(Nếu bạn đổi `POSTGRES_USER` khác `campushub` trong `.env`, thay `campushub` bằng tên user tương ứng.)*

### Bước 3: Chạy Backend (`back-end/`)
```bash
cd back-end
python -m venv .venv
source .venv/Scripts/activate      # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"

# Nạp biến môi trường từ ../.env (DATABASE_URL, TEST_DATABASE_URL, JWT_SECRET, ...)
set -a; source ../.env; set +a

alembic upgrade head               # Chạy migration tạo toàn bộ bảng (0001 -> 0008)
python -m app.seed                 # (Tùy chọn, idempotent) Seed 10 tag mặc định, Admin đầu tiên và MSSV mẫu
uvicorn app.main:app --reload      # Chạy API tại http://127.0.0.1:8000 (kiểm tra: /health)
```

> **Gợi ý trên Windows PowerShell:** Nếu dùng PowerShell thay vì Git Bash, kích hoạt venv bằng `.\.venv\Scripts\Activate.ps1` và nạp `.env` bằng:
> ```powershell
> Get-Content ..\.env | Where-Object { $_ -match '^\s*[^#]\S+=' } | ForEach-Object { $k, $v = $_ -split '=', 2; [Environment]::SetEnvironmentVariable($k.Trim(), $v.Trim(), 'Process') }
> ```

### Bước 4: Chạy Frontend (`front-end/`)
Mở một terminal mới tại thư mục gốc repo:
```bash
cd front-end
npm ci
npm run dev                        # Mặc định tại http://localhost:5173
```

### Kiểm tra hoạt động
* Giữ FastAPI chạy ở `http://127.0.0.1:8000`. Vite dev server tự động proxy mọi request `/api` sang FastAPI.
* Mở `http://127.0.0.1:8000/health` để kiểm tra backend.
* Mở `http://localhost:5173/api/tags` để kiểm tra proxy JSON từ frontend sang backend, sau đó truy cập `/register` hoặc `/login` trên `http://localhost:5173`.
* Nếu Vite chọn cổng khác (ví dụ `5174`), hãy cập nhật `CORS_ALLOW_ORIGINS` trong `.env` và khởi động lại backend. Khi triển khai bản build (`npm run build`), cấu hình reverse proxy chuyển tiếp `/api` riêng.

### Các lỗi thường gặp khi chạy
* **`JWT_SECRET must have at least 32 characters`**: Chưa thay `JWT_SECRET=change-me` trong `.env` hoặc chưa nạp `.env` vào shell hiện tại trước khi chạy `uvicorn`.
* **`DATABASE_URL` không tồn tại / lỗi kết nối DB**: Đảm bảo đã chạy `docker compose up -d db` và đã chạy `set -a; source ../.env; set +a` trong đúng terminal chạy backend.
* **Lỗi khi chạy `pytest`**: Đảm bảo đã tạo database `campushub_test` ở Bước 2 và `TEST_DATABASE_URL` trỏ đúng vào `campushub_test`.

### Kiểm tra trước khi mở PR
```bash
cd back-end && ruff check . && ruff format --check . && mypy app && pytest
cd front-end && npm run lint && npm run format:check && npm run typecheck && npm test && npm run build
python -m unittest discover -s scripts/tests   # chạy ở thư mục gốc repo
```

Tiến độ: `python scripts/status.py` (cần `gh auth login`) và [docs/STATUS.md](docs/STATUS.md).
Tài liệu: [kiến trúc](docs/ARCHITECTURE.md) · [kiểm thử](docs/TESTING.md) · [đóng góp](CONTRIBUTING.md).

---

## Cấu trúc thư mục dự án

```text
.
├── back-end/
│   ├── alembic/                   # Database migrations (0001 -> 0008)
│   ├── app/
│   │   ├── auth/                  # Xác thực, phân quyền, khóa đăng nhập
│   │   ├── core/                  # Config, DB, JWT, password, clock, errors
│   │   ├── events/                # Sự kiện, duyệt bài, tag, feedback & Q&A
│   │   ├── models/                # SQLAlchemy ORM models
│   │   ├── notifications/         # Thông báo in-app, email (F06-EXT), follow
│   │   ├── registrations/         # Đăng ký, FIFO S-72h, điểm danh, thống kê
│   │   └── todos/                 # Góc học tập / To-do sinh viên (F09a)
│   └── tests/                     # Unit & integration tests
├── docs/
│   ├── PA/                        # Tài liệu nộp PA1–PA4 (PDF)
│   ├── ai-usage/                  # Nhật ký sử dụng AI chuẩn hóa (AI-LOG.md)
│   ├── management/                # Báo cáo tuần (weekly/), báo cáo QA & quản lý
│   ├── process/                   # Quy trình làm việc, review, handoff
│   ├── design/                    # Đặc tả OpenAPI & thiết kế chi tiết
│   └── template/                  # Biểu mẫu & hướng dẫn đồ án
├── front-end/
│   ├── src/
│   │   ├── admin/                 # Quản trị duyệt bài, tài khoản, tag, thông báo
│   │   ├── api/                   # HTTP client & lưu trữ token
│   │   ├── auth/                  # Đăng nhập, đăng ký, context xác thực
│   │   ├── events/                # Khám phá, chi tiết, quản lý sự kiện
│   │   ├── notifications/         # Hộp thư thông báo & tùy chọn email
│   │   ├── registrations/         # Đăng ký, lịch sử, điểm danh, thống kê
│   │   ├── todos/                 # Góc học tập / To-do (F09a)
│   │   └── ui/                    # Header, layout & shared UI components
│   └── tests/                     # Frontend unit/component tests (Vitest)
├── qa/                            # Kịch bản kiểm thử E2E (Playwright)
└── scripts/                       # Công cụ kiểm tra PR, traceability, release tick
```

---

## Chức năng chính của từng thư mục

### 1. `/docs` — Tài liệu dự án
Lưu trữ toàn bộ tài liệu đặc tả, thiết kế, kiểm thử và quản lý theo từng giai đoạn của đồ án:
* `PA/PA1-ProjectProposal-Plan_final.pdf`: Đề xuất dự án, phạm vi tính năng, kế hoạch thực hiện (WBS, lịch trình, quản lý rủi ro).
* `PA/PA2-SoftwareRequirementsSpecification.pdf`: Đặc tả yêu cầu phần mềm (FR, NFR, Business Rules, Use Cases và Mockups).
* `PA/PA3-SoftwareDesign.docx.pdf`: Thiết kế hệ thống (kiến trúc C4, ADRs, biểu đồ lớp/tuần tự/trạng thái, thiết kế CSDL ERD và giao diện).
* `PA/PA4-TestPlan-TestCases.pdf`: Kế hoạch kiểm thử và bộ test case chi tiết.
* `ai-usage/AI-LOG.md`: Nhật ký sử dụng công cụ AI của nhóm.
* `management/weekly/`: Báo cáo tiến độ hằng tuần (`W02-status.docx` – `W10-status.docx`).

### 2. `/back-end/app` — Mã nguồn Back-end (FastAPI)
Tổ chức theo mô hình Modular Monolith, gom nhóm router và logic nghiệp vụ theo từng cụm chức năng:
* `core/`: Cấu hình hệ thống, kết nối cơ sở dữ liệu, mã hóa mật khẩu, xác thực JWT (hạn tối đa 60 phút) và đồng bộ thời gian máy chủ (`Asia/Ho_Chi_Minh`).
* `models/`: Định nghĩa các bảng cơ sở dữ liệu bằng SQLAlchemy (`users`, `eligible_students`, `events`, `event_reviews`, `participations`, `notifications`, `student_todos`, `event_feedback`, `event_questions`,...) và quản lý giao dịch (transaction / row-locking).
* `auth/`: Xử lý đăng ký, đăng nhập, khóa tài khoản tạm thời khi nhập sai nhiều lần (F01-EXT), đăng xuất (thu hồi JWT trên server), gán MSSV từ danh sách hợp lệ và quản lý quyền Organizer/Admin (F01, F07).
* `events/`: API khám phá/tìm kiếm/lọc sự kiện công khai, quản lý vòng đời sự kiện (Draft, Pending Approval, Published, Cancelled), đề xuất chỉnh sửa sự kiện đã đăng (Published revisions), quy trình Admin duyệt sự kiện, quản lý tag và phản hồi/Q&A sự kiện (F02, F03, F07).
* `registrations/`: Xử lý đăng ký và hủy đăng ký sự kiện có khóa dòng dữ liệu (`SELECT ... FOR UPDATE`) chống trùng lặp và vượt sức chứa; xử lý xác nhận tức thì cho MSSV, trạng thái chờ (Pending Confirmation) và tác vụ duyệt tự động theo thứ tự FIFO tại mốc `S - 72h`; điểm danh, thống kê và xuất danh sách người tham gia (F04, F05).
* `notifications/`: Lưu trữ và truy vấn thông báo trong ứng dụng (N1–N9) gắn liền với giao dịch CSDL, gửi bản sao email bất đồng bộ (F06-EXT), đánh dấu đã đọc, gửi thông báo cho người tham gia, phát thông báo toàn hệ thống và chức năng theo dõi Organizer dành riêng cho Sinh viên (F06).
* `todos/`: Tính năng mở rộng Góc học tập / To-do cá nhân cho sinh viên có MSSV, cho phép lưu sự kiện vào danh sách việc cần làm và lọc theo học kỳ (F09a).

### 3. `/front-end/src` — Mã nguồn Front-end (React + TypeScript)
Chia theo từng nhóm tính năng và màn hình tương ứng từ `SCR-01` đến `SCR-14` cùng các màn hình mở rộng:
* `api/`: Cấu hình HTTP client gọi `/api` và lưu trữ JWT token.
* `ui/`: Các thành phần giao diện dùng chung cho toàn ứng dụng như thanh điều hướng (Header), menu tài khoản, chuông thông báo, thẻ sự kiện (EventCard), nhãn trạng thái (StatusBadge) và hộp thoại xác nhận.
* `auth/`: Màn hình Đăng nhập (`SCR-01`), Đăng ký tài khoản (`SCR-02`) và quản lý trạng thái phiên đăng nhập.
* `events/`: Màn hình Khám phá sự kiện (`SCR-03`), Chi tiết sự kiện (`SCR-04`), Bảng điều khiển của Organizer (`SCR-08`) và Tạo/Chỉnh sửa sự kiện (`SCR-09`).
* `registrations/`: Màn hình Xác nhận trạng thái đăng ký (`SCR-05`), Lịch sử đăng ký dành riêng cho Sinh viên có MSSV (`SCR-06`), Danh sách người đăng ký (`SCR-10`), Điểm danh và Thống kê.
* `notifications/`: Màn hình Hộp thư thông báo (`SCR-07`), tùy chọn nhận email và tương tác theo dõi/hủy theo dõi Organizer.
* `todos/`: Màn hình Góc học tập / To-do sinh viên (F09a).
* `admin/`: Hàng đợi duyệt sự kiện & bản chỉnh sửa (`SCR-11`), Chi tiết xét duyệt sự kiện (`SCR-12`), Quản lý tài khoản/MSSV/yêu cầu Organizer (`SCR-13`) và Gửi thông báo toàn hệ thống (`SCR-14`).