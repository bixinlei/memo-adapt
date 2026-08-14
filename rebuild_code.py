import os
import re

BASE = r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt"
PROJECT = os.path.join(BASE, "backend")
OUT = os.path.join(BASE, "申请材料")


def read_file(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        print(f"  [skip] {path}: {e}")
        return ""


# ── 收集后端核心代码（前30页用）────────────────────────────
backend_files = [
    os.path.join(PROJECT, "main.py"),
    os.path.join(PROJECT, "app", "services", "emotion_service.py"),
    os.path.join(PROJECT, "app", "services", "auth_service.py"),
    os.path.join(PROJECT, "app", "services", "community_service.py"),
    os.path.join(PROJECT, "app", "api", "emotion.py"),
    os.path.join(PROJECT, "app", "api", "auth.py"),
    os.path.join(PROJECT, "app", "api", "community.py"),
    os.path.join(PROJECT, "app", "api", "config.py"),
]

# ── 收集前端代码（后30页用）────────────────────────────────
frontend_files = [
    os.path.join(BASE, "frontend", "src", "stores", "emotion.js"),
    os.path.join(BASE, "frontend", "src", "stores", "user.js"),
    os.path.join(BASE, "frontend", "src", "api", "index.js"),
    os.path.join(BASE, "frontend", "src", "router", "index.js"),
    os.path.join(BASE, "frontend", "src", "components", "MoodChart.vue"),
    os.path.join(BASE, "frontend", "src", "components", "MoodTrend.vue"),
    os.path.join(BASE, "frontend", "src", "components", "RelaxGuide.vue"),
    os.path.join(BASE, "frontend", "src", "components", "Sidebar.vue"),
    os.path.join(BASE, "frontend", "src", "components", "Navbar.vue"),
    os.path.join(PROJECT, "app", "schemas.py"),
    os.path.join(PROJECT, "app", "database.py"),
    os.path.join(PROJECT, "app", "models.py"),
    os.path.join(PROJECT, "app", "config.py"),
]


def build_code_pages(file_list, start_page, page_count):
    """Read files, merge, split into 50-line pages."""
    merged = []
    for fp in file_list:
        code = read_file(fp)
        if code:
            merged.append(code)
    # Remove page-marker remnants if any
    text = "\n".join(merged)
    text = re.sub(r"========== 第 \d+ 页 ==========\n?", "", text)
    lines = [l for l in text.split("\n")]
    # Strip leading/trailing blanks, dedupe consecutive blanks to single
    cleaned = []
    prev_blank = False
    for l in lines:
        if l.strip() == "":
            if not prev_blank:
                cleaned.append("")
            prev_blank = True
        else:
            cleaned.append(l)
            prev_blank = False
    while cleaned and cleaned[-1] == "":
        cleaned.pop()

    total_needed = page_count * 50
    # Use the first total_needed lines (deduped blanks make real code dense)
    cleaned = cleaned[:total_needed]

    out = []
    for p in range(page_count):
        start = p * 50
        page_lines = cleaned[start:start + 50]
        if not page_lines:
            break
        out.append(f"========== 第 {start_page + p} 页 ==========")
        out.extend(page_lines)

    return "\n".join(out), len(cleaned)


# ── 生成前30页（第1-30页）────────────────────────────────
content1, used1 = build_code_pages(backend_files, 1, 30)
with open(os.path.join(OUT, "源代码-前30页.txt"), "w", encoding="utf-8") as f:
    f.write(content1)
print(f"源代码-前30页.txt: 使用了 {used1} 行代码 (后端核心)")

# ── 生成后30页（第31-60页）────────────────────────────────
content2, used2 = build_code_pages(frontend_files, 31, 30)
with open(os.path.join(OUT, "源代码-后30页.txt"), "w", encoding="utf-8") as f:
    f.write(content2)
print(f"源代码-后30页.txt: 使用了 {used2} 行代码 (前端+数据库)")

print("\n完成！已从原始项目代码重新生成")
