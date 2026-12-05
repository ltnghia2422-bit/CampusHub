# Kiến trúc: bản đồ cài đặt

Thiết kế đầy đủ nằm ở `PA3-SoftwareDesign.docx.pdf` (§3 kiến trúc và ADR-001…005, §4 thiết kế đối tượng, §5 dữ liệu, §6 giao diện). File này chỉ ghi code nằm ở đâu.

| Thành phần PA3 | Vị trí |
|---|---|
| CMP-01 HTTP Interface | `back-end/app/<module>/router.py`, `schemas.py`; `app/main.py` mount router |
| CMP-02 Identity and Access | `back-end/app/auth/` |
| CMP-03 Events and Reviews | `back-end/app/events/` |
| CMP-04 Registration and Participants | `back-end/app/registrations/` |
| CMP-05 Notifications and Following | `back-end/app/notifications/` |
| CMP-06 Priority Release Task | `back-end/app/registrations/` |
| CMP-07 Persistence and Transactions | `back-end/app/core/`, `back-end/app/models/`, `back-end/alembic/` |
| C1 Web Application (SCR-01…14) | `front-end/src/{ui,auth,events,registrations,notifications,admin}/` |

## Ranh giới
- `router → service → repository`; module khác chỉ gọi qua `service.py`.
- Thay đổi sức chứa khóa dòng sự kiện; thông báo ghi trong giao dịch của người gọi (ADR-002).
- Quyền đọc lại từ DB ở mỗi request (ADR-003).

## CMP-07 (`app/core/`)
- `config.py`: cấu hình từ biến môi trường. `clock.py`: giờ server; test dùng `FixedClock`.
- `store.py`: mỗi thao tác ghi mở một `with transaction(store) as tx:`; chỉ store được commit, repository dùng `tx.session`.
- `errors.py`: service ném lớp con của `AppError`; phản hồi lỗi là `{"error": {"code", "message", "fields"?}}`.

## Hiện trạng
Mới có khung: `/health`, bốn router rỗng (`/api/<module>`) cùng router `core`, Alembic có migration `0001` (5 bảng danh tính, `app/models/identity.py`) `0002` (6 bảng tag/sự kiện/duyệt, `app/models/events.py`) và `0003` (5 bảng tham gia/follow/thông báo, `app/models/participation.py`), frontend có một trang giữ chỗ.

## Chưa nhất quán, cần xử lý khi tới
- PA3 đặt duyệt sự kiện ở CMP-03 (`events/`), còn `Task_Asignment.md` và `notifications/readme.md` giao API duyệt cho người phụ trách thông báo. Code đặt theo PA3.
- Mã UC và vài tên bảng/trạng thái trong `readme.md` các module lệch PA2/PA3; lấy PA làm chuẩn.

## Cách chạy
Xem [readme.md](../readme.md).
