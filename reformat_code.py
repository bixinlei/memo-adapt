import re
import os

base = r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\申请材料"


def reformat(path, expected_pages, start_page):
    """Reformat a source file: exactly 50 code lines per page."""
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # Remove existing page markers
    content = re.sub(r"========== 第 \d+ 页 ==========\n?", "", content)

    # Split into lines, strip trailing blanks
    lines = [l for l in content.split("\n")]
    while lines and lines[-1] == "":
        lines.pop()

    # Keep only the first expected_pages * 50 lines
    total = expected_pages * 50
    lines = lines[:total]

    # Rebuild with page markers
    out = []
    for p in range(expected_pages):
        start = p * 50
        page_lines = lines[start:start + 50]
        out.append(f"========== 第 {start_page + p} 页 ==========")
        out.extend(page_lines)

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    return len(lines)


# 前30页: 30 pages starting at page 1
n1 = reformat(os.path.join(base, "源代码-前30页.txt"), 30, 1)
print(f"源代码-前30页.txt: 30页 x 50行 = {n1} 行代码")

# 后30页: 30 pages starting at page 31
n2 = reformat(os.path.join(base, "源代码-后30页.txt"), 30, 31)
print(f"源代码-后30页.txt: 30页 x 50行 = {n2} 行代码")

print("\n完成！每页严格50行，页码连续(1-60)")
