#!/usr/bin/env python3
"""Tạo nhãn, milestone và issue GitHub từ issues.json. Cần: Python 3, gh đã đăng nhập (gh auth login).
Dùng:  python create_github_issues.py            # chạy thử, chỉ in
       python create_github_issues.py --apply    # tạo thật
Chạy lại an toàn: issue đã có tiêu đề "[CH-xxx] ..." sẽ bị bỏ qua."""
import json, subprocess, sys, os
REPO = os.environ.get("REPO", "ltnghia2422-bit/CampusHub")
APPLY = "--apply" in sys.argv
here = os.path.dirname(os.path.abspath(__file__))
issues = json.load(open(os.path.join(here, "issues.json"), encoding="utf-8"))

def gh(*a, check=True):
    r = subprocess.run(["gh", *a], capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode: print("LỖI:", " ".join(a[:3]), r.stderr.strip()[:200])
    return r

labels = {"type:feature":"1d76db","type:task":"1d76db","type:defect":"b60205","type:test":"1d76db","type:docs":"1d76db","type:chore":"1d76db",
 "area:backend":"0e8a16","area:frontend":"0e8a16","area:db":"0e8a16","area:ci":"0e8a16","area:docs":"0e8a16",
 "prio:must":"d93f0b","prio:should":"d93f0b","prio:could":"d93f0b","blocked":"b60205","needs-design-change":"b60205","phase:0":"fbca04","needs-triage":"ededed",
 "epic:E0-nen-tang":"5319e7","epic:F01":"5319e7","epic:F02":"5319e7","epic:F03":"5319e7","epic:F04":"5319e7","epic:F05":"5319e7",
 "epic:F06":"5319e7","epic:F07":"5319e7","epic:E8-chat-luong":"5319e7","epic:E9-trien-khai":"5319e7"}
mss = {"M0":"M0 Nền tảng","M1":"M1 Danh tính và lát cắt đầu","M2":"M2 Khám phá và đăng ký","M3":"M3 Thông báo và vòng đời","M4":"M4 Chất lượng","M5":"M5 Triển khai và PA5"}
owners = {"S":"Trường Sơn","L":"Lưu Trọng Nghĩa","A":"Nhựt Anh","T":"Trung Nghĩa","Q":"Anh Quân"}

if APPLY:
    for n, c in labels.items():
        gh("api","-X","POST",f"repos/{REPO}/labels","-f",f"name={n}","-f",f"color={c}",check=False)
    for t in mss.values():
        gh("api","-X","POST",f"repos/{REPO}/milestones","-f",f"title={t}",check=False)
    existing = gh("issue","list","-R",REPO,"--state","all","--limit","500","--json","title","--jq",".[].title").stdout.splitlines()
else:
    existing = []

made = 0
for i in issues:
    title = f"[{i['id']}] {i['title']}"
    if any(e.startswith(f"[{i['id']}]") for e in existing):
        print("bỏ qua (đã có):", title); continue
    body = (f"**Milestone:** {i['ms']} · **Chủ việc:** {owners.get(i['owner'], i['owner'])} · **Cỡ:** {i['size']}\n"
            f"**Phụ thuộc:** {i['dep']}\n**Truy vết:** {i['trace']}\n\n### Tiêu chí chấp nhận\n{i['ac']}\n\n"
            "### Definition of Done\nTest, lint (ruff/mypy hoặc eslint/tsc), CI xanh, ≥1 reviewer, ghi AI-LOG, không lệch PA2/PA3 "
            "(xem docs/management/ke-hoach/00-ke-hoach-tong-the.md mục 4.3).\n\nJira: (điền SCRUM-xx sau khi import CSV)")
    if not APPLY:
        print("sẽ tạo:", title, "|", mss[i['ms']], "|", ", ".join(i['labels'])); continue
    args = ["issue","create","-R",REPO,"-t",title,"-b",body,"-m",mss[i['ms']]]
    for l in i["labels"]: args += ["-l", l]
    r = gh(*args)
    if r.returncode == 0: made += 1; print("đã tạo:", r.stdout.strip())
print(f"Xong. {'Đã tạo ' + str(made) if APPLY else 'Chạy thử ' + str(len(issues)) + ' issue; thêm --apply để tạo thật'}.")
