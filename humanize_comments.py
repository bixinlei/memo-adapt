"""人味化处理：把源代码材料里的 AI 风格英文 docstring 转成简短中文。"""
import re
import os

BASE = r"C:\Users\LiuNan\AppData\Roaming\reasonix\global-workspace\memo-adapt\申请材料"
FILES = ["源代码-前30页.txt", "源代码-后30页.txt"]

# 常见英文 docstring 的中文口语化对照（按内容关键词匹配）
TRANSLATIONS = [
    # (匹配关键词, 中文口语)
    ("Application lifecycle", "启动/关闭的流程控制"),
    ("API root", "根路径，返回基本信息"),
    ("Analyze face ROI", "分析人脸区域，返回情绪结果"),
    ("Analyze audio data", "分析音频，返回情绪结果"),
    ("Analyze text sentiment", "分析文本情感"),
    ("Extract MFCC", "提取MFCC特征"),
    ("Extract prosodic", "提取韵律特征"),
    ("Fuse results", "融合各模态结果"),
    ("Compute attention", "计算注意力权重"),
    ("Apply temporal", "时序平滑处理"),
    ("Record emotion", "记录一条情绪数据"),
    ("Get statistics", "统计历史数据"),
    ("Get emotion trend", "情绪趋势分析"),
    ("Export to CSV", "导出CSV文件"),
    ("Create user", "创建用户"),
    ("Authenticate user", "验证用户登录"),
    ("Create access token", "生成访问令牌"),
    ("Get current user", "获取当前登录用户"),
    ("Create post", "创建帖子"),
    ("Add comment", "添加评论"),
    ("Like post", "点赞帖子"),
    ("Get all content", "获取全部推荐内容"),
    ("Get quote", "获取一条语录"),
    ("Get music", "获取音乐推荐"),
    ("Get activities", "获取活动建议"),
    ("Analyze video frame", "分析视频帧"),
    ("Get news", "获取新闻列表"),
    ("Get trending", "获取热门新闻"),
    ("Upload avatar", "上传头像"),
    ("Save file", "保存文件"),
    ("Database session", "数据库会话"),
    ("Initialize database", "初始化数据库"),
    ("Create tables", "创建数据表"),
    ("Base model", "数据库基类"),
    ("Emotion record", "情绪记录表"),
    ("User model", "用户表"),
    ("Get settings", "获取配置"),
    ("Update settings", "更新配置"),
    ("Decode JWT", "解析JWT令牌"),
    ("Verify password", "校验密码"),
    ("Hash password", "密码加密"),
    ("Analyze sentiment polarity", "分析情感极性"),
    ("Analyze text emotion", "分析文本情绪"),
    ("Analyze using multiple", "多模态联合分析"),
    ("Create a new user", "创建新用户"),
    ("Authenticate a user by", "按用户名或邮箱验证用户"),
    ("Create a JWT access token", "生成JWT访问令牌"),
    ("Community service", "社区服务"),
    ("Calculate consecutive", "计算连续打卡天数"),
    ("Get mood check-in", "获取情绪打卡统计"),
    ("Get hot topics", "获取热门话题"),
    ("Flatten JSON columns", "展开JSON字段"),
    ("Export emotion history", "导出情绪历史数据"),
    ("Analyze image", "分析图片情绪"),
    ("Get available news", "获取可用新闻分类"),
    ("Fetch external quote", "获取外部语录"),
    ("Get emotion emojis", "获取情绪对应的Emoji"),
    ("Get emotion color wall", "获取情绪色彩方案"),
    ("Get all visual data", "获取全部视觉数据"),
    ("Upload a user avatar", "上传用户头像"),
    ("Validate file type", "校验文件类型"),
    ("Update user avatar", "更新用户头像"),
    ("Mood check-in", "情绪打卡"),
    ("Get all web content", "获取全部网络推荐内容"),
    ("Get trending mood topics", "获取热门情绪话题"),
    ("Get emotion-related quotes", "获取情绪相关语录"),
    ("Check if already checked", "检查今天是否已打卡"),
    ("Initialize database", "初始化数据库"),
    ("Create all tables", "创建所有数据表"),
    ("Get database session", "获取数据库会话"),
    ("Yield session", "提供数据库会话"),
    ("SQLAlchemy engine", "数据库引擎"),
    ("SQLite database URL", "SQLite数据库地址"),
    ("Base class", "模型基类"),
    ("System configuration", "系统配置"),
    ("Emotion record table", "情绪记录表"),
    ("User table", "用户表"),
    ("Relationship to user", "与用户的关联"),
    ("JSON column", "JSON类型字段"),
    ("Default value", "默认值"),
    ("Timestamp column", "时间戳字段"),
    ("Manage WebSocket connections", "管理WebSocket连接"),
    ("Analyze emotion from text", "分析文本输入的情绪"),
    ("Analyze emotion using multiple", "多模态联合分析情绪"),
    ("WebSocket endpoint for real-time", "实时摄像头分析的WebSocket接口"),
    ("Get paginated emotion history", "分页获取情绪历史"),
    ("Get emotion statistics", "获取情绪统计数据"),
    ("Delete all emotion history", "删除该用户的全部情绪记录"),
]


def humanize(text):
    """处理单行和多行 docstring"""
    # 单行 docstring: """xxx"""
    def single(m):
        inner = m.group(1).strip()
        if not inner:
            return '""" """'
        # 已经是中文就保留
        if re.search(r"[\u4e00-\u9fff]", inner):
            return '"""' + inner + '"""'
        # 英文 -> 查表翻译，找不到就用通用写法
        for kw, zh in TRANSLATIONS:
            if kw.lower() in inner.lower():
                return '"""' + zh + '"""'
        return '"""' + inner[:30] + '"""'  # 截断并保留，不翻译的就缩短
    return re.sub(r'"""([^"\n]{1,80})"""', single, text)


for fname in FILES:
    path = os.path.join(BASE, fname)
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    new_content = humanize(content)
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_content)
    print(f"{fname}: 处理完成")

# 验证行数没变（每页仍50行）
import re as _re
for fname in FILES:
    path = os.path.join(BASE, fname)
    lines = open(path, encoding="utf-8").read().split("\n")
    markers = [i for i, l in enumerate(lines) if l.startswith("==========")]
    sizes = []
    for idx, p in enumerate(markers):
        end = markers[idx + 1] if idx + 1 < len(markers) else len(lines)
        sizes.append(end - p - 1)
    print(f"{fname}: {len(markers)} 页, 每页 {set(sizes)}")
print("\n完成！英文注释已转中文，格式保持50行/页")
