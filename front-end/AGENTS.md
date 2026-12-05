# Frontend (bổ sung cho ../AGENTS.md)

## Cài đặt và kiểm chứng
Trong `front-end/`: `npm ci`, rồi chạy các lệnh ở `../AGENTS.md` mục 7.

## Ranh giới
- `src/{auth,events,registrations,notifications,admin}/`: màn hình theo tính năng (SCR-01…14, PA3 §6).
- `src/ui/`: component dùng chung. Component không chứa quy tắc nghiệp vụ; backend quyết định quyền và trạng thái.

## Test
Vitest + Testing Library trong `tests/`; kiểm theo vai trò/nhãn mà người dùng thấy. Quy ước tên: `../docs/TESTING.md`.
