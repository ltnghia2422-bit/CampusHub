# CampusHub

CampusHub là website quản lý và đăng ký sự kiện miễn phí trong trường, thuộc môn Nhập môn Công nghệ phần mềm tại HCMUS. Nhóm năm thành viên xây MVP (bản sản phẩm tối thiểu) F01–F07: tài khoản, khám phá, quản lý sự kiện, đăng ký, danh sách tham gia, thông báo và duyệt sự kiện.

Stack: React 18, Vite, TypeScript, Tailwind CSS; FastAPI, Pydantic, SQLAlchemy, Alembic; PostgreSQL 15. Quy trình Waterfall có cổng nghiệm thu từng PA; Jira dùng Kanban theo dõi việc.

## Chạy cục bộ

Làm theo [SETUP: cài một lần và chạy](docs/SETUP.md). Cần Git, Python 3.12+, Node.js 22+ và Docker Desktop chạy PostgreSQL 15. Hiện main có trang giữ chỗ, `/health` và năm bảng danh tính; MVP đang được xây dựng.

Sau khi cài dependency, mở **hai terminal PowerShell** ở gốc repo:

```powershell
# Terminal 1
Set-Location back-end
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

```powershell
# Terminal 2
npm.cmd --prefix front-end run dev
```

Mở <http://localhost:5173> và <http://127.0.0.1:8000/health>. Hai máy chủ đã chạy thử. Làm thêm bước DB và migration trong SETUP trước khi xử lý dữ liệu. Chưa xác minh toàn bộ luồng cài sạch và migration thật, nên chưa có quy trình năm lệnh được chứng nhận. Xem [bằng chứng](docs/ONBOARDING-AUDIT.md).

## Đọc tiếp

1. [START-HERE](docs/START-HERE.md): tham gia GitHub/Jira và hoàn thành issue đầu tiên.
2. [Muốn làm gì thì đọc file nào](docs/README.md): mục lục.
3. [STATUS](docs/STATUS.md), [đóng góp](CONTRIBUTING.md), [kiểm thử](docs/TESTING.md).
4. [AGENTS](AGENTS.md): quy tắc coding agent.

## Hỏi ai

Hỏi người phụ trách trong [Task_Asignment.md](Task_Asignment.md). Hỏi **Lưu Trọng Nghĩa**, Team Lead, về quyền repo/Jira, phân công, reviewer và nghiệm thu. Ghi vấn đề vào issue đang làm, kèm lệnh, log đã bỏ bí mật và điều mong đợi. Xem [xử lý vướng mắc](docs/process/blocker-protocol.md).

Phiên này chỉ hướng dẫn chạy local theo yêu cầu. Bỏ cloud so với baseline còn cần bằng chứng phê duyệt, xem [Khác với slide/PA](docs/DEVIATIONS.md).
