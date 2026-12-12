# CampusHub · Đặc tả API, nghiệp vụ và dữ liệu F04/F05

**Phạm Nhựt Anh · Backend & QA · Bản đề xuất ngày 12/12/2026**

Phạm vi gồm đăng ký sự kiện (F04), danh sách người tham gia và lịch sử cá nhân (F05). Tài liệu dùng để Sơn rà schema, Trung Nghĩa rà thông báo, Trọng Nghĩa rà Events và Quân rà giao diện. Các đường dẫn, tên trường JSON, kiểu trả về HTTP và cách phân trang dưới đây là đề xuất chờ CH-011. Tên trạng thái và quy tắc nghiệp vụ dựa trên PA2 §5–7, PA3 bản 139 trang §3–5, SD-01/02 và PA4 §2.5, §4. Bản PA3 trong main có 123 trang, cần Lead xác nhận phiên bản.

## 1. Ranh giới và thuật ngữ

| Ký hiệu | Ý nghĩa |
|---|---|
| S, C, R | S là giờ bắt đầu, C là hạn đăng ký do Organizer chọn, R = S − 72 giờ. S − 168 giờ ≤ C ≤ S − 24 giờ. Mặc định C = R. |
| t | Giờ server từ Clock sau khi khóa dòng event. Lưu TIMESTAMPTZ, hiển thị Asia/Ho_Chi_Minh. |
| A | Số cặp hiện có trạng thái Registered của event, kể cả Organizer và tài khoản đã được xác nhận qua FIFO. |
| Ghế trống | capacity − A. Luôn duy trì 0 ≤ A ≤ capacity. Pending, hủy, từ chối và lịch sử không chiếm ghế. |
| Cycle | Một lần chấp nhận yêu cầu mới, bắt đầu từ 1. change_no đếm liên tục qua mọi cycle của một cặp. |

Trong back-end/app/registrations, router nhận principal và validate input qua schemas, service điều phối nghiệp vụ, repository thực hiện truy vấn. CMP-07 cung cấp transaction và Clock. CMP-04 gọi IdentityService để đọc quyền hiện tại và CMP-05 để lưu thông báo. CMP-06 chỉ phát hiện event đến hạn và giao cho CMP-04 quyết định. Mọi thay đổi chỗ ngồi, duyệt capacity và hủy sự kiện cùng khóa dòng events trước khi đọc lại trạng thái.

## 2. Hợp đồng hàm đề xuất cho backend

| Hàm | Đầu ra và trách nhiệm |
|---|---|
| RegistrationService.request_participation(p, event_id) | ParticipationOutcome. Kiểm Active, snapshot sau khóa, xử lý replay trước khi xét yêu cầu mới. Cập nhật current pair, append history, ghi N1 nếu xác nhận. |
| cancel_participation(p, event_id, expected_cycle) | ParticipationOutcome. So chủ sở hữu, cycle và trạng thái dưới khóa. Hủy Registered trước C hoặc rút Pending chưa xử lý. Khi thành công ghi N2. |
| process_due(event_id) | list[ParticipationOutcome]. Nội bộ, transaction mới theo event, FIFO tới hết hàng chờ đủ điều kiện, ghi kết quả từng người. |
| registrants(p, event_id, roster_filter) | RosterView. Cần Active, organizer_enabled và đúng chủ hiện tại. Trả các dòng lọc kèm thống kê toàn event. |
| my_registrations(p) | Danh sách ParticipationView giới hạn theo principal có MSSV hiện tại. Kèm history và thông tin sự kiện bị hủy được phép xem. |
| PriorityReleaseTask.tick() | Tìm ID event Published có Pending và R ≤ t, gọi process_due cho từng ID. Đề xuất báo cáo số event và số quyết định để đối soát. |
| Repository trong transaction | Khóa event, lấy current pair, đếm Registered, truy vấn Pending theo thứ tự, lưu pair/history, trả ID transition, đọc roster/history. Service sở hữu commit và rollback. |

### 2.1 Trình tự xử lý yêu cầu

