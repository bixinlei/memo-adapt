import re

path = r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\backend\app\services\news_service.py"
content = open(path, "r", encoding="utf-8").read()

# Find all Chinese-style quoted phrases inside Python strings and replace with single quotes
# Pattern: within a Python string, find "xxx" (double quotes around Chinese text)
# Strategy: replace known problematic patterns
fixes = [
    ('共建"一带一路"的标志性品牌', "共建'一带一路'的标志性品牌"),
    ('"沉思"大模型', "'沉思'大模型"),
    ('"嘉年华2.0"', "'嘉年华2.0'"),
    ('"山海经·重启"', "'山海经·重启'"),
    ('"沉思"', "'沉思'"),
    ('"一带一路"', "'一带一路'"),
]

for old, new in fixes:
    content = content.replace(old, new)

open(path, "w", encoding="utf-8").write(content)
print("Fixed")
