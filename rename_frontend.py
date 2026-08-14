"""批量改造脚本：前端组件改名 + 同步引用"""
import os

FRONTEND = r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\frontend\src"

# 组件文件重命名映射
FILE_RENAME = {
    "EmotionRadar.vue": "MoodChart.vue",
    "EmotionTimeline.vue": "MoodTrend.vue",
    "BreathingGuide.vue": "RelaxGuide.vue",
}

# 代码内名字替换映射（标签名 + import）
NAME_RENAME = {
    "EmotionRadar": "MoodChart",
    "EmotionTimeline": "MoodTrend",
    "BreathingGuide": "RelaxGuide",
}

# 1. 重命名组件文件
components_dir = os.path.join(FRONTEND, "components")
for old, new in FILE_RENAME.items():
    old_path = os.path.join(components_dir, old)
    new_path = os.path.join(components_dir, new)
    if os.path.exists(old_path) and not os.path.exists(new_path):
        os.rename(old_path, new_path)
        print(f"重命名: {old} -> {new}")

# 2. 全局替换所有 .vue/.js 文件中的引用
changed = []
for root, dirs, files in os.walk(FRONTEND):
    for fname in files:
        if not (fname.endswith(".vue") or fname.endswith(".js")):
            continue
        path = os.path.join(root, fname)
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception:
            continue
        new_content = content
        for old, new in NAME_RENAME.items():
            new_content = new_content.replace(old, new)
        if new_content != content:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new_content)
            changed.append(fname)

print("引用更新文件:")
for f in changed:
    print(f"  - {f}")
print(f"\n共更新 {len(changed)} 个文件")