1. Lấy user từ principal đã xác thực. Mở transaction, khóa event, kiểm Active và quyền hiện tại, lấy Clock, đọc current pair, trạng thái event và số Registered.
2. Nếu đã Pending hoặc Registered, trả kết quả hiện tại theo SD-01. Retry không tăng cycle, change_no hay tạo notice. Khi tạo mới, áp dụng bảng §5. Chỉ cập nhật lại row cũ khi đủ điều kiện đăng ký lại.
3. Lưu current pair và một transition. Gọi record_outcome trong cùng tx nếu có trigger. Lỗi trước commit làm rollback tất cả. Trả kết quả sau commit.
4. Nếu vừa nhận Pending và R ≤ t < C, gọi process_due bằng giao dịch mới, đọc lại kết quả chính người gửi. Nếu xử lý bị gián đoạn sau commit đầu, Pending vẫn tồn tại để tick phục hồi. UI tải lại trạng thái trước khi báo thành công.
5. Khi event bị hủy, Events chịu trách nhiệm chuyển các cặp Registered và Pending sang CancelledByOrganizer, ghi lịch sử và N4 đúng một lần trong tx hủy. Thống nhất với Lead cơ chế gọi qua service dùng chung tx, tránh mở thêm giao dịch.

## 3. API bàn giao frontend

| Màn hình | Method và route dự kiến | Input | Kết quả |
|---|---|---|---|
| SCR-04/05 | POST /api/registrations/events/{eventId} | Principal Active, eventId, body rỗng | 200 ParticipationOutcome cho lần đầu hoặc lặp. Full/Closed/Cancelled trả lỗi có lý do. |
| SCR-04/06 | POST /api/registrations/events/{eventId}/cancel | expectedCycle nguyên dương lấy từ lần đọc gần nhất | 200 CancelledByUser khi thành công. Nếu stale, tải lại trạng thái. |
| SCR-04 | GET /api/events/{eventId} · Events quản lý | Principal nếu có | Trả trạng thái hiện tại của chính người gọi và hành động được phép. User thiếu MSSV rút Pending tại đây. |
| SCR-10 | GET /api/registrations/events/{eventId}/registrants | q, status, page ≥ 1 | 200 RosterView. Tìm tên hoặc MSSV và AND với status. Dòng rỗng vẫn giữ summary toàn event. |
| SCR-06 | GET /api/registrations/me | page, principal Active có MSSV | 200 danh sách của chính mình, gồm Organizer có MSSV. User thiếu MSSV không được mở lịch sử. |
| Scheduler | POST /api/internal/registrations/release | Xác thực nội bộ theo cấu hình backend | Gọi tick như startup. Chỉ trả thống kê tổng hợp. Sơn phụ trách lịch 5 phút CH-604. |

**ParticipationOutcome mẫu** cho một yêu cầu còn chờ.

```json
{"eventId":12,"cycleNo":1,"status":"PendingConfirmation","requestedAt":"2030-01-10T09:00:00+07:00","changedAt":"2030-01-10T09:00:00+07:00","remainingSeats":1}
```

**RosterView mẫu** với bộ lọc không khớp trên ROS-01.

```json
{"items":[],"page":1,"pageSize":10,"total":0,"summary":{"capacity":5,"registered":2,"pending":1,"cancelledByUser":1,"cancelledByOrganizer":0,"rejectedFull":1}}
```

- RosterItem gồm fullName, mssv nullable (UI hiển thị N/A), email, requestedAt, changedAt và status. Một dòng mỗi cặp. Đối chiếu tên hiển thị chính xác hoặc MSSV theo TC-34. Tìm gần đúng cần chốt thêm.
- ParticipationView gồm eventId, title, startsAt, location, eventStatus, chi tiết hủy được phép giữ lại, status, cycleNo, requestedAt, changedAt và history theo changeNo tăng dần. Mỗi transition có cycleNo, changeNo, fromStatus, toStatus, occurredAt. Không nhận target userId từ FE.
- Đề xuất pageSize 10, danh sách theo changedAt giảm dần, id giảm dần khi trùng giờ. total đếm kết quả lọc trước phân trang. Trả danh sách rỗng rõ ràng. Chờ Quân và Lead duyệt.
- Theo core/errors.py, lỗi dạng `{"error":{"code":"event_full","message":"Event Full — Registration is unavailable because all slots have been taken"}}`. Đề xuất 401 thiếu phiên, 403 thiếu quyền hoặc sai owner, 404 tài nguyên không thấy, 409 event_full, registration_closed, event_cancelled hoặc stale_cycle, 422 input sai. TC-37 yêu cầu 403 cho Organizer khác và Student gọi roster, 401 cho khách.
- UI phân biệt Pending Confirmation, Registered, Rejected Full, Cancelled by User, Cancelled by Organizer. Pending nêu rõ chưa giữ ghế. Mất phản hồi thì hiện kết quả chưa xác định và nút tải lại. Phân biệt từ chối ngay vì Event Full với Pending đã nhận rồi bị RejectedFull. Export roster cần quyết định riêng.

