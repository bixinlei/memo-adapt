import os

files = [
    r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\backend\main.py",
    r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\backend\app\api\emotion.py",
    r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\backend\app\services\community_service.py",
    r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\backend\app\services\web_service.py",
    r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\frontend\src\views\Dashboard.vue",
    r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\frontend\src\stores\emotion.js",
]

for path in files:
    if not os.path.exists(path):
        print("skip:", os.path.basename(path))
        continue
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    if "bixinlei" in content[:600]:
        print("already:", os.path.basename(path))
        continue

    if path.endswith(".py"):
        header = "# Author: bixinlei\n# Date: 2026-07-30\n"
        # 插入到文件最顶部（docstring 之前或之后都行，简单起见直接放最前面）
        content = header + content
    elif path.endswith(".vue"):
        content = "<!-- Author: bixinlei -->\n" + content
    elif path.endswith(".js"):
        content = "// Author: bixinlei\n" + content

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("added:", os.path.basename(path))

print("\n完成")
