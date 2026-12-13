# Issue #101 — Phản hồi hướng triển khai F04/F05 (`registrations`) & Đối chiếu `feat/events`

- **Nguồn sự thật tham chiếu:** `AGENTS.md`, `docs/ARCHITECTURE.md`, `docs/STATUS.md`, `docs/PA1–PA4`, `F04-F05-SPEC.md` (12/12/2026), mã nguồn hiện tại trong `back-end/app/events/`.

---

## 1. Trả lời 4 Checklist cho Issue #101

### Checklist 1: Backlog, owner, nhánh base, bản PA3, phụ thuộc CH-302 / CH-401 & làm qua Protocol/Mock
- **Nguồn sự thật & bản PA3:** Theo `AGENTS.md §2`, thứ tự ưu tiên là `PA2 → PA3 → PA4 → GitHub issue → code hiện có`. Trong `docs/` hiện đã có đủ `PA1–PA4.pdf`; tuy nhiên về chênh lệch số trang PA3 (123 trang trên `main` vs 139 trang), **cần Lead xác nhận bản chính thức** trước khi chốt chi tiết thiết kế.
- **Nhánh base:** Tạo nhánh feature từ `main` theo quy ước `AGENTS.md §6`: `feat/CH-<số>-<mô-tả>` (không push trực tiếp vào `main`).
- **Tình trạng phụ thuộc (`CH-302`, `CH-401`, DB):** Hiện `docs/STATUS.md` vẫn đang ở giai đoạn hoàn thiện Phase 0 (`core/`, `models/`, `notifications/` chưa hoàn chỉnh).
- **Gợi ý làm việc:** **Đồng ý** cho phép triển khai trước `service.py` + `schemas.py` + unit test thông qua **Protocol/Mock** trên feature branch riêng (tương tự cách `feat/events` đã làm với `EventRepositoryProtocol`, `TagRepositoryProtocol`, `NotificationServiceProtocol`). Tuy nhiên, theo `AGENTS.md §3 & §7`, **chỉ được merge và đóng issue** sau khi các issue phụ thuộc (`CH-302`, `CH-401`, DB schema) đã đóng, nối repository thật và chạy xanh đủ lệnh kiểm chứng (`ruff`, `mypy`, `pytest`).

### Checklist 2: Hợp đồng API thay cho PR #85 (CH-011)
- **Prefix & cấu trúc:** Theo `docs/ARCHITECTURE.md`, router đặt dưới `/api/<module>` (ví dụ `/api/registrations/...`).
- **Định dạng lỗi:** Theo `docs/ARCHITECTURE.md` (`core/errors.py`), chuẩn phản hồi lỗi là `{"error": {"code", "message", "fields"?}}`. Đề xuất mã lỗi `401 / 403 / 404 / 409 (event_full, registration_closed, event_cancelled, stale_cycle) / 422` trong `F04-F05-SPEC.md §3` là hợp lý.
- **Tên trường JSON (quan trọng cần chốt với Quân):** `F04-F05-SPEC.md §3` dùng **camelCase** (`eventId`, `cycleNo`, `expectedCycle`, `pageSize`), trong khi `feat/events/schemas.py` hiện đang dùng **snake_case** (`event_id`, `cycle_no`, `page_size`). Cần Lead + Quân chốt **1 chuẩn duy nhất** cho toàn bộ API (nếu chọn camelCase thì cấu hình Pydantic `alias_generator=to_camel`).
- **Phân trang & Roster summary:** `page_size = 10` khớp với `feat/events` (`FIXED_PAGE_SIZE = 10`). Giữ `summary` toàn event ngay cả khi `items` rỗng sau lọc là đúng yêu cầu UX cho `SCR-10`.
- **Export roster có thuộc MVP không?** Theo `AGENTS.md §1 & §4`, phạm vi MVP chỉ gồm **F01–F07** (không làm F08–F11 hay tính năng ngoài AC). Nếu Export roster không nằm trong AC của PA2 F05 (UC-12), thì **không thuộc MVP** (để ngoài phạm vi hiện tại, trừ khi Lead mở Change Request).

