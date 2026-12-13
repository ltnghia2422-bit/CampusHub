# Test Cases — Quản lý Tag, Tìm kiếm & Lọc Sự kiện (Tập trung UX / UI)

> Chỉ bao gồm các ca kiểm thử ảnh hưởng trực tiếp đến trải nghiệm và thao tác của người dùng (Sinh viên/Khách, Organizer, Admin).

---

## 1. Luồng Organizer đề xuất Tag mới & Nhận kết quả

| ID | Tên ca kiểm thử | Bước thực hiện (UX/UI) | Kết quả mong đợi |
|---|---|---|---|
| **TC-TAG-01** | Organizer gửi đơn đề xuất tag mới thành công | Organizer nhập tên tag mới (vd: `AI Robotics`) và nhấn gửi đơn (`POST /api/organizer/tag-requests`). | Hệ thống báo gửi thành công (`201`), trạng thái đơn là `Pending`; tag chưa xuất hiện ngay trong danh sách chọn; Admin nhận được thông báo mới trên trang chủ. |
| **TC-TAG-02** | Organizer đề xuất tag trùng tên đã có (không phân biệt hoa/thường, khoảng trắng) | Organizer nhập `  drl  ` (trong khi `DRL` đã tồn tại) và nhấn gửi. | Hệ thống từ chối (`409`) và hiển thị thông báo rõ ràng rằng tag này đã tồn tại. |
| **TC-TAG-03** | Organizer gửi trùng đơn đang chờ duyệt | Organizer gửi lại tên tag mình đã đề xuất và vẫn đang ở trạng thái `Pending`. | Hệ thống từ chối (`409`) và báo đã có đơn chờ duyệt cho tag này, tránh spam thông báo tới Admin. |
| **TC-TAG-04** | Organizer nhập tên tag rỗng / chỉ có khoảng trắng | Organizer để trống hoặc nhập `"   "` rồi nhấn gửi. | Form/API báo lỗi xác thực (`422`), không cho gửi đơn. |
| **TC-TAG-05** | Người dùng không phải Organizer/Admin gửi đề xuất tag | Sinh viên thường gọi chức năng đề xuất tag. | Hệ thống chặn thao tác (`403 Forbidden`) và hiển thị thông báo không có quyền. |

---

## 2. Luồng Admin duyệt đơn & Quản lý Tag (Thêm / Sửa / Xóa)

| ID | Tên ca kiểm thử | Bước thực hiện (UX/UI) | Kết quả mong đợi |
|---|---|---|---|
| **TC-ADM-01** | Admin nhận thông báo & duyệt (Approve) đơn xin tag | Trên trang chủ Admin, Admin mở thông báo đơn `Pending`, nhập ghi chú duyệt (`decision_note`) và nhấn **Approve**. | Đơn chuyển sang `Approved`; tag mới xuất hiện ngay trong danh sách tag hệ thống (`GET /api/tags`); Organizer nhận được thông báo đã duyệt kèm ghi chú. |
| **TC-ADM-02** | Admin từ chối (Deny) đơn xin tag | Admin mở đơn `Pending`, nhập lý do từ chối và nhấn **Deny**. | Đơn chuyển sang `Rejected`; tag **không** được thêm vào danh sách; Organizer nhận được thông báo từ chối kèm lý do. |
| **TC-ADM-03** | Admin quên nhập ghi chú quyết định khi Approve/Deny | Admin để trống ô `decision_note` và nhấn Approve hoặc Deny. | Hệ thống báo lỗi (`422`), yêu cầu nhập ghi chú trước khi xác nhận. |
| **TC-ADM-04** | Admin thêm tag trực tiếp thành công | Tại trang quản lý tag, Admin nhập tên tag mới (vd: `Hackathon`) và nhấn **Thêm** (`POST /api/admin/tags`). | Tag được tạo ngay (`201`) và hiển thị trong danh sách tag công khai mà không cần qua bước duyệt. |
| **TC-ADM-05** | Admin sửa tên tag thành công | Admin chọn tag `Hackathon`, đổi tên thành `AI Hackathon` và nhấn **Lưu** (`PUT /api/admin/tags/{id}`). | Tên tag được cập nhật (`200`) và hiển thị tên mới nhất quán ở danh sách tag và các sự kiện liên quan. |
| **TC-ADM-06** | Admin sửa tên tag bị trùng với tag khác | Admin đổi tên tag `Workshop` thành `seminar` (đã tồn tại). | Hệ thống từ chối (`409`) và báo tên tag đã tồn tại, giữ nguyên tên cũ. |
| **TC-ADM-07** | Admin xóa tag thành công | Admin chọn xóa một tag và xác nhận (`DELETE /api/admin/tags/{id}`). | Tag biến mất khỏi danh sách (`204`), không còn xuất hiện trong bộ lọc checkbox của người dùng. |
| **TC-ADM-08** | Non-Admin cố tình truy cập/thao tác quản lý tag | Organizer hoặc Sinh viên gọi thêm/sửa/xóa tag hoặc duyệt đơn. | Hệ thống chặn (`403 Forbidden`) và không thay đổi dữ liệu. |

