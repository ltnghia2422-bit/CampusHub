# Backend (bổ sung cho ../AGENTS.md)

## Cài đặt và kiểm chứng
Trong `back-end/`: tạo virtualenv, `pip install -e ".[dev]"`, rồi chạy các lệnh ở `../AGENTS.md` mục 7.
Test tích hợp cần PostgreSQL 15 và biến `TEST_DATABASE_URL`; thiếu biến thì test tích hợp bị skip ở máy cá nhân (CI coi là lỗi). Không thay bằng SQLite. `TEST_DATABASE_URL` phải là database riêng: test xóa mọi bảng khi xong.

## Ranh giới module
- `app/{auth,events,registrations,notifications}/`: `router.py → service.py → repository.py`; `schemas.py` chứa Pydantic.
- `app/core/`: cấu hình, DB session, giao dịch, Clock. `app/models/`: bảng SQLAlchemy.
- Module khác chỉ gọi qua `service.py`. Chỉ repository chạm DB.
- Đổi schema phải có migration Alembic chạy được cả `upgrade` và `downgrade`.

## Test
`tests/unit/` không cần DB; `tests/integration/` dùng PostgreSQL thật. Quy ước tên: `../docs/TESTING.md`.