## 4. Đặc tả DB gửi Sơn

Theo PA3 §5.2.13–14 và §5.3.2. PK dùng BIGINT GENERATED BY DEFAULT AS IDENTITY như identity.py. Tất cả cột bắt buộc trừ from_status. Dùng TEXT + CHECK cho ParticipationStatus với đúng năm giá trị `PendingConfirmation`, `Registered`, `RejectedFull`, `CancelledByUser`, `CancelledByOrganizer`.

### 4.1 participations · một bản ghi hiện tại cho mỗi cặp

| Cột | PostgreSQL | Ràng buộc và ý nghĩa |
|---|---|---|
| id | BIGINT | PK, giữ ổn định qua lần đăng ký lại |
| user_id | BIGINT | FK users.id, chủ cặp |
| event_id | BIGINT | FK events.id |
| cycle_no | INTEGER | CHECK ≥ 1, chỉ tăng khi chấp nhận một cycle mới |
| status | TEXT | CHECK ParticipationStatus |
| requested_at | TIMESTAMPTZ | Thời điểm nhận cycle hiện tại. Dùng cho FIFO, giữ nguyên khi duyệt hoặc hủy |
| changed_at | TIMESTAMPTZ | Thời điểm transition mới nhất được chấp nhận |

- UNIQUE (user_id, event_id) áp dụng xuyên trạng thái. Tránh join trực tiếp history khi đếm ghế.
- ix_participations_event_state trên (event_id, status, id).
- ix_participations_pending_fifo trên (event_id, requested_at, id) WHERE status = 'PendingConfirmation'.

### 4.2 participation_changes · lịch sử nối tiếp qua mọi cycle

| Cột | PostgreSQL | Ràng buộc và ý nghĩa |
|---|---|---|
| id | BIGINT | PK tự sinh |
| participation_id | BIGINT | FK participations.id |
| cycle_no | INTEGER | CHECK ≥ 1, cycle tại thời điểm ghi |
| change_no | INTEGER | CHECK ≥ 1, số thứ tự xuyên cycle |
| from_status | TEXT | NULL chỉ lần chấp nhận đầu tiên, còn lại CHECK ParticipationStatus |
| to_status | TEXT | CHECK ParticipationStatus |
| occurred_at | TIMESTAMPTZ | Giờ server của transition |

UNIQUE (participation_id, change_no). Ghi append-only. Ví dụ một người có lịch sử (cycle, change) lần lượt (1,1) Registered, (1,2) CancelledByUser, (2,3) Registered. Bản ghi hiện tại chỉ chiếm một ghế. Khi nhận schema, kiểm migration upgrade/downgrade, FK, CHECK, UNIQUE và index trên DB test riêng.

## 5. Bảng quyết định đăng ký và chuyển trạng thái

### 5.1 Quyết định theo thứ tự cho UC-10

| Điều kiện | Hành động | ΔA | Notice |
|---|---|---:|---|
| Chưa xác thực hoặc tài khoản mất quyền | Từ chối trước khi trả dữ liệu riêng | 0 | — |
| Current Pending hoặc Registered, gửi lặp | Trả trạng thái hiện tại | 0 | — |
| Event Cancelled hoặc không Published | Từ chối theo quyền xem event | 0 | — |
| t ≥ C với yêu cầu mới | Registration Closed | 0 | — |
| A ≥ capacity với yêu cầu mới, mọi loại tài khoản | Event Full, không tạo pair hoặc cycle | 0 | — |
| Còn ghế, t < C, có MSSV | Registered ngay | +1 | N1 |
| Còn ghế, t < C, thiếu MSSV và t < R | PendingConfirmation | 0 | — |
| Còn ghế, R ≤ t < C, thiếu MSSV | Nhận Pending rồi xử lý FIFO ngay sau commit | 0 rồi 0/+1 | Theo kết quả FIFO |

### 5.2 State transition

| Trước | Trigger và điều kiện | Sau | ΔA | Notice |
|---|---|---|---:|---|
| Chưa có cặp | Lần đầu hợp lệ | Registered hoặc Pending, cycle=1 | +1/0 | N1 nếu Registered |
| CancelledByUser hoặc RejectedFull | Yêu cầu mới hợp lệ trước C, còn ghế | Registered hoặc Pending, cycle +1 | +1/0 | N1 nếu Registered |
| Pending | t ≥ R, Published, đến lượt và còn ghế | Registered | +1 | N1 |
| Pending | t ≥ R, Published, đến lượt và hết ghế | RejectedFull | 0 | PendingFullFailure |
| Pending | Chủ rút đúng cycle trước xử lý, kể cả t ≥ C | CancelledByUser | 0 | N2 |
| Registered | Chủ hủy đúng cycle, t < C | CancelledByUser | −1 | N2 |
| Pending hoặc Registered | Organizer hủy event hợp lệ | CancelledByOrganizer | 0/−1 | N4 do Events ghi |
| Bất kỳ | Sai chủ, cycle cũ, hủy lặp hoặc hủy Registered tại/sau C | Giữ nguyên, không thêm history | 0 | — |

