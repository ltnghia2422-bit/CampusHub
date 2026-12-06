# Rà soát tài liệu onboarding, issue #97

Ngày 2026-12-06. Nhánh docs/rewrite-onboarding. [Issue](https://github.com/ltnghia2422-bit/CampusHub/issues/97). Báo cáo khám phá ngắn đã gửi người giao việc trước khi sửa. File này lưu kiểm kê và bằng chứng chi tiết; không nghiệm thu G0 hoặc sửa PA.

## Cập nhật theo phản hồi trên cùng PR #98

START-HERE hiện có khung 10 dòng, tổng 100 dòng và phần dưới khung 85 dòng, giữ bảng từ vựng/bảng mã và sơ đồ. Mục “Làm code bám PA” có năm bước: FR/UC từ issue, checklist câu PA2, ánh xạ PA3, test có mã TC thật từ PA4 và cột “câu PA2 → test → kết quả” trong bảng AC của PR; PA không rõ thì ghi DEVIATIONS hoặc hỏi Team Lead, không tự đoán. Ví dụ hiện hành là CH-003/#3, đã đọc trực tiếp ngày 2026-12-06: open, cỡ S, không ghi phụ thuộc; chỉ minh họa, không thực thi. Mô tả #74 trong các lượt kiểm dưới đây là lịch sử của bản đầu, không còn là ví dụ hiện hành.

Đã bỏ khẳng định squash bắt buộc ở START-HERE, ADR-006 và process; ghi thực tế ba merge commit và phần Team Lead cần chốt trong DEVIATIONS. Sau khi thêm mục bám PA, lượt kiểm trên 56 tài liệu có 216 liên kết tương đối, không lỗi đường dẫn/chữ hoa thường; kiểm năm bước PA, số dòng, hai bảng và khung 10 dòng đều đạt. Kết quả CI đúng commit mới ghi trên PR, không dùng lần chạy cũ thay thế.

## Tiến độ và bằng chứng

| Bước | Kết quả / giới hạn | Bằng chứng |
|---|---|---|
| 1. Khám phá trước sửa | Đã khảo sát repo và nguồn truy cập được; ghi riêng nguồn thiếu | Git status/remote, bảng nguồn và kiểm chứng dưới đây |
| 2. Báo cáo trước sửa | Đã gửi trước chỉnh sửa, có cấu trúc đề xuất và điểm cần Team Lead xác nhận | Comment phạm vi/kế hoạch trên #97 và báo cáo trong phiên |
| 3. Viết lại | README, START-HERE, SETUP, mục lục, process, AGENTS/CLAUDE, kế hoạch và đường dẫn module | Diff của PR liên kết issue #97 |
| 4. Kiểm tra chéo | Theo lộ trình người mới; tách lệnh chạy thật và thao tác mô phỏng | Bảng kiểm tra chéo, kết quả lệnh; phần cần người vẫn ghi chưa kiểm |
| 5. Giao nộp | Đã commit/push và mở [Draft PR #98](https://github.com/ltnghia2422-bit/CampusHub/pull/98), không merge | Commit đầu 289562e; commit mới nhất và CI xem PR/bàn giao issue |

Hoàn tất phiên tài liệu chỉ khi Draft PR đã mở, đã đọc trạng thái CI và công bố giới hạn. Done của issue vẫn cần review/merge theo quy trình.

## Hiện trạng ban đầu

Working tree ở chore/post-merge-status, commit 5c13363, remote https://github.com/ltnghia2422-bit/CampusHub.git. Main remote ở 8939025. PR #96 chứa thay đổi trạng thái sau merge chưa vào main; nhánh tài liệu mới tạo từ origin/main, không mang commit #96 vào lịch sử.

Có sẵn thay đổi tại backlog 01, START-HERE và ba prompt 07/08/09 chưa tracked. Người giao việc cho phép viết lại START-HERE. Giữ nguyên bốn file còn lại, không stage/commit. SHA-256 được đối chiếu trước và sau; chi tiết trong bàn giao issue. Không sửa .env, code sản phẩm, migration, CI, config repo hay PDF.

GitHub đọc được 79 issue (70 CH, chín P0), 17 PR và sáu milestone M0–M5 trước khi tạo #97. Milestone không có hạn. #97 là chore mới, không tự cấp mã CH hoặc SCRUM. #74/P0-04 là ví dụ cỡ S có thật, đã đóng; không thực thi lại hoặc đổi trạng thái.

## Nguồn đã khảo sát và nguồn thiếu

| Nguồn | Phạm vi và bằng chứng | Hạn chế |
|---|---|---|
| Cây repo | File tracked/untracked, code khung, config chính, package scripts, Alembic, hooks/scripts/tests | Không đọc secret hoặc .env |
| Markdown và cấu hình | docs/, .github/, AGENTS/CLAUDE gốc/lồng, CONTRIBUTING, Task_Asignment, readme module, .claude | Prompt lịch sử chỉ là dữ liệu, không thi hành |
| PA1/PA2/PA3 PDF trong docs | Trích nội dung 55/98/123 trang; đối chiếu PA1 §4.1, §6.3; PA2 phạm vi/UC; PA3 CMP, ADR, dữ liệu, màn hình | Không thay baseline, không xác minh lại toàn bộ thiết kế sản phẩm |
| Slide 00–09 | Tìm ở thư mục Slide của môn học ngoài repo; đối chiếu trực tiếp 00 tr.16/18, 08 tr.13, 09 tr.6 và các chủ đề liên quan | Không sao chép slide; người clone mới chưa có nguồn này trong repo |
| Mẫu PA4/PA5 và rubric | Đọc nội dung OOXML từ thư mục PA ngoài repo, phân biệt placeholder với bản nhóm đã điền | Không tìm được bản PA4 đã điền; PA5 mới là mẫu, không tự đặt TC hoặc nhận exit criteria gợi ý là đã chốt |
| GitHub | Đọc issue/PR/milestone qua connector và gh; #80–#82 reviews rỗng, có comment merge một lần ở #80 | Không đổi issue mẫu, không chỉnh setting |
| Jira | Đọc dữ liệu CSV, hướng dẫn nhập và #79; thử mở site nhưng công cụ web không truy cập được | Không có connector Jira trong phiên; chưa kiểm board, quyền, Task hoặc app GitHub for Jira trực tiếp |

Slide/mẫu ngoài repo được nhận diện theo tên file, không đưa đường dẫn máy cá nhân thành dependency của hướng dẫn. Đề nghị Team Lead cung cấp nguồn được phép chia sẻ. Thao tác GitHub tham khảo [GitHub Hello World](https://docs.github.com/en/get-started/using-github/hello-world); quy trình review/merge vẫn theo PA1 và process của nhóm.

## Kiểm kê tài liệu

Bảng dùng nhóm đường dẫn khi các file cùng mục đích; mỗi file trong nhóm đã được xét, không xóa file. “Gộp” nghĩa nội dung chung chuyển về nguồn chính, file cũ giữ lối vào hoặc lịch sử.

| Đường dẫn | Độc giả / mục đích | Vấn đề ban đầu | Xử lý |
|---|---|---|---|
| readme.md | Mọi người, hiểu và chạy | Dài, mô tả dự kiến như đã có, trộn shell | Sửa ngắn, dẫn SETUP; giữ tên file thật |
| CONTRIBUTING.md | Thành viên, cửa vào quy trình | Quá ngắn cho người chưa dùng GitHub | Dẫn START-HERE/process, tránh chép quy tắc |
| AGENTS.md | Coding agent, quy tắc chung | Lệnh lặp, nguồn phân tán | Sửa mệnh lệnh, 88 dòng, dẫn process/TESTING |
| CLAUDE.md | Claude, nạp quy tắc | Có quy tắc riêng sau import | Chỉ giữ @AGENTS.md; chuyển giải thích công cụ về workflow |
| back-end/AGENTS.md, CLAUDE.md | Agent backend | Quy tắc riêng đã ngắn | Giữ; dẫn mục 7 gốc vẫn hợp lệ |
| front-end/AGENTS.md, CLAUDE.md | Agent frontend | Quy tắc riêng đã ngắn | Giữ; không sinh bộ luật mới |
| Task_Asignment.md | Nhóm, phân công | Cloud, UC và trách nhiệm có chỗ lệch PA | Giữ phân công, thêm ghi chú dẫn nguồn/sai khác |
| docs/START-HERE.md | Người mới | Bản local có khái niệm nhưng thiếu thao tác, owner và lỗi | Viết lại có sự cho phép; sau phản hồi rút gọn và dùng ví dụ #3 còn mở, chỉ đọc |
| docs/README.md, SETUP.md | Người mới, tra cứu và chạy | Chưa có | Thêm mục lục theo nhu cầu và hướng dẫn PowerShell |
| docs/DEVIATIONS.md | Team Lead/reviewer | Sai khác rải rác, dễ bị coi đã duyệt | Thêm sổ bằng chứng và điểm chờ |
| docs/ONBOARDING-AUDIT.md | Reviewer | Chưa có kiểm kê/kiểm chứng tập trung | Thêm báo cáo này |
| docs/PA1-ProjectProposal-Plan_final.pdf | Nhóm, kế hoạch baseline | Khác local/peer review/thư mục | Giữ nguyên, ghi sai khác ngoài PA |
| docs/PA2-SoftwareRequirementsSpecification.pdf | Nhóm, yêu cầu baseline | Một số readme module ghi sai UC | Giữ nguyên, lấy tiêu đề §7 làm chuẩn |
| docs/PA3-SoftwareDesign.docx.pdf | Nhóm, thiết kế baseline | Nhiều readme chép lại thiếu chính xác | Giữ nguyên, gộp bản đồ vào ARCHITECTURE |
| docs/ARCHITECTURE.md | Developer, bản đồ code | Chưa phân biệt rõ khung và dự kiến | Sửa hiện trạng, gộp phần chỉ đường module |
| back-end/app/{auth,core,events,models,notifications,registrations}/readme.md | Developer module | Sáu file lặp đặc tả, UC/trạng thái/tên bảng sai hoặc chưa có | Gộp bản đồ sang ARCHITECTURE, giữ sáu lối vào |
| front-end/src/{admin,auth,events,notifications,registrations,ui}/readme.md | Developer UI | Sáu file mô tả cả phần chưa cài, có chi tiết suy diễn | Gộp bản đồ sang ARCHITECTURE, giữ sáu lối vào |
| docs/TESTING.md | Developer/tester | Lệnh chỉ trỏ AGENTS, thiếu DB/cwd rõ | Là nguồn lệnh, giải thích skip và CI |
| docs/STATUS.md | Nhóm/agent tiếp theo | Main còn ghi #80 chưa merge | Cập nhật theo GitHub, ghi #96 cùng sửa file |
| docs/traceability.md | BA/tester | FR có issue dễ bị hiểu là tính năng hoàn tất | Giữ file sinh; giải thích giới hạn ở mục lục/TESTING |
| docs/ai-usage/AI-LOG.md | Nhóm/giảng viên | Ví dụ AI-007 có thể nhầm entry thật | Thêm AI-008 của #97, để người điền kiểm chứng |
| docs/adr/ADR-006-repo-workflow.md | Team Lead | Vẫn Proposed dù workflow đã dùng | Giữ Proposed, thêm bằng chứng còn chờ, không tự Accept |
| docs/process/issue-workflow.md | Người/agent | Thiếu owner, xử lý lỗi, Draft PR chưa rõ | Sửa thao tác, điều kiện và quy ước, giữ gate |
| docs/process/definition-of-ready-done.md | Người/agent | Merge/bàn giao và Done chưa tách rõ | Làm rõ trước/sau merge; sai khác chưa duyệt chưa đủ DoD |
| docs/process/review.md | Tác giả/reviewer | Thiếu cách yêu cầu review và điều kiện người merge | Sửa trách nhiệm và điều kiện |
| docs/process/handoff.md | Chủ việc/người nhận | Đồng bộ Jira chưa rõ ai làm, lúc nào | Làm rõ comment, STATUS/AI-LOG trong PR, quyền Jira |
| docs/process/blocker-protocol.md | Chủ việc | Chưa nêu người hỗ trợ hoặc thiếu quyền nhãn | Bổ sung owner và báo lỗi có bằng chứng |
| docs/process/change-request.md | Nhóm | Dễ coi nhãn sai khác là đủ phê duyệt | Dẫn PA1, giữ đánh giá và biểu quyết |
| docs/management/ke-hoach/README.md | Nhóm | Thiếu lối phân biệt lịch sử/hiện hành | Thêm mục lục và nguồn |
| docs/management/ke-hoach/00-ke-hoach-tong-the.md | Team Lead | Lặp process, SCRUM branch, Testing/Bug và cloud cũ | Gộp quy trình sang process; giữ bản đồ, lịch sử trong Git |
| docs/management/ke-hoach/01-danh-sach-issue.md | Nhóm, backlog | Có sửa local bỏ cloud chưa commit; cột AC còn cloud | Giữ nguyên, không đưa thay đổi sẵn có vào PR |
| docs/management/ke-hoach/02-prompt-mau.md | Người điều khiển AI | Đặt cổng hỏi lại, tên nhánh và trạng thái cũ | Rút gọn, dẫn quy trình hiện hành |
| docs/management/ke-hoach/03-de-xuat-nen-tang-phase0.md | Nhóm, lịch sử và G0 | Đề xuất/số liệu cũ dễ bị hiểu hiện hành | Giữ nội dung, thêm nhãn lịch sử |
| docs/management/ke-hoach/04-AGENTS.md.draft | Agent/nhóm | Bản luật song song dễ lệch | Gộp về AGENTS, giữ file chỉ đường |
| docs/management/ke-hoach/05-prompt-thuc-thi-phase0.md | Nhóm, lịch sử | Quyền xóa/tạo và cổng cũ | Giữ, thêm cảnh báo lịch sử |
| docs/management/ke-hoach/06-prompt-claude-code-phase0.md | Nhóm, lịch sử | Lệnh thao tác một lần dễ chạy lại | Giữ, thêm cảnh báo lịch sử |
| docs/management/ke-hoach/07,08,09 prompt local | Người đang làm | Chưa tracked, quyền một lần | Không sửa/stage/commit |
| docs/management/weekly/README.md | Team Lead | Thiếu hạn theo PA1 và nguồn | Bổ sung chỉ dẫn, không tự tạo báo cáo tuần |
| scripts/import/README.md | Người quản trị backlog | Nói không ghi được GitHub, lệnh đường dẫn mơ hồ | Sửa quyền theo công cụ, đường dẫn gốc, tránh import trùng |
| scripts/import/issues.json, jira-import.csv | Người nhập | 79 dòng mỗi nguồn không chứng minh đã nhập Jira | Giữ; không áp dụng import |
| .github/ISSUE_TEMPLATE/{task,defect,change-request}.md | Người tạo issue | Quy định hiển thị phụ thuộc code/schema, không đổi trong #97 | Đọc, giữ; START-HERE dẫn cách dùng |
| .github/pull_request_template.md | Tác giả/reviewer | Cần hiểu Closes, bằng chứng và AI | Giữ; giải thích ở START-HERE/process |
| .github/CODEOWNERS | Người request review | Có owner tạm và thiếu tài khoản cộng tác | Giữ config, nói rõ không thay approval |
| .github/workflows/{ci,codeql}.yml, dependabot.yml | Nhóm, CI | Chưa có hệ thống link hướng dẫn cho người mới | Đọc và dẫn từ TESTING, giữ nguyên |
| .claude/skills/*, hooks/*, settings.json | Claude | Lệnh tắt/hook chưa giải thích ở nguồn chung | Giữ công cụ, chuyển giải thích về workflow |
| .editorconfig, .gitattributes, .gitignore, .env.example, docker-compose.yml | Developer, môi trường | Cần đọc trước hướng dẫn chạy | Giữ nguyên, không sửa config |
| back-end/pyproject.toml, alembic.ini, front-end/package*.json và config TS/Vite/ESLint/Prettier | Developer | Lệnh phải khớp config thật | Đọc và chạy kiểm chứng, không sửa |

## Kiểm chứng đã chạy

Các lệnh backend dùng Python của back-end/.venv để tránh alias Python lỗi; frontend dùng npm.cmd để tránh npm.ps1 bị chặn. Đây là cùng công cụ với lệnh trong TESTING, không sửa cấu hình.

| Lệnh / thao tác | Thư mục / môi trường | Kết quả thật |
|---|---|---|
| git status, branch, remote, ls-remote | Gốc repo; gh/git cần mạng ngoài sandbox | Đọc được working tree và main 8939025 |
| gh auth status | Sandbox ban đầu báo token invalid; chạy với quyền mạng đọc keyring | Xác thực TruongSn thành công, không đăng xuất/đổi token |
| python -m venv; pip install -e '<bản-sao-backend>[dev]' | Bản sao backend trong thư mục tạm, Python 3.13.11, không đổi venv repo | Tạo/cài thành công |
| npm ci | Bản sao package.json/lockfile trong thư mục tạm, Node 24.12.0/npm 11.6.2 | Thành công, 283 packages; có cảnh báo dependency, không cập nhật package |
| ruff check . | back-end | Đạt |
| ruff format --check . | back-end | 50 file đúng format |
| mypy app | back-end | Không lỗi, 32 source file |
| pytest | back-end, không nạp TEST_DATABASE_URL hoặc .env | 21 passed, 31 skipped; cảnh báo deprecation và cache permission. Chưa có integration local |
| npm run lint / format:check / typecheck | front-end | Cả ba đạt |
| npm test | front-end | Một file, một test passed |
| npm run build | front-end | Đạt, 39 module được chuyển đổi |
| python -m unittest discover -s scripts/tests | Gốc repo | Tám test passed |
| python scripts/trace.py | Gốc repo, không dùng --write | 53 FR Must có issue, không thiếu; chưa chứng minh pass TC |
| python scripts/status.py | Gốc repo, gh có mạng | Chạy được; M0 11/22 đóng; chỉ gợi ý phụ thuộc |
| Uvicorn --reload và HTTP GET /health | back-end, server local do phiên này khởi động | HTTP 200, status ok; không chạm DB |
| npm --prefix front-end run dev và HTTP GET / | Gốc repo, Vite local | HTTP 200, trang khung |
| docker compose --env-file .env.example config --quiet | Gốc repo, không đọc .env | Hợp lệ; ban đầu có cảnh báo không đọc được Docker config trong sandbox |
| alembic upgrade head --sql | back-end, DATABASE_URL giả chỉ dùng sinh SQL | Exit 0, SQL sinh được. Không kết nối DB |
| Kiểm Jira | Site nhóm, đọc qua web | Công cụ không truy cập được, không thay dữ liệu |

Một lần thử Alembic từ sai thư mục báo thiếu script_location; lần xem vài dòng SQL qua pipe bị ngắt sớm. Đã sửa cách kiểm: chạy toàn bộ ở back-end, lưu SQL tạm và lấy exit 0. Một lần ghi tài liệu qua pipeline gặp BOM/giới hạn dòng lệnh Windows, chưa ghi đè file; chuyển sang patch và kiểm nội dung sau ghi.

## Chưa kiểm chứng và điểm cần người

- Docker compose up/ps/createdb và migration upgrade/current/downgrade **online**: Docker engine dừng; chưa dùng DB thật hay dữ liệu thật.
- Luồng năm lệnh trên máy sạch có PostgreSQL 15; thử đúng Python 3.12/Node 22; các biến thể Linux/macOS.
- Sao chép/nạp .env thật: không thực hiện trong phiên, chỉ đối chiếu mẫu và kiểm bằng cấu hình giả an toàn.
- Claude /context, phiên Claude đầy đủ và nghiệm thu G0: ngoài bằng chứng hiện có, #72/#78 vẫn mở.
- Board Jira, Fix version/label, 70 CH và chín P0 nhập thực tế, khóa SCRUM, quyền và app đồng bộ.
- Review của người khác, phần người kiểm AI-LOG; phê duyệt baseline/ADR và các điểm trong DEVIATIONS.

## Kiểm tra chéo theo người mới

| Lượt đọc/thao tác | Thực tế hay mô phỏng | Điểm vấp và cách xử lý |
|---|---|---|
| README → START-HERE → SETUP | Đọc và chạy các lệnh an toàn nêu trên | Thiếu cài lần đầu, shell không khớp: tách SETUP, dùng PowerShell/npm.cmd/Python executable |
| Nhận #74, đọc AC/phụ thuộc | Chỉ đọc dữ liệu thật, mô phỏng các bước còn lại | #74 đã đóng và thuộc PR gộp Phase 0: ghi rõ không chạy lại và không coi thiếu peer review là chuẩn |
| Tạo nhánh, commit, mở Draft | Làm thật cho #97, không cho #74 | Nhánh gốc chứa #96 chưa merge: tạo từ origin/main, giữ dirty files |
| Tìm Jira/TC | Đọc nguồn, không ghi Jira | Thiếu key và PA4: không suy số, chỉ đúng nơi nhờ Team Lead |
| Stage và commit lần đầu | Đọc diễn tập, dùng thật cho #97 | Hướng dẫn ban đầu mới nêu quy ước nhưng thiếu lệnh git commit; thêm nhập đường dẫn/số issue thật, đọc diff rồi commit |
| Gộp tài liệu | Thực tế | Quy định lặp ở kế hoạch/prompt/module: dẫn về nguồn, giữ lịch sử |
| Xem CI/review/merge | Đọc trạng thái CI thật của Draft #98; review/merge chỉ mô phỏng trong hướng dẫn | Không tự approve/merge, không lấy CI xanh làm nghiệm thu |

Kiểm trên nội dung Git đã stage: 56 file Markdown/draft, 208 liên kết tương đối, không lỗi đường dẫn hoặc chữ hoa/thường; cả ba CLAUDE chỉ import. git diff --check đạt, kiểm thân PR bằng scripts/check_pr.problems không có lỗi. Bộ đọc cấu hình được kiểm với .env.example, không kết nối DB. Kết quả CI cuối cùng được ghi trên PR/issue; chỉ ghi đạt khi lần chạy tương ứng thực sự kết thúc.
