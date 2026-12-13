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