### Checklist 3: Khóa dòng `events` dùng chung giữa F07 (`PublishedRevision`) và F04
- **Xác nhận:** Hoàn toàn đồng ý và đúng bắt buộc theo `AGENTS.md §5` & `docs/ARCHITECTURE.md` (PA3 ADR-002):
  - Mọi thao tác thay đổi sức chứa/đăng ký/hủy sự kiện đều phải khóa dòng `events` (`SELECT ... FOR UPDATE`) trước khi đọc lại số `Registered`.
  - Khi duyệt `PublishedRevision`, chỉ cho phép áp dụng nếu `proposed_capacity >= Registered`; trạng thái `PendingConfirmation` không chiếm ghế.
  - `feat/events` đã áp dụng cơ chế khóa này trong `EventService.cancel_event` (`get_event_for_update`).
- **Lưu ý vị trí code F07:** `docs/ARCHITECTURE.md` ghi nhận điểm chưa nhất quán giữa PA3 (đặt duyệt ở `CMP-03 events/`) và `Task_Asignment.md` (giao cho người phụ trách `notifications/`). Cần chốt với `@ntnghia1612` để đảm bảo `decide_review` khóa `events` trước khi khóa `event_reviews` nhằm tránh deadlock.

### Checklist 4: Xử lý non-MSSV đăng ký sau `R = S − 72h` nhưng trước `C`
- **Xác nhận đề xuất:** Đồng ý hướng xử lý theo SD-01 trong `F04-F05-SPEC.md §2.1(4)`:
  1. Transaction 1: Ghi `PendingConfirmation` + `commit()`.
  2. Transaction 2: Gọi `process_due(event_id)` theo FIFO dưới khóa `events`, sau đó đọc lại kết quả thực tế của người gửi.
- **Lý do:** Nếu bước 2 bị gián đoạn sau commit đầu, bản ghi `PendingConfirmation` vẫn an toàn và sẽ được `PriorityReleaseTask.tick()` phục hồi, không mất dữ liệu và không giữ khóa quá lâu.

---

## 2. Đối chiếu Mục 2, 3 và 7 của `F04-F05-SPEC.md` với `feat/events`

### 2.1. Mục 2 — Hợp đồng hàm đề xuất cho Backend
| Hạng mục trong `F04-F05-SPEC.md §2` | Trạng thái trong `feat/events` | Tên hàm gốc / Ghi chú & Gợi ý chỉnh sửa |
|---|---|---|
| `RegistrationService` (`request_participation`, `cancel_participation`, `process_due`, `registrants`, `my_registrations`) & `PriorityReleaseTask.tick` | **Chưa có** (đúng ranh giới — thuộc `back-end/app/registrations/`) | Để Nhựt Anh triển khai trong `app/registrations/`. |
| §2.1(5) Hủy sự kiện: chuyển `Registered`/`Pending` → `CancelledByOrganizer`, ghi lịch sử & `N4` trong cùng tx | **Đã có (một phần khác kiến trúc tx)** | Hàm gốc: `EventService.cancel_event(principal, event_id, reason)` (`service.py:537`). Đã gọi `get_event_for_update` → `cancel_event_atomic` → `notifications.record_outcome(..., kind="N4")` → `commit()`. |
| **Gợi ý chỉnh sửa cho §2.1(5)** | **Cần đồng bộ khi nối `core/store.py`** | Hiện `EventService` gọi `self._repo.cancel_event_atomic(...)` và `self._repo.commit()`. Theo `AGENTS.md §5` & `docs/ARCHITECTURE.md`, nên chuyển sang dùng `with transaction(store) as tx:` và gọi hàm công khai từ `RegistrationService` dùng chung `tx` để không truy cập chéo bảng `participations`. |

