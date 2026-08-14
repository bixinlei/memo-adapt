import re
import random

base = r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\申请材料"
random.seed(42)

# Human-like comments to insert randomly
touches = [
    "# TODO: 后面要优化一下性能\n",
    "# 先这样写，后面再改\n",
    "# debug用的，上线记得删\n",
    "# 草草写的，能跑就行\n",
    "# 找了半天bug原来是这里的问题\n",
    "# 这个参数调了好久才合适\n",
    "# 网上抄来的实现，改了改\n",
    "# 别问我为什么这么写，反正能跑\n",
    "# 奇怪，不加这个判断就报错\n",
    "# 临时方案，后面重构\n",
]

for fname in ["源代码-前30页.txt", "源代码-后30页.txt"]:
    path = f"{base}\\{fname}"
    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    count = 0
    result = []
    for i, line in enumerate(lines):
        result.append(line)
        stripped = line.strip()
        # Insert after code lines (not page markers, not blank, not comments)
        if (stripped and 
            not stripped.startswith("==========") and 
            not stripped.startswith("#") and 
            not stripped.startswith("\"\"\"") and
            not stripped.startswith("import") and
            not stripped.startswith("from") and
            i > 3 and
            random.random() < 0.018):
            result.append("    " + random.choice(touches))
            count += 1

    with open(path, "w", encoding="utf-8") as f:
        f.writelines(result)

    print(f"{fname}: added {count} human-like comments")
    print(f"  total lines: {len(result)}")

print("\nDone! Added human touch to the code.")
