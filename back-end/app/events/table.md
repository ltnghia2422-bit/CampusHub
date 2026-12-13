# Đặc tả thông tin các bảng CSDL cần tạo — Module Events (F02, F03, FR-52)

> **Gửi:** Nguyễn Trường Sơn (phụ trách DB chính)  
> **Người đề xuất:** Lưu Trọng Nghĩa (`24127463`) — Module `events`  
> **Mục đích:** Mô tả chi tiết các bảng dưới dạng thông tin nghiệp vụ (không phải SQL schema) để Trường Sơn tổng hợp và đưa vào CSDL chính, tránh xung đột khi tạo bảng.

---

## 1. Bảng Sự kiện (Events)

Lưu thông tin chính của từng sự kiện trong toàn bộ vòng đời (nháp, chờ duyệt, bị từ chối, đã công bố, đã hủy).

- **Mã sự kiện**: định danh duy nhất của sự kiện.
- **Người tạo / Đơn vị tổ chức**: liên kết đến tài khoản người dùng sở hữu sự kiện.
- **Tiêu đề sự kiện**: tên hiển thị của sự kiện (bắt buộc).
- **Mô tả chi tiết**: nội dung giới thiệu sự kiện (bắt buộc).
- **Địa điểm tổ chức**: nơi diễn ra sự kiện (bắt buộc).
- **Thời gian bắt đầu**: ngày giờ bắt đầu sự kiện (hiển thị theo múi giờ Việt Nam `Asia/Ho_Chi_Minh`).
- **Thời gian kết thúc**: ngày giờ kết thúc sự kiện (phải sau thời gian bắt đầu).
- **Sức chứa tối đa**: tổng số chỗ cho phép đăng ký (lớn hơn 0).
- **Thời điểm đóng đăng ký (cutoff)**: hạn chót đăng ký/chỉnh sửa; mặc định trước giờ bắt đầu 72 giờ, nằm trong khoảng 24–168 giờ trước giờ bắt đầu.
- **Đường dẫn ảnh bìa**: liên kết ảnh minh họa sự kiện (không bắt buộc).
- **Trạng thái sự kiện**: một trong 5 trạng thái — Nháp (`Draft`), Chờ duyệt (`PendingApproval`), Bị từ chối (`Rejected`), Đã công bố (`Published`), Đã hủy (`Cancelled`).
- **Phiên bản dữ liệu (version)**: số nguyên tăng dần mỗi lần cập nhật để chống ghi đè đồng thời (optimistic locking).
- **Lý do hủy sự kiện**: nội dung lý do bắt buộc nhập khi Organizer hủy sự kiện đã công bố (có thể để trống nếu chưa hủy).
- **Thời điểm hủy**: ngày giờ sự kiện bị hủy (có thể để trống nếu chưa hủy).
- **Thời điểm tạo**: ngày giờ tạo bản ghi sự kiện.

**Yêu cầu tra cứu / ràng buộc cần lưu ý:**

- Cần tối ưu tìm kiếm danh sách sự kiện đang ở trạng thái **Đã công bố** sắp xếp theo thời gian bắt đầu tăng dần (phục vụ trang Khám phá đạt `P95 <= 1s`).
- Cần tối ưu truy vấn danh sách sự kiện của một **Người tạo** lọc theo trạng thái và thời gian bắt đầu (phục vụ trang `My Events`).

---

## 2. Bảng Thẻ danh mục đã duyệt (Tags)

Lưu danh mục các thẻ (tag) chính thức được hệ thống công nhận (bao gồm 10 tag mặc định ban đầu và các tag được Admin duyệt thêm).

- **Mã thẻ**: định danh duy nhất của thẻ.
- **Tên thẻ**: tên hiển thị của thẻ (không được trùng nhau khi bỏ khoảng trắng hai đầu và không phân biệt chữ hoa/thường).
- **Thời điểm tạo**: ngày giờ thẻ được tạo hoặc được duyệt đưa vào danh mục.

**Yêu cầu ràng buộc:**

- Không cho phép 2 thẻ trùng tên sau khi chuẩn hóa (bỏ khoảng trắng đầu/cuối + viết thường).

---

## 3. Bảng Liên kết Sự kiện – Thẻ (Event Tags)

Lưu quan hệ nhiều–nhiều giữa sự kiện hiện tại và các thẻ đã được duyệt.

- **Mã sự kiện**: liên kết đến bảng Sự kiện.
- **Mã thẻ**: liên kết đến bảng Thẻ danh mục đã duyệt.

**Yêu cầu tra cứu / ràng buộc:**

- Mỗi cặp (Mã sự kiện, Mã thẻ) là duy nhất (không gắn trùng cùng một thẻ cho cùng một sự kiện).
- Cần tối ưu truy vấn lọc danh sách sự kiện theo một hoặc nhiều thẻ.

---

## 4. Bảng Đề xuất Thẻ mới (Tag Requests)

Lưu các yêu cầu đề xuất thẻ mới từ Organizer gửi lên để Admin xem xét duyệt hoặc từ chối (FR-52).