### 2.2. Mục 3 — API bàn giao Frontend
| Route / Yêu cầu trong `F04-F05-SPEC.md §3` | Trạng thái trong `feat/events` | Tên hàm gốc / Khác biệt & Gợi ý chỉnh sửa |
|---|---|---|
| `POST /api/registrations/events/{eventId}`, `.../cancel`, `.../registrants`, `/me`, `/api/internal/registrations/release` | **Chưa có** (thuộc `app/registrations/`) | Triển khai tại `back-end/app/registrations/router.py`. |
| `GET /api/events/{eventId}` (SCR-04) — trả trạng thái tham gia của người gọi & quyền xem event bị hủy | **Đã có (giống luồng chính)** | Router: `get_public_event_detail` (`router.py:104`) → Service: `EventService.details(principal, event_id)` (`service.py:308`). Đã trả `my_participation: {status, cycle_no}` và cho user có `participation` xem event `Cancelled`. |
| **Khác biệt 1 — Quy ước tên trường JSON** | **Khác tên** | `feat/events` dùng `snake_case` (`event_id`, `cycle_no`, `my_participation`, `remaining_seats`); SPEC §3 đề xuất `camelCase` (`eventId`, `cycleNo`, `remainingSeats`). Cần chốt trong CH-011. |
| **Khác biệt 2 — Hành động được phép trên SCR-04** | **Chưa có** | `EventDetailResponse` chưa có cờ hành động (vd: `can_register`, `can_cancel`, `can_withdraw_pending`) để FE hiển thị nút rút `Pending` cho user thiếu MSSV. Gợi ý bổ sung hoặc để FE tính từ `status`, `cutoff_at`, `my_participation`. |
| **Khác biệt 3 — Format lỗi HTTP** | **Chưa đồng bộ** | `events/router.py` đang raise `HTTPException(detail=...)`, chưa dùng `AppError` (`{"error": {"code", "message"}}`) theo `core/errors.py`. Cần chuyển sang `AppError` khi ghép `core/`. |

### 2.3. Mục 7 — Ma trận kiểm thử đồng thời
- **Trạng thái trong `feat/events`:** **Chưa thực hiện** (do chưa có DB PostgreSQL 15 test, chưa có `repository.py` SQLAlchemy thật và chưa có module `registrations/`).
- **Các ca giao thoa trực tiếp với `feat/events`:**
  - `TC-71/89`: Tranh chấp giữa đăng ký/release và duyệt `PublishedRevision` giảm `capacity` → phụ thuộc khóa `events` trong F07.
  - `TC-106`: Tranh chấp giữa `EventService.cancel_event` và `PriorityReleaseTask.tick` → `cancel_event` đã thiết kế khóa `get_event_for_update` trước khi cập nhật, cần đảm bảo `repository.py` dùng đúng `SELECT ... FOR UPDATE`.

---

## 3. Các phần cần phối hợp với các thành viên khác