---

## 3. Luồng Tìm kiếm (`#tags`), Lọc (Checkbox) & Sắp xếp (Sort)

| ID | Tên ca kiểm thử | Bước thực hiện (UX/UI) | Kết quả mong đợi |
|---|---|---|---|
| **TC-SRC-01** | Tìm kiếm sự kiện theo quy ước `#tag` | Người dùng gõ `#DRL` vào ô tìm kiếm (`GET /api/events?q=%23DRL`). | Hệ thống tự tách `#DRL` làm bộ lọc tag và trả về đúng các sự kiện đã xuất bản có gắn tag `DRL`. |
| **TC-SRC-02** | Kết hợp tìm kiếm `#tag` và từ khóa thường | Người dùng gõ `#Workshop Python` vào ô tìm kiếm. | Hệ thống lọc đồng thời sự kiện có tag `Workshop` **VÀ** khớp từ khóa `Python`. |
| **TC-SRC-03** | Lọc sự kiện bằng nhiều ô tick (checkbox) | Người dùng tick cùng lúc 2 ô `DRL` và `Technology` (`tag_ids=1&tag_ids=6`). | Danh sách chỉ hiển thị các sự kiện thỏa **đồng thời** cả 2 tag (điều kiện `AND`). Bỏ tick thì danh sách cập nhật lại ngay. |
| **TC-SRC-04** | Sắp xếp danh sách sự kiện (`sort_by`) | Người dùng đổi kiểu sắp xếp trên dropdown (vd: Sắp diễn ra sớm nhất `starts_at_asc`, Mới tạo `created_at_desc`, Còn nhiều chỗ nhất `remaining_seats_desc`). | Thứ tự thẻ sự kiện thay đổi đúng theo tiêu chí đã chọn; giữ nguyên các bộ lọc đang áp dụng. |
| **TC-SRC-05** | Tìm kiếm & sắp xếp danh sách Tag | Admin hoặc người dùng gõ `#work` hoặc `work` vào ô tìm tag (`GET /api/tags?q=%23work&sort_by=name_desc`). | Trả về các tag khớp (vd: `Workshop`) đúng thứ tự sắp xếp, không phân biệt hoa/thường và không lỗi khi có dấu `#`. |
| **TC-SRC-06** | Tìm kiếm/lọc không có kết quả phù hợp | Người dùng tick kết hợp nhiều tag hoặc gõ từ khóa không khớp sự kiện nào. | Trả về danh sách rỗng (`items: []`, `total: 0`, `total_pages: 0`) để UI hiển thị trạng thái trống (Empty State) thân thiện, không văng lỗi. |
