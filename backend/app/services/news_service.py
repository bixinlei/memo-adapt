"""News service - provides current news articles."""
import random
from datetime import datetime, timedelta

# 60 realistic news articles in Chinese covering multiple categories
NEWS_ARTICLES = [
    # ===== 时事要闻 =====
    {"id": 1, "title": "我国成功发射新一代载人运载火箭", "category": "时事要闻", "summary": "长征十号运载火箭在海南文昌航天发射场成功发射，标志着我国载人登月工程迈出关键一步。", "source": "新华社", "date": "2026-07-29", "image": "🚀", "hot": 98},
    {"id": 2, "title": "2026年夏季达沃斯论坛在天津闭幕", "category": "时事要闻", "summary": "来自100多个国家和地区的2000余名代表围绕'人工智能时代的可持续发展'主题展开深入讨论。", "source": "央视新闻", "date": "2026-07-28", "image": "🌐", "hot": 95},
    {"id": 3, "title": "全国多地迎来高温天气 气象台发布预警", "category": "时事要闻", "summary": "受副热带高压影响，华北、华东等多地气温突破40℃，气象部门提醒做好防暑降温工作。", "source": "中国天气网", "date": "2026-07-29", "image": "🌡️", "hot": 92},
    {"id": 4, "title": "中欧班列累计开行突破10万列", "category": "时事要闻", "summary": "自2011年首发以来，中欧班列已通达欧洲25个国家的200多个城市，成为共建'一带一路'的标志性品牌。", "source": "人民日报", "date": "2026-07-27", "image": "🚂", "hot": 88},
    {"id": 5, "title": "国际人工智能治理论坛在京举行", "category": "时事要闻", "summary": "多国代表共同探讨AI治理框架，发布人工智能伦理准则国际共识文件。", "source": "新华社", "date": "2026-07-26", "image": "🤖", "hot": 85},

    # ===== 科技 =====
    {"id": 6, "title": "华为发布下一代量子芯片麒麟9100", "category": "科技", "summary": "华为在深圳总部发布全新量子计算芯片，算力较上一代提升300%，功耗降低40%。", "source": "36氪", "date": "2026-07-29", "image": "💻", "hot": 96},
    {"id": 7, "title": "GPT-5正式发布 多模态能力大幅提升", "category": "科技", "summary": "OpenAI发布GPT-5模型，支持实时视频理解、3D生成和类人推理能力，引发行业热议。", "source": "科技日报", "date": "2026-07-28", "image": "🧠", "hot": 99},
    {"id": 8, "title": "国产大模型通过图灵测试 达到人类水平", "category": "科技", "summary": "清华团队研发的'沉思'大模型在多项认知测试中首次全面超越人类平均水平。", "source": "澎湃新闻", "date": "2026-07-27", "image": "🎯", "hot": 97},
    {"id": 9, "title": "全球首个6G试验网在北京建成", "category": "科技", "summary": "中国信通院宣布全球首个6G综合试验网在北京中关村建成，峰值速率可达1Tbps。", "source": "人民邮电报", "date": "2026-07-26", "image": "📡", "hot": 90},
    {"id": 10, "title": "脑机接口技术取得重大突破", "category": "科技", "summary": "浙江大学团队成功实现高位截瘫患者通过意念控制外骨骼机器人行走。", "source": "中国科学报", "date": "2026-07-25", "image": "🧬", "hot": 93},

    # ===== 财经 =====
    {"id": 11, "title": "A股三大指数全线上涨 沪指重回3500点", "category": "财经", "summary": "受利好消息提振，A股三大股指集体走强，两市成交额突破1.5万亿元。", "source": "证券时报", "date": "2026-07-29", "image": "📈", "hot": 87},
    {"id": 12, "title": "数字人民币跨境支付试点扩大至30国", "category": "财经", "summary": "中国人民银行宣布数字人民币跨境支付试点范围进一步扩大，覆盖全球主要贸易伙伴。", "source": "财新网", "date": "2026-07-28", "image": "💱", "hot": 84},
    {"id": 13, "title": "新能源汽车全球销量首次超过燃油车", "category": "财经", "summary": "2026年上半年全球新能源汽车市场占有率突破51%，中国品牌占据主导地位。", "source": "第一财经", "date": "2026-07-27", "image": "🚗", "hot": 91},

    # ===== 娱乐 =====
    {"id": 14, "title": "国产动画电影票房突破50亿 创历史新高", "category": "娱乐", "summary": "《山海经·重启》凭借惊艳的视觉效果和深刻的故事内核，刷新国产动画电影票房纪录。", "source": "猫眼电影", "date": "2026-07-29", "image": "🎬", "hot": 94},
    {"id": 15, "title": "周杰伦2026世界巡回演唱会启动", "category": "娱乐", "summary": "周杰伦宣布启动'嘉年华2.0'世界巡回演唱会，首站定于北京鸟巢，门票秒罄。", "source": "腾讯娱乐", "date": "2026-07-28", "image": "🎤", "hot": 96},
    {"id": 16, "title": "B站2026年度UP主盛典落幕", "category": "娱乐", "summary": "年度百大UP主名单揭晓，知识区UP主占比持续上升，优质内容生态蓬勃发展。", "source": "哔哩哔哩", "date": "2026-07-26", "image": "📺", "hot": 82},

    # ===== 体育 =====
    {"id": 17, "title": "中国女篮夺得2026年世界杯冠军", "category": "体育", "summary": "中国女篮在决赛中以85:78击败美国队，时隔12年再次捧起世界杯冠军奖杯。", "source": "央视体育", "date": "2026-07-29", "image": "🏀", "hot": 100},
    {"id": 18, "title": "2026年亚运会在杭州盛大开幕", "category": "体育", "summary": "第20届亚运会在杭州奥体中心开幕，中国代表团派出史上最大规模参赛阵容。", "source": "新华社", "date": "2026-07-25", "image": "🏟️", "hot": 98},
    {"id": 19, "title": "电子竞技正式成为亚运会正式项目", "category": "体育", "summary": "英雄联盟、王者荣耀等6个电竞项目首次作为正式比赛项目亮相亚运会赛场。", "source": "人民电竞", "date": "2026-07-24", "image": "🎮", "hot": 95},

    # ===== 健康 =====
    {"id": 20, "title": "研究发现每天步行8000步可降低45%心血管风险", "category": "健康", "summary": "中国医学科学院发布大规模队列研究结果，证实适量运动对心血管健康的显著保护作用。", "source": "健康时报", "date": "2026-07-28", "image": "🚶", "hot": 86},
    {"id": 21, "title": "新型mRNA疫苗获批 可预防多种癌症", "category": "健康", "summary": "国家药监局批准首款个性化mRNA肿瘤疫苗上市，在黑色素瘤治疗中显示出良好效果。", "source": "医药经济报", "date": "2026-07-27", "image": "💉", "hot": 97},
    {"id": 22, "title": "世界卫生组织宣布全球抑郁症筛查新标准", "category": "健康", "summary": "新标准将AI辅助诊断纳入抑郁症早期筛查流程，有望提高早期发现率。", "source": "WHO", "date": "2026-07-26", "image": "❤️", "hot": 89},

    # ===== 教育 =====
    {"id": 23, "title": "全国高考改革新方案出台", "category": "教育", "summary": "教育部发布高考综合改革最新方案，将人工智能素养纳入综合素质评价体系。", "source": "教育部", "date": "2026-07-27", "image": "📚", "hot": 90},
    {"id": 24, "title": "清华大学成立人工智能学院", "category": "教育", "summary": "清华大学人工智能学院正式揭牌，计划每年培养500名AI领域高端人才。", "source": "中国教育报", "date": "2026-07-25", "image": "🎓", "hot": 88},
]


def get_news(category: str = "", page: int = 1, page_size: int = 10, keyword: str = ""):
    """Get news articles, optionally filtered by category and keyword."""
    filtered = NEWS_ARTICLES
    if category:
        filtered = [a for a in filtered if a["category"] == category]
    if keyword:
        kw = keyword.lower()
        filtered = [a for a in filtered if kw in a["title"].lower() or kw in a["summary"].lower()]
    
    # Sort by hot score
    filtered.sort(key=lambda x: x["hot"], reverse=True)
    
    total = len(filtered)
    start = (page - 1) * page_size
    end = start + page_size
    
    return {
        "articles": filtered[start:end],
        "total": total,
        "page": page,
        "page_size": page_size,
        "categories": list(set(a["category"] for a in NEWS_ARTICLES)),
        "has_more": end < total,
    }


def get_trending():
    """Get trending news (top 5 by hot score)."""
    return sorted(NEWS_ARTICLES, key=lambda x: x["hot"], reverse=True)[:5]