- **Mã yêu cầu**: định danh duy nhất của đề xuất.
- **Người đề xuất**: liên kết đến tài khoản Organizer gửi yêu cầu.
- **Tên thẻ đề xuất**: tên thẻ mà Organizer muốn thêm mới.
- **Trạng thái yêu cầu**: một trong 3 trạng thái — Đang chờ (`Pending`), Đã duyệt (`Approved`), Bị từ chối (`Rejected`).
- **Thời điểm gửi đề xuất**: ngày giờ Organizer tạo yêu cầu.
- **Người quyết định**: liên kết đến tài khoản Admin xử lý yêu cầu (để trống khi còn `Pending`).
- **Ghi chú quyết định**: lý do duyệt hoặc từ chối bắt buộc do Admin nhập khi xử lý.
- **Thời điểm quyết định**: ngày giờ Admin duyệt/từ chối.
- **Mã thẻ được tạo**: liên kết đến thẻ mới trong bảng Thẻ danh mục nếu yêu cầu được duyệt (để trống nếu bị từ chối hoặc đang chờ).

---

## 5. Bảng Yêu cầu Duyệt & Chỉnh sửa Sự kiện (Event Reviews)

Lưu các lượt gửi duyệt sự kiện lần đầu (`InitialSubmission`) và các bản đề xuất chỉnh sửa cho sự kiện đã công bố (`PublishedRevision`) mà không làm thay đổi ngay bản đang hiển thị công khai.

- **Mã lượt duyệt**: định danh duy nhất của bản gửi duyệt.
- **Mã sự kiện**: liên kết đến sự kiện tương ứng trong bảng Sự kiện.
- **Loại yêu cầu duyệt**: Gửi duyệt lần đầu (`InitialSubmission`) hoặc Bản chỉnh sửa sự kiện đã công bố (`PublishedRevision`).
- **Trạng thái duyệt**: Chờ duyệt (`PendingReview`), Đang duyệt (`InReview`), Đã duyệt (`Approved`), Bị từ chối (`Rejected`).
- **Phiên bản sự kiện gốc**: phiên bản (`version`) của sự kiện tại thời điểm tạo yêu cầu duyệt.
- **Phiên bản bản duyệt**: số phiên bản nội bộ của bản ghi duyệt.
- **Nội dung đề xuất (snapshot các trường sự kiện)**: tiêu đề đề xuất, mô tả đề xuất, địa điểm đề xuất, thời gian bắt đầu đề xuất, thời gian kết thúc đề xuất, sức chứa đề xuất, thời điểm đóng đăng ký đề xuất, đường dẫn ảnh bìa đề xuất.
- **Thời điểm gửi duyệt**: ngày giờ Organizer gửi yêu cầu.
- **Người duyệt**: liên kết đến tài khoản Admin xử lý (để trống nếu chưa nhận duyệt).
- **Ghi chú duyệt**: lý do duyệt/từ chối từ Admin.
- **Thời điểm quyết định**: ngày giờ Admin ra quyết định.
- **Thời điểm vô hiệu hóa**: ngày giờ bản duyệt bị hủy hiệu lực (ví dụ khi sự kiện bị Organizer hủy trong lúc còn bản chỉnh sửa đang mở).

**Yêu cầu ràng buộc:**

- Tại một thời điểm, mỗi sự kiện chỉ được phép có **tối đa 1 yêu cầu duyệt đang mở** (trạng thái `PendingReview` hoặc `InReview` và chưa bị vô hiệu hóa).

---

## 6. Bảng Liên kết Bản duyệt – Thẻ (Review Tags)

Lưu danh sách thẻ đi kèm với từng lượt gửi duyệt / bản chỉnh sửa trong bảng Yêu cầu Duyệt Sự kiện.

- **Mã lượt duyệt**: liên kết đến bảng Yêu cầu Duyệt Sự kiện.
- **Mã thẻ**: liên kết đến bảng Thẻ danh mục đã duyệt.

**Yêu cầu ràng buộc:**

- Mỗi cặp (Mã lượt duyệt, Mã thẻ) là duy nhất.

---

## 7. Ghi chú về các bảng liên kết từ module khác (Events cần đọc/cập nhật phối hợp)

Module `events` không sở hữu các bảng dưới đây nhưng cần phối hợp sử dụng chung trong CSDL:

1. **Bảng Tham gia sự kiện (Participations)** _(module `registrations`)_:
   - Đọc số lượng người đang ở trạng thái `Registered` để tính số chỗ còn trống (`capacity - registered_count`).
   - Kiểm tra người dùng hiện tại đã từng có bản ghi tham gia sự kiện hay chưa (để cho phép xem chi tiết sự kiện đã `Cancelled` và trả trạng thái tham gia).
   - Cập nhật hàng loạt các bản ghi đang ở trạng thái `Registered` hoặc `PendingConfirmation` sang `CancelledByOrganizer` khi hủy sự kiện.
2. **Bảng Lịch sử thay đổi tham gia (Participation Changes)** _(module `registrations`)_:
   - Ghi nhận lịch sử chuyển trạng thái khi sự kiện bị Organizer hủy.
3. **Bảng Thông báo (Notification Messages & Notifications)** _(module `notifications`)_:
   - Ghi thông báo loại `N4` trong cùng một giao dịch khi hủy sự kiện.
4. **Bảng Theo dõi Organizer (Organizer Follows)** _(module `auth` / `registrations`)_:
   - Kiểm tra người dùng hiện tại (có MSSV) có đang theo dõi đơn vị tổ chức sự kiện hay không để hiển thị trên màn hình chi tiết sự kiện.
