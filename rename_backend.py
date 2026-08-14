"""批量改造脚本：后端改名 + 同步所有引用处"""
import os
import re

BACKEND = r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\backend"

# 改名映射 (旧 -> 新)
RENAME = {
    "EMOTION_CATEGORIES": "EMO_TYPE_LIST",
    "EMOTION_MAPPING": "EMO_NAME_MAP",
    "FaceAnalyzer": "FaceEmotionNet",
    "VoiceAnalyzer": "VoiceEmotionNet",
    "TextAnalyzer": "TextEmotionNet",
    "WeightedFusion": "ScoreMerge",
    "AttentionFusion": "AttnMerge",
    "HistoryTracker": "MoodRecorder",
    "analyze_text": "analyze_user_text",
    "analyze_multimodal": "analyze_user_multimodal",
    "get_tracker": "get_mood_recorder",
    "reset_tracker": "clear_mood_records",
    "get_fusion_engine": "get_merge_engine",
    "EMOTION_CATEGORIES_EN": "EMO_TYPE_LIST_EN",
}

changed_files = []
for root, dirs, files in os.walk(BACKEND):
    for fname in files:
        if not fname.endswith(".py"):
            continue
        path = os.path.join(root, fname)
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception:
            continue
        new_content = content
        # 注意：先替换长的名字，避免子串冲突（如 EMOTION_CATEGORIES_EN 含 EMOTION_CATEGORIES）
        # 按长度降序替换
        for old, new in sorted(RENAME.items(), key=lambda x: -len(x[0])):
            new_content = new_content.replace(old, new)
        if new_content != content:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new_content)
            changed_files.append(fname)

print("已修改文件:")
for f in changed_files:
    print(f"  - {f}")
print(f"\n共修改 {len(changed_files)} 个文件")
