# CH-807 (#65): rà soát bảo mật theo OWASP Top 10

Người thực hiện: Nguyễn Trường Sơn (24127233). Nhánh `feat/CH-807-cors-security-review`, gốc `main` `874f25b`, PostgreSQL 15 (cổng 5433), 20/12/2026. Phạm vi theo Lead ở #65 và #67: không thêm `pip-audit`/`bandit` vào CI; nghiệm thu local, không cloud.

## Thay đổi mã
- `CorsSettings` (`app/core/config.py`) đọc `CORS_ALLOW_ORIGINS` (mặc định `http://localhost:5173`, tách bằng dấu phẩy); từ chối `*`, scheme khác http/https, có path/query, danh sách rỗng.
- `CORSMiddleware` trong `create_app` (`app/main.py`): `allow_credentials=False` (Bearer ở header, không cookie), phương thức GET/POST/PUT/PATCH/DELETE, header `Authorization`, `Content-Type`, `Idempotency-Key`, expose `Retry-After`.
- `.env.example` khai báo `CORS_ALLOW_ORIGINS`.

## Acceptance Criteria ↔ Evidence
| Tiêu chí (#65) | Bằng chứng | Kết quả |
|---|---|---|
| CORS chỉ cho domain frontend | `tests/unit/test_cors.py` (14 ca): origin hợp lệ được phản hồi, origin lạ không có header, preflight lạ 400, header lạ 400, wildcard và origin sai dạng bị từ chối khi khởi động | Đạt |
| Không secret trong repo/bundle | `git grep` mẫu secret ngoài test/docs: không có; chỉ `.env.example` được theo dõi; `npm run build` rồi quét `dist/` tìm `JWT_SECRET`, `SCHEDULER_SECRET`, `POSTGRES_PASSWORD`, `DATABASE_URL`, `change-me`: không có | Đạt |
| Tham số hóa truy vấn | `text()` trong `app/` chỉ ở định nghĩa chỉ mục/ràng buộc của model, không có SQL nối chuỗi (`grep` `execute(f`, `.format(`); `tests/integration/test_input_safety.py` (9 ca): chuỗi SQLi ở `q`, `tag`, email, id, `page` không gây 5xx, không đổi bảng `users` | Đạt |
| Checklist A01 | CH-802 PR #206 (ma trận 44 endpoint × 9 chủ thể + zero mutation) | Đạt |
| A02 (mật mã) | mật khẩu `bcrypt(base64(sha256(NFKC)))` (`app/core/passwords.py`), `JWT_SECRET` ≥ 32 ký tự bắt buộc, không lộ hash trong phản hồi (test `no_secrets_or_other_users_data`) | Đạt (local) |
| A05 (cấu hình) | CORS không wildcard; secret qua biến môi trường; `/docs` của FastAPI còn bật (xem ghi chú) | Đạt có ghi chú |
| A07 (xác thực) | token hết hạn/giả/thu hồi → 401 (PR #206); logout thu hồi `jti`; lockout tùy chọn đã merge ở PR #209 (`33b3163`) | Đạt |
| NFR-05 | hash bcrypt, không lộ trong API (test), log không ghi mật khẩu (test login) | Đạt (không có kiểm log máy chủ thật) |
| NFR-07 | `test_input_safety.py`, validation Pydantic ở mọi endpoint | Đạt, xem phát hiện 1 |
| NFR-06 HTTPS, TLS cơ sở dữ liệu | **Chưa nghiệm thu**: không có triển khai cloud (Lead chốt ở #67). Không đánh dấu Pass; ghi vào Deviations PA5 | Chưa kiểm chứng |
| TC-92 (manual profile, NFR-05), TC-93 (HTTPS/TLS), TC-94 (input) | TC-92 một phần local như trên; TC-93 chưa chạy (cần HTTPS); TC-94 qua test tự động | Một phần |

## Công cụ có sẵn (không thêm công cụ mới)
- `npm audit` và `npm audit --omit=dev`: 0 vulnerabilities (lần chạy này).
- CodeQL: 0 alert mở (`code-scanning/alerts?state=open`), workflow CodeQL `success` trên `main`.
- ruff, mypy (58 file) sạch; eslint, tsc sạch.
- Python: chưa chạy `pip-audit`/`bandit` (không nằm trong phạm vi Lead duyệt); dependency backend chưa được quét tự động ngoài Dependabot.

## Phát hiện (không sửa vì ngoài phạm vi; báo theo blocker protocol)
1. **`fullName` không có giới hạn độ dài** (đăng ký nhận chuỗi 500 ký tự, 201). PA2/PA3 không nêu giới hạn nên không tự đặt; đề xuất issue `needs-triage` để Lead quyết định.
2. **`/docs`, `/redoc`, `/openapi.json` luôn bật.** Thích hợp cho local/demo; nên tắt hoặc giới hạn khi triển khai thật (A05). Đề xuất issue.
3. Đăng ký mở cho mọi tài khoản Active, không MSSV vào PendingConfirmation (theo thiết kế, ghi ở CH-802).
4. Rủi ro Account DoS và lộ sự tồn tại tài khoản khi lockout (PR #209, đã merge): Lead chưa trả lời bằng văn bản bốn câu hỏi chính sách ở #181, nên coi là chấp nhận ngầm qua merge và ghi vào PA5.

## Kết quả kiểm chứng (nhánh này, PostgreSQL 15)
`ruff check`, `ruff format --check` (138 file), `mypy app` (58 file) sạch; `pytest -W error` 985 passed, 2 skipped (994 passed, 2 skipped sau khi merge `main` `33b3163` có lockout, HEAD `1b78fce`); `python -m unittest discover -s scripts/tests` OK; frontend `npm run build` đạt, `npm audit` 0.