### 5.3 FIFO và các mốc thời gian

Duyệt theo requested_at ASC rồi id ASC dưới khóa. Đọc lại Published, R, số ghế và các hàng còn Pending. Nếu chưa tới hạn hoặc đã hủy thì bỏ qua. Đã tới hạn thì xác nhận lần lượt tới khi đầy, từ chối hết phần còn lại. Mỗi Pending được quyết định đúng một lần. Khởi động lại và scheduler cùng dùng tick. Đo riêng độ trễ lịch gọi và thời gian thông báo sau commit.

| PA4 | Dữ liệu UTC+7 với S = 20/01/2030 09:00 | Kiểm chứng |
|---|---|---|
| TIME-A | C = R = 17/01 09:00 | C−1 giây cho tạo mới/hủy Registered. Từ C chặn cả hai. Pending cũ bắt đầu được xử lý tại R. |
| TIME-B | C = 16/01 09:00 < R | Nhận Pending tại C−1 giây. Chặn yêu cầu mới tại C+1 giây. R−1 giây chưa duyệt. Tại R vẫn xử lý, A tăng 1 → 2 và có một N1. |
| TIME-C | C = 18/01 09:00 > R | Capacity 3, A=1. P1 trước R được xử lý tại R. P2 đến R+1 giờ được xử lý ngay, cuối cùng A=3. Nếu đầy ngay khi P2 đến, từ chối tạo mới. |

## 6. Tích hợp F06, F07 và Events

Đề xuất `record_outcome(tx, key, recipients, notice)` trong transaction của caller. Với F04, recipients chứa user_id của cặp, event_id bắt buộc, sender_id null. Dùng NoticeData gồm kind, event_id, sender_id, subject, body. Đề nghị F06 cung cấp template và xác nhận cách xử lý trùng key.

- Khóa đề xuất `participation:{participation_id}:{cycle_no}:{change_no}:{kind}`. Dùng ID sau flush, commit một lần. Retry cùng transition dùng lại key. Thông báo và recipient có ràng buộc duy nhất theo đặc tả F06.
- N1 khi Registered, N2 khi hủy hoặc rút hợp lệ, PendingFullFailure cho Pending đã nhận rồi bị đầy với nội dung “Registration unsuccessful — Event full”. N4 do Events phụ trách. Không gửi N1 cho Pending hay RejectedFull.
- F07 khóa event rồi review, đếm lại Registered khi duyệt revision. Nếu proposed_capacity < A thì chặn áp dụng. Sau khi thay đổi giờ bắt đầu, tick kiểm R theo dữ liệu Published hiện hành dưới khóa. Nếu revision ảnh hưởng các Pending đã nhận, cần Lead xác nhận chính sách thời gian chi tiết.
- Event Details lấy trạng thái chính người xem. N3 và N8 dùng đúng tập Registered theo quy tắc F06. Khi hủy event, chụp tập Registered và Pending trước chuyển trạng thái để gửi N4.

## 7. Ma trận kiểm thử đồng thời

PostgreSQL 15, mỗi worker có session và connection riêng. Chụp baseline trước barrier, ghi kết quả từng caller, đợi tất cả kết thúc, đọc lại từ kết nối độc lập. Mọi ca kiểm A, pair, cycle, history, outcome_key và recipient. Deadlock, timeout hoặc lỗi chưa xử lý đều phải ghi nhận.

