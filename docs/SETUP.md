# Cài và chạy cục bộ

Lệnh chính dùng **PowerShell trên Windows**. Chạy từng dòng, kiểm tra kết quả rồi mới tiếp tục. Dùng `npm.cmd` nếu PowerShell chặn `npm.ps1`; không cần đổi Execution Policy. Xem [bằng chứng và lệnh chưa kiểm chứng](ONBOARDING-AUDIT.md).

## 1. Chuẩn bị

Cần Git, Python 3.12+, Node.js 22+, npm và Docker Desktop với Linux containers. CI dùng Python 3.12, Node.js 22, PostgreSQL 15. Phiên kiểm chứng dùng Python 3.13.11 và Node.js 24.12.0, chưa thay thế thử máy sạch đúng phiên bản CI.

```powershell
git --version
python --version
node --version
npm.cmd --version
docker version
docker compose version
```

Docker phải hiện Client và Server. Nếu thiếu Server, mở Docker Desktop, đợi engine sẵn sàng. Nếu `python` mở Microsoft Store hoặc báo không truy cập được, chọn executable của Python đã cài. Nhờ Nguyễn Trường Sơn hỗ trợ Python/DB, Hoàng Anh Quân hỗ trợ frontend, Team Lead hỗ trợ quyền GitHub/Jira.

Đăng nhập GitHub, nhận lời mời cộng tác rồi tải repo:

```powershell
git clone https://github.com/ltnghia2422-bit/CampusHub.git
Set-Location CampusHub
git status
```

Đã có repo thì mở thư mục đó. Có thay đổi chưa lưu thì giữ nguyên và theo [workflow](process/issue-workflow.md), không clone đè.

## 2. Cài dependency một lần

Từ gốc repo:

```powershell
python -m venv back-end/.venv
& .\back-end\.venv\Scripts\python.exe -m pip install -e './back-end[dev]'
npm.cmd --prefix front-end ci
```

Hoàn tất khi các lệnh trả mã 0. `npm ci` thay `node_modules`, dùng trên môi trường cá nhân không có việc cài package đang dở. Không đổi sang `npm install` để né lỗi lockfile. Hết dung lượng hoặc lỗi mạng thì lưu log đã bỏ bí mật, sửa môi trường, chạy lại; không đổi dependency.

## 3. Cấu hình và PostgreSQL

Chỉ dùng database phát triển mới của bạn. Không chạy migration theo hướng dẫn này trên dữ liệu dùng chung.

```powershell
# Chỉ sao chép khi CHƯA có .env. Nếu đã có, giữ nguyên.
Copy-Item -LiteralPath .env.example -Destination .env
```

Người cài mở `.env` bằng trình soạn thảo. Đặt cùng mật khẩu local ở `POSTGRES_PASSWORD` và hai URL. `DATABASE_URL` dùng DB phát triển `campushub`; `TEST_DATABASE_URL` dùng DB riêng `campushub_test`. Xem [.env.example](../.env.example). Đổi cổng thì đổi `POSTGRES_PORT` và cả hai URL. Không commit hoặc dán giá trị `.env` vào chat/log.

Nạp cấu hình vào **terminal PowerShell hiện tại**, tại gốc repo. Chỉ nạp file local bạn đã kiểm tra, theo dạng `KEY=value` không có dấu nháy. Đoạn này không thực thi nội dung hoặc in mật khẩu:

```powershell
Get-Content -LiteralPath .env | ForEach-Object {
    if ($_ -match '^([A-Z_]+)=(.*)$') {
        [Environment]::SetEnvironmentVariable($matches[1], $matches[2], 'Process')
    }
}
docker compose --env-file .env up -d db
docker compose --env-file .env ps
```

Đợi DB healthy rồi tạo DB test **một lần**. Lệnh dùng tài khoản mặc định `campushub`; nếu đã đổi `POSTGRES_USER`, dùng tên đã đặt:

```powershell
docker compose --env-file .env exec db createdb -U campushub campushub_test
```

DB đã tồn tại thì kiểm tra đúng DB test của bạn rồi dùng tiếp. Không xóa DB/volume để giải quyết lỗi. Mật khẩu mới trong `.env` không tự đổi mật khẩu volume cũ; nhờ người phụ trách DB kiểm tra.

## 4. Migration và backend

Trong terminal đã nạp `DATABASE_URL`:

```powershell
Set-Location back-end
& .\.venv\Scripts\python.exe -m alembic upgrade head
& .\.venv\Scripts\python.exe -m alembic current
& .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Alembic phải chạy trong `back-end/`, nơi có `alembic.ini` và thư mục `alembic/`. `current` phải khớp revision của `alembic heads`. Main được khảo sát có revision `0001`. Chưa kiểm chứng upgrade trên DB vì Docker dừng. Sinh SQL offline thành công không có nghĩa migration thật đã chạy.

Mở <http://127.0.0.1:8000/health>, mong đợi `{"status":"ok"}`. API docs tự sinh ở <http://127.0.0.1:8000/docs>. Health không kiểm tra DB và không chứng minh các tính năng MVP đã cài đặt.

## 5. Frontend và lần chạy tiếp theo

Mở terminal thứ hai tại gốc repo:

```powershell
npm.cmd --prefix front-end run dev
```

Mở URL Vite in ra, mặc định <http://localhost:5173>. Hiện trang chỉ có tiêu đề CampusHub, chưa phải 14 màn hình hoàn chỉnh. Nếu cổng bận, kiểm tra ứng dụng đang chiếm cổng trước khi dừng nó.

Các lần sau: khởi động DB, nạp `.env` trong terminal backend, kiểm tra/chạy migration cần thiết rồi mở hai máy chủ như trên. Dừng mỗi máy chủ bằng `Ctrl+C`. Muốn dừng DB local, từ gốc repo chạy `docker compose --env-file .env stop db`; không xóa volume.

## 6. Kiểm thử và môi trường khác

Chạy [TESTING](TESTING.md) trước PR. Test tích hợp xóa bảng trong `TEST_DATABASE_URL`, chỉ dùng DB test riêng. Thiếu DB phải ghi số test skip; CI chạy PostgreSQL thật.

Linux/macOS dùng `.venv/bin/python` thay `.venv/Scripts/python.exe`, `npm` thay `npm.cmd`. Chưa chạy thử các biến thể này trong phiên Windows. Nhờ reviewer kiểm lại nếu dùng. Không sao chép lẫn lệnh Git Bash và PowerShell.
