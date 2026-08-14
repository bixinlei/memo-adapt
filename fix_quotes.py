import re

path = r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\frontend\src\components\NewsFeed.vue"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# Fix Chinese-style single quotes inside JS single-quoted strings
# Pattern: Chinese text'Chinese text'Chinese text inside a JS string
# These are ASCII ' used as Chinese quotes

# Find all lines with the pattern
lines = content.split("\n")
fixed_lines = []
for i, line in enumerate(lines):
    # Count single quotes - if odd number in a line with Chinese chars, likely has Chinese quotes
    # Simple approach: replace known patterns
    if "'风云七号'" in line:
        line = line.replace("'风云七号'", "'风云七号'")
    if "'双碳'" in line:
        line = line.replace("'双碳'", "'双碳'")
    fixed_lines.append(line)

content = "\n".join(fixed_lines)

# Actually, let me just read the raw content and do string replacements
# The issue is specific: ASCII single quotes used as Chinese quotation marks
# inside JS single-quoted strings

# Strategy: find all instances where a ' is preceded by a Chinese char and followed by Chinese chars
# and replace with \u300C \u300D
import unicodedata

def is_chinese(c):
    return 'CJK' in unicodedata.name(c, '') or 'FULLWIDTH' in unicodedata.name(c, '')

result = []
i = 0
while i < len(content):
    if content[i] == "'":
        # Check if this is a Chinese-style quote
        # Look at surrounding context within the same line
        line_start = content.rfind('\n', 0, i)
        if line_start == -1:
            line_start = 0
        line_end = content.find('\n', i)
        if line_end == -1:
            line_end = len(content)
        line = content[line_start:line_end]
        
        # If previous char is Chinese and next few chars are Chinese, likely a Chinese quote
        prev_char = content[i-1] if i > 0 else ''
        next_chars = content[i+1:i+5]
        
        if prev_char and is_chinese(prev_char) and next_chars and is_chinese(next_chars[0]):
            # This is a Chinese left quote
            result.append('\u300C')
            i += 1
            continue
        elif prev_char and is_chinese(prev_char) and i+1 < len(content) and content[i+1] in ".,，。；：)）」":
            # This might be a Chinese right quote? Actually no, this is complex
            pass
    
    result.append(content[i])
    i += 1

content = ''.join(result)

# Also fix paired Chinese quotes - find pairs
# Simpler approach: use regex to find 'X...X' patterns where X is Chinese
fixed = re.sub(r"'([\u4e00-\u9fff][\u4e00-\u9fff\w]*)'", r'\u300C\1\u300D', content)

with open(path, "w", encoding="utf-8") as f:
    f.write(fixed)

print("Fixed")
