# Auth Module (`back-end/app/auth`)

## 1. Giới thiệu
Thư mục `auth/` triển khai phân hệ xác thực, phân quyền người dùng và quản lý vai trò trong dự án CampusHub (Tính năng cốt lõi **F01** và một phần **F07**).

## 2. Thành viên phụ trách
* **Nguyễn Trường Sơn** (`24127233`) — Core Back-end Developer

## 3. Trách nhiệm & Chức năng chính
* **Đăng ký tài khoản (`UC-01`):**
  * Đăng ký tài khoản người dùng với email, họ tên, mật khẩu.
  * Đăng ký công khai **không nhận** MSSV hay quyền Organizer/Admin; tạo tài khoản Active quyền thấp nhất (PA2 FR-01, FR-02). Chỉ Admin gán MSSV chưa dùng trong danh sách hợp lệ (`eligible_students`).
* **Đăng nhập hệ thống (`UC-02`):**
  * Kiểm tra thông tin xác thực, cấp phát JWT Access Token (thời hạn $\le 60$ phút).
* **Đăng xuất & Thu hồi Token (`UC-20`):**
  * Xử lý vô hiệu hóa phiên làm việc, thu hồi token trên server.
* **Phân quyền Role-Based Access Control (RBAC):**
  * Các vai trò: Sinh viên có MSSV, Người dùng thông thường, Ban tổ chức (Organizer), Quản trị viên (Admin).
  * Dependency kiểm tra quyền: `get_current_user`, `require_student`, `require_organizer`, `require_admin`.
* **Quản lý quyền Organizer (`UC-03`, `UC-19`):**
  * Gửi yêu cầu cấp quyền Organizer, Admin duyệt/thu hồi quyền Organizer.

## 4. Đã có (#111): xác thực và kiểm quyền

```text
auth/
├── principal.py      # Principal (bất biến, không chứa quyền), AccountView
├── repository.py     # đọc users, token_revocations
├── service.py        # IdentityService
├── dependencies.py   # FastAPI dependency
├── adapters.py       # khớp hợp đồng của events/ và registrations/
└── router.py         # /api/auth (chưa có endpoint, thuộc F01)
```

| Tình huống | HTTP | `error.code` |
|---|---|---|
| Không có header `Authorization` ở endpoint bắt buộc đăng nhập | 401 | `not_authenticated` |
| Header sai dạng; token sai, hết hạn, đã thu hồi; user không còn | 401 | `invalid_token` |
| Tài khoản Disabled | 403 | `account_disabled` |
| Thiếu quyền hoặc không phải chủ | 403 | `forbidden` |

Endpoint đăng nhập không bắt buộc: không có header là khách (`None`); có header nhưng token hỏng vẫn trả 401.

## 5. Cách tích hợp

### Quy tắc chung
- Thao tác **ghi hoặc chuyển trạng thái**: gọi `IdentityService.require_active / require_organizer / require_owner / require_admin(tx, principal[, owner_id])` **bên trong** giao dịch nghiệp vụ, **sau** khi đã khóa dòng sự kiện. Các hàm này không commit.
- Các hàm này đọc lại tài khoản và danh sách thu hồi mỗi lần gọi, nhưng **không khóa dòng `users`**: thay đổi quyền commit sau lần kiểm và trước khi giao dịch nghiệp vụ commit sẽ không bị chặn.
- `require_owner` yêu cầu quyền Organizer hiện hành **và** là chủ sự kiện (PA3 C5). Đường chỉ đọc "My Events" của Organizer cũ không đi qua hàm này.

### Registrations (`registrations/router.py`)
```python
from app.auth.adapters import RegistrationsIdentity
from app.auth.dependencies import get_current_principal, get_identity_service

current_principal = get_current_principal  # thay placeholder 503

# trong registration_service():
#   identity=RegistrationsIdentity(identity)  với identity lấy từ Depends(get_identity_service)
```

### Events (`events/router.py`)
```python
from app.auth.dependencies import (
    get_event_identity,
    get_event_principal,
    get_optional_event_principal,
)

get_current_user = get_event_principal  # thay placeholder 501
get_optional_user = get_optional_event_principal
# EventService / TagService: identity=get_event_identity()
```

Để `mypy` chấp nhận, Events cần khai báo **2** thuộc tính chỉ đọc, vì `Principal` bất biến (`EventPrincipalProtocol` kế thừa `user_id` từ `tags.PrincipalProtocol`):

```python
# events/tags.py, PrincipalProtocol
    @property
    def user_id(self) -> int: ...

# events/service.py, EventPrincipalProtocol
    @property
    def student_id(self) -> str | None: ...
```

`get_event_identity()` kiểm trên ảnh chụp quyền lấy ở đầu request. Đủ cho đường đọc; đường ghi phải theo "Quy tắc chung" (Events truyền `Tx`). `cancel_event` đã có `Tx`; các đường ghi khác của Events đang tự `commit` trên session riêng, phải chuyển sang `transaction(store)` trước khi gọi được `require_*`. `EventPrincipal` cũng là một `Principal`, nên truyền thẳng vào `require_*(tx, …)` được.