| Kịch bản | Dữ liệu và thao tác | Kết quả bắt buộc |
|---|---|---|
| TC-60 P1/P2 | EV-D capacity 2, ORG-03 giữ 1 ghế. N=5 rồi 10 Student ở C−1 giây, 20 lượt mới mỗi N | Mỗi lượt đúng 1 thắng, N−1 Event Full, tổng 2 pair, một N1 mới, bên thua không có pair |
| TC-27 P3 | STU-02 gửi cùng request qua hai session | Cả hai thấy cùng trạng thái, đúng 1 pair, 1 transition, 1 N1 |
| TC-25/89 | Hai tick đồng thời, còn 2 ghế, 3 Pending, có timestamp bằng nhau | Hai người đầu theo FIFO Registered, người cuối RejectedFull. Lặp tick không sinh hiệu ứng mới |
| TC-65 | C đã qua, Pending còn 1 ghế. Rút và release cùng lúc | Rút trước thì N2, ghế giữ nguyên. Release trước thì Registered + N1, hủy sau C bị từ chối |
| TC-71/89 | Đăng ký hoặc release tranh với revision giảm capacity tới A | Nếu xác nhận trước, chặn giảm dưới A. Nếu giảm trước, chặn request mới hoặc từ chối Pending khi xét đủ điều kiện |
| TC-106 và biến thể đồng thời | Hủy event tranh với tick | Sau hủy không có Registered. Chỉ transition thành công mới có notice. Khi hủy thắng trước, tick không sinh N1 |
| TC-95-A/B | Hook lỗi sau ghi pair/history, trước commit của đăng ký hoặc hủy | Hook đúng một lần, kết nối mới thấy dữ liệu ban đầu, không còn notice mồ côi |

## 8. Truy vết tới test và đầu mối tích hợp

| FR / NFR | UC và hàm | Màn hình | TC PA4 liên quan |
|---|---|---|---|
| FR-24 | UC-10 request_participation | 04/05 | 24-A/B, 58, 60, 61, 106 |
| FR-25 | UC-10 request_participation, process_due | 04/05 | 25, 59, 62–64 |
| FR-26, NFR-02 | UC-10/18 tick, process_due, decide_review | 04/12 | 26, 60, 65, 71, 89, 115 |
| FR-27 | UC-10 replay | 04/05 | 27, 66 |
| FR-28 | UC-10 lý do từ chối | 04/05 | 28, 58, 61, 106 |
| FR-29 | UC-11 cancel_participation | 04/06 | 29, 65, 67, 107 |
| FR-30 | UC-10/11 kiểm C | 04/06 | 30, 58, 63, 67 |
| FR-31 | UC-10 cycle mới | 04/05 | 31, 66 |
| FR-32 | UC-10/11 trạng thái và tải lại | 04/05/06 | 32, 62, 98 |
| FR-33 | UC-12 registrants | 10 | 33 |
| FR-34 | UC-12 tìm và lọc | 10 | 34 |
| FR-35 | UC-12 summary | 10 | 35 |
| FR-36 | UC-13 my_registrations, UC-05 details | 06/04 | 36 |
| FR-37 | UC-11/12/13 owner và principal | 04/06/10 | 37, 107 |
| FR-38/42, NFR-08 | UC-17 record_outcome | 07 | 38, 42, 62, 95-A/B |

### 8.1 Cô lập dữ liệu và teardown

- Dữ liệu đầu vào dùng fixture theo từng hàm. Mỗi ca tạo User mới, event là snapshot bất biến. Fixture hết vòng đời khi kết thúc ca, không ghi DB. Kiểm độc lập bằng cách đổi tên actor ở một lượt rồi xác nhận lượt sau nhận tên gốc.
- Khi tích hợp, mỗi lượt cấp event và actor riêng, ghi lại ID đã tạo. Dựng trạng thái qua service thật với Clock điều khiển được. EV-L đi qua cancel_event với lý do Venue unavailable, chỉ TC-106 P5 dùng bản ghi phòng vệ trực tiếp.
- Với nhiều session đã commit, chờ worker kết thúc, đóng session rồi thu dọn trong finally bằng transaction riêng theo ID của lượt. Gỡ hook và override Clock kể cả khi assertion lỗi. Dọn recipient trước message, history trước pair, rồi liên kết/review, event và actor do lượt đó tạo theo FK. Kiểm không còn row thuộc lượt và fixture đối chứng còn nguyên. Cần schema thật để kiểm chứng teardown DB.

## 9. Các quyết định chờ phản hồi

| Issue | Người phối hợp | Cần chốt |
|---|---|---|
| [#99](https://github.com/ltnghia2422-bit/CampusHub/issues/99) | Trung Nghĩa | Kiểu tx, chữ ký, template, key và retry của record_outcome |
| [#100](https://github.com/ltnghia2422-bit/CampusHub/issues/100) | Sơn | Nhánh DB, migration và constraints/index §4 |
| [#101](https://github.com/ltnghia2422-bit/CampusHub/issues/101) | Trọng Nghĩa cùng Quân | Bản PA3, nhánh base, API §3, cách xử lý sau R, chia sẻ khóa với F07 và kế hoạch code |