| Thành viên | Nội dung cần phối hợp / chốt |
|---|---|
| **Lead (Trọng Nghĩa)** | 1. Xác nhận phiên bản PA3 chính thức (123 trang trên `main` vs 139 trang).<br>2. Xác nhận Export roster không thuộc MVP.<br>3. Chốt quy ước JSON (`snake_case` vs `camelCase`) và hợp đồng API CH-011.<br>4. Thống nhất cơ chế chia sẻ `tx` (`core/store.py`) khi `EventService.cancel_event` gọi sang `registrations`. |
| **Hoàng Anh Quân (FE)** | 1. Chốt hợp đồng API CH-011 (đặc biệt `camelCase` vs `snake_case`, cấu trúc `RosterView`, `ParticipationView`, `pageSize=10`).<br>2. Chốt có cần thêm cờ hành động (`can_withdraw_pending`, ...) trong `GET /api/events/{event_id}` cho `SCR-04` hay không. |
| **Nguyễn Trường Sơn (DB / Core)** | 1. Triển khai schema & migration cho `participations`, `participation_changes` (Mục 4 SPEC) cùng 6 bảng `events`.<br>2. Cung cấp `core/store.py` (`transaction`), `core/clock.py` (`Clock`/`FixedClock`), `core/errors.py` (`AppError`) và cấu hình lịch 5 phút `CH-604`. |
| **Trung Nghĩa (`@ntnghia1612` — Notifications / F07)** | 1. Chốt chữ ký `NotificationService.record_outcome(...)`, `idempotency_key` và template cho `N1`, `N2`, `N4`, `PendingFullFailure` (`CH-401` / Issue #99).<br>2. Xác nhận F07 (`decide_review`) khóa dòng `events` trước khi khóa `event_reviews`, đọc lại `Registered` sau khóa và chặn duyệt nếu `proposed_capacity < Registered` (`CH-302`). |
| **Phạm Nhựt Anh (Registrations / QA)** | 1. Bắt đầu làm `service.py` + `schemas.py` + unit test qua Protocol/Mock trên nhánh `feat/CH-...`.<br>2. Giữ sẵn fixture `REG-01`, `TC-24-A/B` và ma trận đồng thời §7 để chạy integration test ngay khi DB PostgreSQL 15 & `repository.py` sẵn sàng. |

---

## 4. Ghi chú rà soát & Chốt phương án bổ sung (Cập nhật 12/13/2026)

> *Đã triển khai các mục thuộc phạm vi `back-end/app/events/` (`allowed_actions` và format lỗi `{"error": {"code", "message"}}`). Phần Checklist 4 thuộc `back-end/app/registrations/` giữ nguyên đặc tả để tránh đụng chạm chéo module.*

### 4.1. Đánh giá mục 2, 3, 7 so với mục tiêu ban đầu của `feat/events`
- **Mục 2 — `EventService.cancel_event(principal, event_id, reason)`:**
  - **Kết luận:** Đã hoàn thành đúng mục tiêu ban đầu (khóa `get_event_for_update`, kiểm quyền Organizer/Owner, kiểm mốc `t <= S - 24h`, idempotent khi đã `Cancelled`, hủy atomic `Registered`/`PendingConfirmation` → `CancelledByOrganizer` và ghi `N4` trong cùng giao dịch).
  - **Quyết định:** **Giữ nguyên thiết kế và tên hàm hiện tại (`cancel_event`)**. Khi nối `core/store.py` + `registrations/`, chỉ cần truyền `tx` dùng chung nếu chuyển bước cập nhật `participations` sang gọi service công khai của `registrations`.
- **Mục 3 — `GET /api/events/{event_id}` (`get_public_event_detail` → `EventService.details`):**
  - **Về tên gọi:** **Chốt giữ nguyên tên hàm và tên trường `snake_case` đang có** (`event_id`, `my_participation`, `cycle_no`, `remaining_seats`), không chỉnh sửa nếu chỉ khác quy ước đặt tên.
  - **Về output/ý nghĩa cần thay đổi (bổ sung):**
    1. Bổ sung trường output cho **hành động được phép** trong `EventDetailResponse` (vd: `allowed_actions` gồm `register`, `cancel`, `withdraw_pending`) để `SCR-04` hỗ trợ rõ luồng user thiếu MSSV rút `PendingConfirmation`.
    2. Chuyển cách ném lỗi trong `router.py` sang `AppError` (`{"error": {"code", "message", "fields"?}}`) theo `core/errors.py` khi module `core/` sẵn sàng.
- **Mục 7 — Ma trận kiểm thử đồng thời (`TC-71/89`, `TC-106`):**
  - **Kết luận:** `cancel_event` đã có khóa `get_event_for_update` đúng thiết kế cho `TC-106`. Giữ nguyên thiết kế service hiện tại; phần chạy kiểm thử đồng thời thực tế sẽ bổ sung sau khi có DB PostgreSQL 15 và `repository.py`.

### 4.2. Ghi nhận Func / API cho Checklist 4 (Non-MSSV đăng ký trong khoảng `R <= t < C`)
- **Phạm vi module:** `back-end/app/registrations/` (không thêm vào `events/`).
- **API:** Dùng chung endpoint `POST /api/registrations/events/{event_id}` (trả `200 ParticipationOutcome`).
- **Hàm Service cần có trong `RegistrationService`:**
  1. `request_participation(principal, event_id) -> ParticipationOutcome`:
     - **Transaction 1:** Khóa dòng `events`, xác nhận `R <= t < C`, user thiếu MSSV và còn ghế → ghi `PendingConfirmation` + `participation_changes` → `commit()`.
     - Sau khi commit Transaction 1, gọi `process_due(event_id)` trong **Transaction 2 (mới)** rồi đọc lại trạng thái thực tế của `principal` để trả về.
  2. `process_due(event_id) -> list[ParticipationOutcome]`:
     - Mở transaction mới, khóa dòng `events`, duyệt các `PendingConfirmation` theo FIFO (`requested_at ASC, id ASC`), chuyển sang `Registered` (+`N1`) đến khi hết ghế và chuyển phần còn lại sang `RejectedFull` (+`PendingFullFailure`), rồi `commit()`.
