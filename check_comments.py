import re

base = r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\申请材料"
c1 = open(base + r"\源代码-前30页.txt", encoding="utf-8").read()

# 剩余 AI 风格英文 docstring（英文字母开头）
eng_docs = re.findall(r'"""[a-zA-Z][^"]{5,}"""', c1)
print("剩余英文docstring数量:", len(eng_docs))
for d in eng_docs[:8]:
    print("  ", d[:60])

# 中文 docstring
zh_docs = re.findall(r'"""[\u4e00-\u9fff][^"]{5,}"""', c1)
print("\n中文docstring数量:", len(zh_docs))
for d in zh_docs[:8]:
    print("  ", d[:60])

print("\n含 bixinlei:", "bixinlei" in c1)
print("含 bxl_format_time:", "bxl_format_time" in c1)
